"""Regenerate the 512 UniColl pairs locally with HashClash v1.2b (Linux)."""

import fcntl
import hashlib
import os
import re
import signal
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE / '.cache/hashclash/work'
STATE = WORK / 'progress.bin'
STAMP = b'de-conf / Chen Jiageng / deconf.xyz / CPU edition 01'


def pair(prefix):
    # Only the three padding bytes in this JPEG comment may vary on retries.
    start = prefix + b'\xff\xfe\x00\x05' + os.urandom(3) + b'\xff\xfe\x00\x77\x00'
    (WORK / 'input.bin').write_bytes(start)
    files = [WORK / f'collision{i}.bin' for i in (1, 2)]
    for path in files:
        path.unlink(missing_ok=True)
    with (WORK / 'current.txt').open('wb') as log:
        proc = subprocess.Popen(['bash', '../scripts/poc_no.sh', 'input.bin'],
                                cwd=WORK, stdout=log, stderr=subprocess.STDOUT,
                                start_new_session=True)
        try:
            if proc.wait(timeout=600):
                raise RuntimeError('HashClash failed: see current.txt')
        except subprocess.TimeoutExpired:
            return None
        finally:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
    a, b = (p.read_bytes() for p in files)
    if not a.startswith(start) or len(a) != len(prefix) + 128:
        raise ValueError('HashClash returned a different prefix')
    alt = bytearray(a)
    alt[-119] = 1
    alt[-55:-52] = ((int.from_bytes(alt[-55:-52], 'little') - 1) % (1 << 24)).to_bytes(3, 'little')
    if alt != b or hashlib.md5(a).digest() != hashlib.md5(b).digest():
        raise ValueError('Unexpected collision pair')
    return a[-128:]


def generate():
    source = (HERE / 'optimized.pdf').read_bytes()
    # Preserve JPEG scans and object offsets, not the upstream collision data.
    data = bytearray(source[:225344])
    offsets = [m.start() for m in re.finditer(rb'\xff\xfe\x00\x05...\xff\xfe[\x00\x01]\x77', data, re.S)]
    if len(offsets) != 512 or offsets[0] != 896 or data[832:836] != b'\xff\xfe\x00E':
        raise ValueError('Unexpected JPEG layout')
    data[836:896] = STAMP.ljust(60)
    saved = STATE.read_bytes() if STATE.exists() else b''
    if len(saved) % 128 or len(saved) > 512 * 128:
        raise ValueError('Invalid checkpoint')
    for index, offset in enumerate(offsets):
        block = saved[index*128:(index+1)*128]
        if not block:
            for attempt in range(1, 6):
                print(f'{time.ctime()} computing {index+1}/512, attempt {attempt}', flush=True)
                block = pair(bytes(data[:offset]))
                if block:
                    break
            if not block:
                raise TimeoutError('Repeated timeout: inspect current.txt')
            STATE.with_suffix('.tmp').write_bytes(saved + block)
            STATE.with_suffix('.tmp').replace(STATE)
            saved += block
            print(f'{time.ctime()} verified {index+1}/512', flush=True)
        data[offset:offset+128] = block
    return bytes(data)


if __name__ == '__main__':
    if not (WORK.parent / 'scripts/poc_no.sh').is_file():
        raise SystemExit('Install HashClash v1.2b in md5-hashquine/.cache/hashclash first')
    WORK.mkdir(exist_ok=True)
    with (WORK / 'lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        prefix = generate()
        (WORK / 'personal.bin').write_bytes(prefix)
        from card import install
        install(prefix)
