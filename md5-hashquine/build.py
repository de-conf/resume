"""XeLaTeX final pass: reuse HE7086's optimized UniColl image prefix."""

import hashlib
import re
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

cache = Path(__file__).resolve().parent / '.cache'
sys.path.insert(0, str(cache))
try:
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject, read_object
    from fontTools.pens.basePen import BasePen
    from fontTools.ttLib import TTFont
except ImportError:
    sys.exit('Run make zh to install the local build dependencies')

URL = 'https://github.com/HE7086/pdf-md5-hashquine/releases/download/optimized/md5.pdf'
SHA256 = '1eeb3f26ff4917d3d234040090282a85cbaca43be2ab3e7371b58288fe71f3a9'


def image_prefix():
    sample = cache / 'optimized.pdf'
    if sample.exists():
        data = sample.read_bytes()
    else:
        with urlopen(URL, timeout=30) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != SHA256:
        sys.exit('Unexpected hashquine template SHA-256')
    if not sample.exists():
        cache.mkdir(exist_ok=True)
        sample.write_bytes(data)
    # Only the header and 32 JPEG objects, never the example document.
    return data[:data.index(b'37 0 obj\n')]


# Unique pixel signatures of the pinned 8x16 images, in 0-9, a-f order.
# Positive offsets require black, negative offsets require white (row-major).
SIGNATURES = [
    (28, 32), (43,), (-16, 66), (-33, 50), (-19,), (-29, 16), (-17, 50), (-33, 16),
    (17, 56), (21, 54), (-20,), (-22, 16, 21), (-17, 30), (-21, 16), (16, 94), (-85, 41),
]


