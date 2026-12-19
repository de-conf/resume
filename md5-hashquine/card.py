"""Render the personal hashquine card; install only a fully verified prefix."""

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

from build import PdfReader, ResumeWriter, check, image_prefix, switch_offsets

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / '.cache'


def render(prefix, target):
    subprocess.run(['latexmk', '-norc', '-silent', '-halt-on-error', '-xelatex',
                    '-outdir=.cache', 'card.tex'], cwd=ROOT, check=True)
    writer = ResumeWriter(PdfReader(CACHE / 'card.pdf'), prefix)
    target.write_bytes(writer.render('0.39 0.91 0.79'))
    if not check(target) or len(PdfReader(target, strict=True).pages) != 1:
        raise ValueError('Invalid card')
    gs = shutil.which('gs') or Path.home() / '.local/bin/gs'
    subprocess.run([gs, '-q', '-dSAFER', '-dBATCH', '-dNOPAUSE', '-dPDFSTOPONERROR',
                    '-sDEVICE=nullpage', target], check=True)


def verify_pairs(prefix):
    # Recheck every pair against its actual prefix, including resumed blocks.
    positions = list(switch_offsets(prefix))
    if len(positions) != 512:
        raise ValueError('Incomplete prefix')
    for pos in positions:
        a = prefix[:pos+119]
        b = bytearray(a)
        b[pos] = 1
        word = b[pos+64:pos+67]
        b[pos+64:pos+67] = ((int.from_bytes(word, 'little') - 1) % (1 << 24)).to_bytes(3, 'little')
        if a[pos] or hashlib.md5(a).digest() != hashlib.md5(b).digest():
            raise ValueError(f'Invalid pair at {pos}')
def install(prefix):
    if not prefix.startswith(b'de-conf / Chen Jiageng', 836):
        raise ValueError('Not a personal prefix')
    verify_pairs(prefix)
    candidate = CACHE / 'personal.pdf'
    render(prefix, candidate)
    # Verify the prefix also works with the normal resume layout, without
    # touching the user's working PDF or invoking the production postprocessor.
    subprocess.run(['latexmk', '-norc', '-silent', '-halt-on-error', '-xelatex',
                    f'-outdir={CACHE}', 'resume-zh.tex'], cwd=ROOT.parent, check=True)
    resume = CACHE / 'resume-zh.pdf'
    resume.write_bytes(ResumeWriter(PdfReader(resume), prefix).render())
    if not check(resume):
        raise ValueError('Resume check failed')
    gs = shutil.which('gs') or Path.home() / '.local/bin/gs'
    subprocess.run([gs, '-q', '-dSAFER', '-dBATCH', '-dNOPAUSE', '-dPDFSTOPONERROR',
                    '-sDEVICE=nullpage', resume], check=True)
    current = ROOT / 'optimized.pdf'
    image_prefix()  # Do not overwrite a modified original.
    if hashlib.sha256(current.read_bytes()).hexdigest() != '1eeb3f26ff4917d3d234040090282a85cbaca43be2ab3e7371b58288fe71f3a9':
        raise ValueError('Template already changed: inspect .cache/personal.pdf')
    shutil.copyfile(current, CACHE / 'previous.pdf')
    checksum = hashlib.sha256(candidate.read_bytes()).hexdigest()
    digest_file = CACHE / 'personal.sha256'
    digest_file.write_text(checksum + '\n')
    candidate.replace(current)
    digest_file.replace(ROOT / 'optimized.sha256')
    print('Installed', current, checksum)


if __name__ == '__main__':
    if sys.argv[1:] == ['--install']:
        install((CACHE / 'hashclash/work/personal.bin').read_bytes())
    elif not sys.argv[1:]:
        preview = ROOT.parent / 'dist/preview/optimized.pdf'
        preview.parent.mkdir(parents=True, exist_ok=True)
        render(image_prefix(), preview)
    else:
        sys.exit('Usage: python3 -B card.py [--install]')