class Outline(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.path = []
        self.x = 0

    def _moveTo(self, p):
        self.path.append('%d %d m' % (p[0] + self.x, p[1]))

    def _lineTo(self, p):
        self.path.append('%d %d l' % (p[0] + self.x, p[1]))

    def _curveToOne(self, a, b, c):
        coords = (a[0] + self.x, a[1], b[0] + self.x, b[1], c[0] + self.x, c[1])
        self.path.append('%d %d %d %d %d %d c' % coords)

    def _closePath(self):
        self.path.append('h')


class ResumeWriter(PdfWriter):
    def __init__(self, reader):
        super().__init__()
        self.prefix = image_prefix()
        # Reserve IDs before cloning so links, outlines and fonts are remapped.
        self._objects = [None] * 32
        self._info_obj = None
        self._root_object = reader.root_object.clone(self)
        self.last_page = reader.pages[-1].indirect_reference.clone(self).get_object()
        self.add_metadata(reader.metadata)

    def _write_pdf_structure(self, stream):
        # Re-serializing even one byte before the collisions breaks the prefix.
        stream.write(self.prefix)
        offsets = [m.start() for m in re.finditer(rb'(?m)^\d+ 0 obj\n', self.prefix)]
        for number, obj in enumerate(self._objects[32:], 33):
            offsets.append(stream.tell())
            stream.write(f'{number} 0 obj\n'.encode())
            obj.write_to_stream(stream)
            stream.write(b'\nendobj\n')
        return offsets, [0]

    def hash_strip(self):
        font_path = subprocess.check_output(['fc-match', '-f', '%{file}', 'IBM Plex Mono'])
        font = TTFont(font_path.decode())
        glyphs = font.getGlyphSet()
        scale = 8 / font['head'].unitsPerEm
        images = ' '.join(f'/D{i} {i+1} 0 R' for i in range(32))
        commands = ['0.1 0.1 0.46 rg']
        states = []
        for char, signature in zip('0123456789abcdef', SIGNATURES):
            # Magnify each test pixel over its entire cell. Lighten computes
            # the maximum mismatch; invert once to get the glyph opacity.
            mask = DecodedStreamObject()
            mask.update(read_object(BytesIO(f'''<< /Type /XObject /Subtype /Form
                /BBox [0 -2 160 8] /Group << /S /Transparency /CS /DeviceRGB /I true >>
                /Resources << /XObject << {images} >> /ExtGState <<
                /Inv << /BM /Difference >> /Max << /BM /Lighten >> >> >> >>'''.encode()), self))
            ops = []
            for pos in signature:
                row, col = divmod(abs(pos), 8)
                for i in range(32):
                    x = 5 * i
                    # Center the selected pixel at (x + 2.5, 3), enlarged 4x.
                    dx = x + 2.5 - 20 * (col + 0.5)
                    dy = 3 - 40 * (15.5 - row)
                    ops.append(f'q {x} -2 5 10 re W n 160 0 0 640 {dx} {dy} cm /D{i} Do Q')
                if pos < 0:
                    ops.append('/Inv gs 1 g 0 -2 160 10 re f')
                ops.append('/Max gs')
            ops.append('/Inv gs 1 g 0 -2 160 10 re f')
            mask.set_data(' '.join(ops).encode())
            ref = self._add_object(mask.flate_encode())
            states.append(f'/S{char} << /SMask << /S /Luminosity /G {ref.idnum} 0 R >> >>')
            pen = Outline(glyphs)
            glyph = glyphs[font.getBestCmap()[ord(char)]]
            for i in range(32):
                pen.x = i * 5 / scale
                glyph.draw(pen)
            # One fill per mask: some readers consume a soft mask on restore.
            commands.append(f'q /S{char} gs {scale} 0 0 {scale} 0 0 cm')
            commands.extend(pen.path)
            commands.append('f Q')
        strip = DecodedStreamObject()
        strip.update(read_object(BytesIO(f'''<< /Type /XObject /Subtype /Form /BBox [0 -2 160 8]
            /Resources << /ExtGState << {' '.join(states)} >> >> >>'''.encode()), self))
        strip.set_data(' '.join(commands).encode())
        return self._add_object(strip.flate_encode())

    def render(self):
        page = self.last_page
        resources = page['/Resources']
        images = resources.setdefault(NameObject('/XObject'), DictionaryObject()).get_object()
        content, = page['/Contents']
        content = content.get_object()
        raw = content.get_data()
        marker = b'/ResumeHash MP'
        if raw.count(marker) != 1:
            sys.exit('Expected exactly one hash marker on the last page')
        images[NameObject('/ResumeHash')] = self.hash_strip()
        content.set_data(raw.replace(marker, b'/ResumeHash Do'))
        output = BytesIO()
        self.write(output)
        data = bytearray(output.getvalue())
        digest = hashlib.md5(data).hexdigest()
        # Each group has 16 JPEG scans. A short comment selects the visible
        # digit. Compensate the length change in word 2 of the next MD5 block.
        switches = [m.start() + 2 for m in re.finditer(rb'\xff\xfe[\x00\x01]\x77', self.prefix)]
        if len(switches) != 512:
            sys.exit('Invalid collision prefix')
        for i, pos in enumerate(switches):
            hide = int(i % 16 != int(digest[i // 16], 16))
            delta = hide - data[pos]
            data[pos] = hide
            word = memoryview(data)[pos + 64:pos + 67]
            word[:] = (int.from_bytes(word, 'little') - delta).to_bytes(3, 'little')
        if hashlib.md5(data).hexdigest() != digest:
            sys.exit('MD5 collision verification failed')
        print('Resume MD5:', digest)
        return data


def check(path):
    data = path.read_bytes()
    if b'/ResumeHash' not in data:
        return False
    selected = [i % 16 for i, m in enumerate(re.finditer(rb'\xff\xfe[\x00\x01]\x77', data[:225344]))
                if m[0][2] == 0]
    return ''.join(format(i, 'x') for i in selected) == hashlib.md5(data).hexdigest()


if __name__ == '__main__':
    if sys.argv[1] == '--check':
        sys.exit(0 if check(Path(sys.argv[2])) else 1)
    target = Path(sys.argv[1])
    with TemporaryDirectory(dir=target.parent) as tmp:
        pdf = Path(tmp) / target.name
        subprocess.run(['xdvipdfmx', '-E', '-o', pdf, *sys.argv[2:]], check=True)
        reader = PdfReader(pdf)
        result = ResumeWriter(reader).render()
        pages = PdfReader(BytesIO(result), strict=True).pages
        if len(pages) != len(reader.pages) or not all(p.get_contents().get_data() for p in pages):
            sys.exit('Invalid PDF page content')
        pdf.write_bytes(result)
        pdf.replace(target)
