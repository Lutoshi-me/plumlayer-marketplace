"""pdf_look.py: how many pages each PDF on this computer holds, and how large they are, before any
of them is uploaded.

    sh '<scripts path>/run.sh' pdf_look.py look '<file>' ['<file>' ...] [--out '<file>']

For each file named it prints one line:

    file '<path>' | bytes <n> | pages <n> | large <n> | small <n> | sorts as <drawing or document>

or, where the file cannot be measured whole,

    file '<path>' | bytes <n> | pages unknown | large unknown | small unknown | sorts as unknown | <why>

then one total line:

    drawings <pages> pages in <k> files, documents <pages> pages in <k> files, unknown <k> files

A page is large where its longer side is over 1100 points, and a file sorts as a drawing where
strictly more than half its pages are large, the way Plumlayer sorts a file once it is uploaded.
Each page is measured by its crop box, taken from the page or the nearest page group above it that
gives one, and by its media box where none gives a crop box, the way Plumlayer's reader measures
it. With --out the same lines are written to that file too, which has to be in the Plumlayer runs
folder.

It reads only the parts of a file that say where its pages are and how large: the table at its end
that says where each part of the file sits, and its page list. It opens no page, reads no text,
and never reads a file whole. A file it cannot read that way is unknown, with the reason in plain
words, and nothing about it is guessed: a file that is empty or not a PDF, a locked (encrypted)
file, a file whose table is damaged (no repair is tried), a part packed a way this does not open,
a part that unpacks past 16 MB or a file past 256 MB unpacked, more than 200,000 parts to read,
a page list nested more than 32 deep or looping, more than 32 table sections or a section that
points back at itself, or a file that takes more than 20 seconds; past 60 seconds in all, the
files left are not read.

    sh '<scripts path>/run.sh' pdf_look.py pages '<file>' <page> [<page> ...] --out '<file>'

writes the pages named, at most four, into a PDF of their own at the --out file, so a reader that
cannot open the whole file can read those pages. Each page keeps what it shows and its size; its
notes, links and the drawing program's private data stay behind. The parts the pages show are
copied as the file writes them, never unpacked, so this reads only those parts and the tables
above. It prints one line:

    took out pages <n>, <n> of <count> from '<file>' into '<out>' | bytes <n>

or, where it cannot,

    took out no pages from '<file>' | <why>

with the same reasons as a look, or that the file has fewer pages, that the pages hold more than
90 MB, or that it took longer than 60 seconds. A page past the file's last is left out of the
line. It never writes over the file the pages come from.

It changes nothing but the --out file, and run.sh starts it through _guard.py, which holds it to
the runs folder.
"""

from __future__ import annotations

import os
import re
import sys
import time
import zlib

LARGE_LONG_SIDE = 1100
MAX_OBJECTS = 200_000
MAX_DEPTH = 32
MAX_SECTIONS = 32
MAX_STREAM = 16 * 1024 * 1024
MAX_INFLATED = 256 * 1024 * 1024
MAX_OBJECT_BYTES = 4 * 1024 * 1024
MAX_XREF_ENTRIES = 4_000_000
FILE_SECONDS = 20.0
ALL_SECONDS = 60.0
PAGES_SECONDS = 60.0
MAX_PAGES_TAKEN = 4
# The copy exists so an app whose file reader refuses a large PDF can read these pages. A copy
# larger than such a reader takes is no help, so a copy past 90 MB is refused, never reported as
# taken out. Readers that refuse a large PDF have been seen to stop at 100 MB, and 90 leaves room
# under that.
MAX_TAKEN_BYTES = 90 * 1024 * 1024
TAKEN_TOO_LARGE = f"the pages hold more than {MAX_TAKEN_BYTES // (1024 * 1024)} MB"
# What a page takes from the page groups above it where it does not say it itself.
INHERITED = ("Resources", "MediaBox", "CropBox", "Rotate")
# What a page taken out keeps: what it shows and how large it is. Its notes, links and the
# drawing program's own private data stay behind, since they can lead back to every other page.
PAGE_KEEPS = ("MediaBox", "CropBox", "BleedBox", "TrimBox", "ArtBox", "Rotate", "Resources",
              "Contents", "Group", "UserUnit")


class Unknown(Exception):
    """A file this read cannot measure whole; the message is the reason, in plain words."""


class Name(str):
    pass


class Ref(tuple):
    pass


class Hex(bytes):
    """A string the file writes in hexadecimal, kept as written so it is written back the same way."""


class NeedMore(Exception):
    pass


_WS = b" \t\r\n\f\x00"
_DELIM = b"()<>[]{}/%"


class Pdf:
    def __init__(self, path: str, deadline: float, seconds: float = FILE_SECONDS):
        self.handle = open(path, "rb")
        self.seconds = seconds
        self.size = os.fstat(self.handle.fileno()).st_size
        self.deadline = deadline
        self.entries: dict[int, tuple] = {}
        self.cache: dict[int, object] = {}
        self.streams: dict[int, tuple[bytes, list[tuple[int, int]], int]] = {}
        self.resolved = 0
        self.inflated = 0

    def close(self) -> None:
        self.handle.close()

    def tick(self) -> None:
        if time.monotonic() > self.deadline:
            raise Unknown(f"it took longer than {int(self.seconds)} seconds to read")

    def read(self, offset: int, length: int) -> bytes:
        self.handle.seek(offset)
        return self.handle.read(length)

    # --- tokens and objects ----------------------------------------------------------------------

    @staticmethod
    def skip(buf: bytes, pos: int) -> int:
        n = len(buf)
        while pos < n:
            c = buf[pos]
            if c in _WS:
                pos += 1
            elif c == 0x25:  # % starts a comment to the end of the line
                while pos < n and buf[pos] not in b"\r\n":
                    pos += 1
            else:
                break
        return pos

    def parse(self, buf: bytes, pos: int, whole: bool):
        """One object at pos, with the position after it. `whole` is true where buf reaches the
        end of the file, so running off its end is damage rather than a short read."""
        pos = self.skip(buf, pos)
        if pos >= len(buf):
            if whole:
                raise Unknown("its table of parts is damaged")
            raise NeedMore
        c = buf[pos:pos + 1]
        if c == b"<" and buf[pos + 1:pos + 2] == b"<":
            pos += 2
            out: dict = {}
            while True:
                pos = self.skip(buf, pos)
                if pos >= len(buf):
                    if whole:
                        raise Unknown("its table of parts is damaged")
                    raise NeedMore
                if buf[pos:pos + 2] == b">>":
                    return out, pos + 2
                key, pos = self.parse(buf, pos, whole)
                if not isinstance(key, Name):
                    raise Unknown("its table of parts is damaged")
                value, pos = self.parse(buf, pos, whole)
                out[str(key)] = value
        if c == b"[":
            pos += 1
            items: list = []
            while True:
                pos = self.skip(buf, pos)
                if pos >= len(buf):
                    if whole:
                        raise Unknown("its table of parts is damaged")
                    raise NeedMore
                if buf[pos:pos + 1] == b"]":
                    return items, pos + 1
                value, pos = self.parse(buf, pos, whole)
                items.append(value)
        if c == b"/":
            end = pos + 1
            while end < len(buf) and buf[end] not in _WS and buf[end] not in _DELIM:
                end += 1
            if end >= len(buf) and not whole:
                raise NeedMore
            raw = buf[pos + 1:end]
            name = re.sub(rb"#([0-9A-Fa-f]{2})", lambda m: bytes([int(m.group(1), 16)]), raw)
            return Name(name.decode("latin-1")), end
        if c == b"(":
            depth, i = 1, pos + 1
            while i < len(buf):
                ch = buf[i]
                if ch == 0x5C:
                    i += 2
                    continue
                if ch == 0x28:
                    depth += 1
                elif ch == 0x29:
                    depth -= 1
                    if depth == 0:
                        return buf[pos + 1:i], i + 1
                i += 1
            if whole:
                raise Unknown("its table of parts is damaged")
            raise NeedMore
        if c == b"<":
            end = buf.find(b">", pos + 1)
            if end < 0:
                if whole:
                    raise Unknown("its table of parts is damaged")
                raise NeedMore
            return Hex(buf[pos + 1:end]), end + 1
        m = re.compile(rb"[+-]?(\d+\.?\d*|\.\d+)").match(buf, pos)
        if m:
            end = m.end()
            if end >= len(buf) and not whole:
                raise NeedMore
            text = m.group(0)
            if b"." not in text:
                number = int(text)
                # `<num> <gen> R` is a reference to another part of the file.
                r = re.compile(rb"[ \t\r\n\f\x00]+(\d+)[ \t\r\n\f\x00]+R(?=[ \t\r\n\f\x00()<>\[\]{}/%]|\Z)").match(buf, end)
                if r:
                    if r.end() >= len(buf) and not whole:
                        raise NeedMore
                    return Ref((number, int(r.group(1)))), r.end()
                if len(buf) - end < 16 and not whole:
                    raise NeedMore  # a reference may continue past the read
                return number, end
            return float(text), end
        m = re.compile(rb"[A-Za-z]+").match(buf, pos)
        if m:
            if m.end() >= len(buf) and not whole:
                raise NeedMore
            word = m.group(0)
            if word == b"true":
                return True, m.end()
            if word == b"false":
                return False, m.end()
            if word == b"null":
                return None, m.end()
        raise Unknown("its table of parts is damaged")

    def object_at(self, offset: int, expect: int | None) -> tuple[object, dict | None, int]:
        """The object written at offset, with its stream's dictionary and data offset where it has
        one."""
        if offset <= 0 or offset >= self.size:
            raise Unknown("its table of parts is damaged")
        window = 8192
        while True:
            self.tick()
            buf = self.read(offset, window)
            whole = offset + len(buf) >= self.size
            try:
                head = re.compile(rb"[ \t\r\n\f\x00]*(\d+)[ \t\r\n\f\x00]+(\d+)[ \t\r\n\f\x00]+obj").match(buf)
                if not head:
                    if not whole and len(buf) < 64:
                        raise NeedMore
                    raise Unknown("its table of parts is damaged")
                if expect is not None and int(head.group(1)) != expect:
                    raise Unknown("its table of parts is damaged")
                value, pos = self.parse(buf, head.end(), whole)
                if isinstance(value, dict):
                    after = self.skip(buf, pos)
                    if after + 6 > len(buf) and not whole:
                        raise NeedMore
                    if buf[after:after + 6] == b"stream":
                        data = after + 6
                        if buf[data:data + 1] == b"\r" and data + 1 >= len(buf) and not whole:
                            # The read ends on the `\r`: a `\n` after it would belong to the line
                            # ending too, so the stream's first byte is not yet known.
                            raise NeedMore
                        if buf[data:data + 2] == b"\r\n":
                            data += 2
                        elif buf[data:data + 1] in (b"\n", b"\r"):
                            data += 1
                        elif data >= len(buf) and not whole:
                            raise NeedMore
                        return value, value, offset + data
                return value, None, 0
            except NeedMore:
                if window >= MAX_OBJECT_BYTES:
                    raise Unknown("one of its parts is too large to read")
                window *= 4

    # --- streams ---------------------------------------------------------------------------------

    def stream(self, info: dict, data_at: int) -> bytes:
        length = self.resolve(info.get("Length"))
        if not isinstance(length, int) or length < 0 or data_at + length > self.size:
            raise Unknown("its table of parts is damaged")
        if length > MAX_INFLATED:
            raise Unknown(f"a part of it is past {MAX_INFLATED // (1024 * 1024)} MB")
        raw = self.read(data_at, length)
        filters = self.resolve(info.get("Filter"))
        parms = self.resolve(info.get("DecodeParms"))
        if isinstance(filters, Name):
            filters = [filters]
        if filters is None:
            filters = []
        if isinstance(parms, dict) or parms is None:
            parms = [parms]
        if not isinstance(filters, list) or len(filters) > 1 or not isinstance(parms, list):
            raise Unknown("a part of it is packed a way this read does not open")
        if any(self.resolve(p) is not None and not isinstance(self.resolve(p), dict) for p in parms):
            raise Unknown("a part of it is packed a way this read does not open")
        if filters:
            if filters[0] not in ("FlateDecode", "Fl"):
                raise Unknown("a part of it is packed a way this read does not open")
            unpack = zlib.decompressobj()
            try:
                data = unpack.decompress(raw, MAX_STREAM + 1)
            except zlib.error:
                raise Unknown("a part of it is damaged")
            if len(data) > MAX_STREAM:
                raise Unknown(f"a part of it unpacks past {MAX_STREAM // (1024 * 1024)} MB")
        else:
            data = raw
        self.inflated += len(data)
        if self.inflated > MAX_INFLATED:
            raise Unknown(f"it unpacks past {MAX_INFLATED // (1024 * 1024)} MB")
        parm = self.resolve(parms[0]) if parms else None
        if isinstance(parm, dict):
            predictor = self.resolve(parm.get("Predictor", 1))
            if predictor not in (1, None):
                if not isinstance(predictor, int) or predictor < 10:
                    raise Unknown("a part of it is packed a way this read does not open")
                columns = self.resolve(parm.get("Columns", 1))
                colors = self.resolve(parm.get("Colors", 1))
                bits = self.resolve(parm.get("BitsPerComponent", 8))
                if not all(isinstance(v, int) and v > 0 for v in (columns, colors, bits)):
                    raise Unknown("a part of it is packed a way this read does not open")
                data = _png_unfilter(data, (columns * colors * bits + 7) // 8, max(1, (colors * bits + 7) // 8))
        return data

    # --- the table of parts ----------------------------------------------------------------------

    def load_table(self) -> dict:
        tail_at = max(0, self.size - 4096)
        tail = self.read(tail_at, self.size - tail_at)
        found = tail.rfind(b"startxref")
        if found < 0:
            raise Unknown("its table of parts is damaged")
        m = re.compile(rb"startxref[ \t\r\n\f\x00]+(\d+)").match(tail, found)
        if not m:
            raise Unknown("its table of parts is damaged")
        offset = int(m.group(1))
        trailer: dict | None = None
        seen: set[int] = set()
        sections = 0
        pending = [offset]
        while pending:
            offset = pending.pop(0)
            if offset in seen:
                raise Unknown("its table of parts points back at itself")
            seen.add(offset)
            sections += 1
            if sections > MAX_SECTIONS:
                raise Unknown(f"its table of parts has more than {MAX_SECTIONS} sections")
            self.tick()
            if offset <= 0 or offset >= self.size:
                raise Unknown("its table of parts is damaged")
            start = self.read(offset, 16)
            if start.lstrip(_WS).startswith(b"xref"):
                section_trailer = self.table_section(offset)
                stream_at = self.resolve(section_trailer.get("XRefStm"))
                if isinstance(stream_at, int):
                    # A file updated in both styles: its part table's stream is read right after
                    # the plain table of the same section.
                    if stream_at in seen:
                        raise Unknown("its table of parts points back at itself")
                    seen.add(stream_at)
                    self.stream_section(stream_at)
            else:
                section_trailer = self.stream_section(offset)
            if trailer is None:
                trailer = section_trailer
            previous = section_trailer.get("Prev")
            if isinstance(previous, int):
                pending.append(previous)
            elif previous is not None:
                raise Unknown("its table of parts is damaged")
        assert trailer is not None
        return trailer

    def claim(self, number: int, entry: tuple) -> None:
        # The newest section read first: an entry already claimed stays.
        if number not in self.entries:
            self.entries[number] = entry
            if len(self.entries) > MAX_XREF_ENTRIES:
                raise Unknown("its table of parts is damaged")

    def table_section(self, offset: int) -> dict:
        window = 65536
        while True:
            self.tick()
            buf = self.read(offset, window)
            whole = offset + len(buf) >= self.size
            pos = buf.find(b"xref") + 4
            claims: list[tuple[int, tuple]] = []
            try:
                while True:
                    pos = self.skip(buf, pos)
                    if buf.startswith(b"trailer", pos):
                        trailer, _ = self.parse(buf, pos + 7, whole)
                        break
                    head = re.compile(rb"(\d+)[ \t]+(\d+)[ \t]*[\r\n]").match(buf, pos)
                    if not head:
                        if not whole:
                            raise NeedMore
                        raise Unknown("its table of parts is damaged")
                    first, count = int(head.group(1)), int(head.group(2))
                    pos = head.end()
                    if count > MAX_XREF_ENTRIES:
                        raise Unknown("its table of parts is damaged")
                    line = re.compile(rb"[ \t\r\n]*(\d{1,10})[ \t]+(\d{1,5})[ \t]+([nf])")
                    for i in range(count):
                        entry = line.match(buf, pos)
                        if not entry:
                            if not whole:
                                raise NeedMore
                            raise Unknown("its table of parts is damaged")
                        pos = entry.end()
                        # A free entry claims its number too, as Plumlayer's reader takes it, so
                        # an older section never brings back a part a newer one freed.
                        kind = ("o", int(entry.group(1))) if entry.group(3) == b"n" else ("f",)
                        claims.append((first + i, kind))
                if not isinstance(trailer, dict):
                    raise Unknown("its table of parts is damaged")
                for number, entry in claims:
                    self.claim(number, entry)
                return trailer
            except NeedMore:
                if window >= 64 * 1024 * 1024:
                    raise Unknown("its table of parts is damaged")
                window *= 4

    def stream_section(self, offset: int) -> dict:
        info, stream_info, data_at = self.object_at(offset, None)
        if stream_info is None or info.get("Type") != "XRef":
            raise Unknown("its table of parts is damaged")
        data = self.stream(info, data_at)
        widths = info.get("W")
        size = info.get("Size")
        index = info.get("Index", [0, size])
        if not (isinstance(widths, list) and len(widths) == 3 and all(isinstance(w, int) and 0 <= w <= 8 for w in widths)):
            raise Unknown("its table of parts is damaged")
        if not (isinstance(index, list) and len(index) % 2 == 0 and all(isinstance(v, int) and v >= 0 for v in index)):
            raise Unknown("its table of parts is damaged")
        row = sum(widths)
        pos = 0
        for at in range(0, len(index), 2):
            first, count = index[at], index[at + 1]
            for i in range(count):
                if row == 0 or pos + row > len(data):
                    raise Unknown("its table of parts is damaged")
                fields = []
                for w in widths:
                    fields.append(int.from_bytes(data[pos:pos + w], "big") if w else None)
                    pos += w
                kind = 1 if fields[0] is None else fields[0]
                if kind == 1:
                    self.claim(first + i, ("o", fields[1] or 0))
                elif kind == 2:
                    self.claim(first + i, ("s", fields[1] or 0, fields[2] or 0))
                else:
                    self.claim(first + i, ("f",))
        return info

    # --- references ------------------------------------------------------------------------------

    def resolve(self, value):
        seen = 0
        while isinstance(value, Ref):
            seen += 1
            if seen > 32:
                raise Unknown("its table of parts points back at itself")
            value = self.get(value[0])
        return value

    def get(self, number: int):
        if number in self.cache:
            return self.cache[number]
        self.resolved += 1
        if self.resolved > MAX_OBJECTS:
            raise Unknown(f"it has more than {MAX_OBJECTS:,} parts to read")
        self.tick()
        entry = self.entries.get(number)
        if entry is None or entry[0] == "f":
            value = None
        elif entry[0] == "o":
            value, _stream, _at = self.object_at(entry[1], number)
        else:
            value = self.packed(entry[1], entry[2], number)
        self.cache[number] = value
        return value

    def packed(self, holder: int, index: int, number: int):
        if holder not in self.streams:
            entry = self.entries.get(holder)
            if entry is None or entry[0] != "o":
                raise Unknown("its table of parts is damaged")
            self.resolved += 1
            info, stream_info, data_at = self.object_at(entry[1], holder)
            if stream_info is None:
                raise Unknown("its table of parts is damaged")
            data = self.stream(info, data_at)
            count, first = self.resolve(info.get("N")), self.resolve(info.get("First"))
            if not isinstance(count, int) or not isinstance(first, int) or count < 0 or first > len(data):
                raise Unknown("its table of parts is damaged")
            numbers = re.findall(rb"\d+", data[:first])
            if len(numbers) < 2 * count:
                raise Unknown("its table of parts is damaged")
            pairs = [(int(numbers[2 * i]), int(numbers[2 * i + 1])) for i in range(count)]
            self.streams[holder] = (data, pairs, first)
        data, pairs, first = self.streams[holder]
        if index >= len(pairs) or pairs[index][0] != number:
            # A table index that does not name this part: find it by its number instead.
            found = [i for i, (n, _o) in enumerate(pairs) if n == number]
            if not found:
                raise Unknown("its table of parts is damaged")
            index = found[0]
        value, _ = self.parse(data, first + pairs[index][1], True)
        return value

    # --- pages -----------------------------------------------------------------------------------

    def page_sizes(self) -> list[tuple[float, float]]:
        trailer = self.load_table()
        if "Encrypt" in trailer:
            raise Unknown("it is locked")
        root = self.resolve(trailer.get("Root"))
        if not isinstance(root, dict):
            raise Unknown("its page list is damaged")
        top = root.get("Pages")
        sizes: list[tuple[float, float]] = []
        on_path: set = set()
        stack: list = [(top, 0, None, None, False)]
        while stack:
            node_ref, depth, media, crop, leaving = stack.pop()
            if leaving:
                on_path.discard(node_ref)
                continue
            self.tick()
            if depth > MAX_DEPTH:
                raise Unknown(f"its page list is nested more than {MAX_DEPTH} deep")
            key = node_ref if isinstance(node_ref, Ref) else None
            if key is not None:
                if key in on_path:
                    raise Unknown("its page list loops")
            node = self.resolve(node_ref)
            if not isinstance(node, dict):
                raise Unknown("its page list is damaged")
            if "MediaBox" in node:
                media = self.box(node.get("MediaBox"))
            if "CropBox" in node:
                crop = self.box(node.get("CropBox"))
            kids = self.resolve(node.get("Kids"))
            if isinstance(kids, list) and node.get("Type") != "Page":
                if key is not None:
                    on_path.add(key)
                    stack.append((key, depth, None, None, True))
                for kid in reversed(kids):
                    stack.append((kid, depth + 1, media, crop, False))
                continue
            sizes.append(_effective(media, crop))
        top_node = self.resolve(top)
        declared = top_node.get("Count") if isinstance(top_node, dict) else None
        declared = self.resolve(declared)
        if isinstance(declared, int) and declared != len(sizes):
            raise Unknown("its page count does not match its page list")
        return sizes

    def box(self, value):
        value = self.resolve(value)
        if not isinstance(value, list):
            return "none"
        numbers = []
        for item in value[:4]:
            item = self.resolve(item)
            numbers.append(float(item) if isinstance(item, (int, float)) and not isinstance(item, bool) else 0.0)
        while len(numbers) < 4:
            numbers.append(0.0)
        return numbers

    # --- taking pages out ------------------------------------------------------------------------

    def page_list(self) -> tuple[dict, list[tuple[dict, dict]]]:
        """The file's catalog, and each page in order with what it takes from the page groups above
        it: its resources, its boxes and its turn, as the page group writes them."""
        trailer = self.load_table()
        if "Encrypt" in trailer:
            raise Unknown("it is locked")
        root = self.resolve(trailer.get("Root"))
        if not isinstance(root, dict):
            raise Unknown("its page list is damaged")
        top = root.get("Pages")
        pages: list[tuple[dict, dict]] = []
        on_path: set = set()
        stack: list = [(top, 0, {}, False)]
        while stack:
            node_ref, depth, above, leaving = stack.pop()
            if leaving:
                on_path.discard(node_ref)
                continue
            self.tick()
            if depth > MAX_DEPTH:
                raise Unknown(f"its page list is nested more than {MAX_DEPTH} deep")
            key = node_ref if isinstance(node_ref, Ref) else None
            if key is not None and key in on_path:
                raise Unknown("its page list loops")
            node = self.resolve(node_ref)
            if not isinstance(node, dict):
                raise Unknown("its page list is damaged")
            here = dict(above)
            for name in INHERITED:
                if name in node:
                    here[name] = node[name]
            kids = self.resolve(node.get("Kids"))
            if isinstance(kids, list) and node.get("Type") != "Page":
                if key is not None:
                    on_path.add(key)
                    stack.append((key, depth, None, True))
                for kid in reversed(kids):
                    stack.append((kid, depth + 1, here, False))
                continue
            if node.get("Type") == "Pages":
                # A page group with no list of its pages is no page: taking it would copy the
                # wrong page under the number asked for.
                raise Unknown("its page list is damaged")
            pages.append((node, here))
        top_node = self.resolve(top)
        declared = self.resolve(top_node.get("Count")) if isinstance(top_node, dict) else None
        if isinstance(declared, int) and declared != len(pages):
            raise Unknown("its page count does not match its page list")
        return root, pages

    def part(self, number: int, room: int) -> tuple[object, bytes | None] | None:
        """One part of the file as it is written, with its stream's bytes as they sit in the file,
        still packed; None where the file lists no such part. A stream longer than `room`, what is
        left of the copy's limit, is refused before it is read."""
        self.resolved += 1
        if self.resolved > MAX_OBJECTS:
            raise Unknown(f"it has more than {MAX_OBJECTS:,} parts to read")
        self.tick()
        entry = self.entries.get(number)
        if entry is None or entry[0] == "f":
            return None
        if entry[0] == "s":
            # A part packed with others is never a stream.
            return self.packed(entry[1], entry[2], number), None
        value, info, data_at = self.object_at(entry[1], number)
        if info is None:
            return value, None
        length = self.resolve(info.get("Length"))
        if not isinstance(length, int) or length < 0 or data_at + length > self.size:
            raise Unknown("its table of parts is damaged")
        if length > room:
            raise Unknown(TAKEN_TOO_LARGE)
        return value, self.read(data_at, length)


def _effective(media, crop) -> tuple[float, float]:
    """A page's size as Plumlayer's reader takes it: the crop box, or the media box where the crop
    box is missing or has no area; a media box with no area reads as a letter page."""
    def normal(b):
        if not isinstance(b, list):
            return None
        x0, y0, x1, y1 = b
        return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)

    m = normal(media)
    if m is None or m[2] - m[0] <= 0 or m[3] - m[1] <= 0:
        m = (0.0, 0.0, 612.0, 792.0)
    if m[2] - m[0] < 1 or m[3] - m[1] < 1:
        m = (0.0, 0.0, 1.0, 1.0)
    c = normal(crop)
    if c is None or c[2] - c[0] <= 0 or c[3] - c[1] <= 0:
        c = m
    return c[2] - c[0], c[3] - c[1]


def _png_unfilter(data: bytes, row: int, pixel: int) -> bytes:
    out = bytearray()
    previous = bytearray(row)
    pos = 0
    while pos < len(data):
        kind = data[pos]
        line = bytearray(data[pos + 1:pos + 1 + row])
        pos += 1 + row
        if len(line) < row:
            line.extend(b"\x00" * (row - len(line)))
        for i in range(row):
            left = line[i - pixel] if i >= pixel else 0
            up = previous[i]
            corner = previous[i - pixel] if i >= pixel else 0
            if kind == 1:
                line[i] = (line[i] + left) & 0xFF
            elif kind == 2:
                line[i] = (line[i] + up) & 0xFF
            elif kind == 3:
                line[i] = (line[i] + (left + up) // 2) & 0xFF
            elif kind == 4:
                p = left + up - corner
                pa, pb, pc = abs(p - left), abs(p - up), abs(p - corner)
                line[i] = (line[i] + (left if pa <= pb and pa <= pc else up if pb <= pc else corner)) & 0xFF
            elif kind != 0:
                raise Unknown("a part of it is damaged")
        out.extend(line)
        previous = line
    return bytes(out)


def measure(path: str, deadline: float) -> tuple[int, list[tuple[float, float]] | None, str]:
    """The file's size in bytes, its page sizes or None, and why it is unknown."""
    try:
        size = os.path.getsize(path)
    except OSError:
        return 0, None, "there is no such file"
    if size == 0:
        return 0, None, "it is empty"
    try:
        pdf = Pdf(path, deadline)
    except OSError:
        return size, None, "it could not be opened"
    try:
        if b"%PDF" not in pdf.read(0, 1024):
            return size, None, "it is not a PDF"
        return size, pdf.page_sizes(), ""
    except Unknown as why:
        return size, None, str(why)
    except Exception:
        # Whatever else a file this damaged raises, it is that file's unknown, and the files after
        # it are still read.
        return size, None, "its table of parts is damaged"
    finally:
        pdf.close()


class Own(int):
    """A reference to a part of the file being written, by its new number."""


_NAME_PLAIN = set(range(0x21, 0x7F)) - set(b"()<>[]{}/%#")


def _write_value(value, numbers: dict[int, int | None]) -> bytes:
    """A value written back in the file's own form, each reference to a part renumbered, or null
    where the part stays behind."""
    if isinstance(value, Own):
        return b"%d 0 R" % value
    if isinstance(value, Ref):
        new = numbers.get(value[0])
        return b"null" if new is None else b"%d 0 R" % new
    if isinstance(value, Name):
        raw = value.encode("latin-1")
        return b"/" + b"".join(bytes([c]) if c in _NAME_PLAIN else b"#%02X" % c for c in raw)
    if isinstance(value, bool):
        return b"true" if value else b"false"
    if value is None:
        return b"null"
    if isinstance(value, int):
        return b"%d" % value
    if isinstance(value, float):
        text = repr(value)
        if "e" in text or "E" in text:
            text = f"{value:.10f}".rstrip("0").rstrip(".") or "0"
        return text.encode("ascii")
    if isinstance(value, Hex):
        return b"<" + bytes(value) + b">"
    if isinstance(value, bytes):
        return b"(" + value + b")"
    if isinstance(value, list):
        return b"[" + b" ".join(_write_value(v, numbers) for v in value) + b"]"
    if isinstance(value, dict):
        return b"<<" + b"".join(_write_value(Name(k), numbers) + b" " + _write_value(v, numbers)
                                for k, v in value.items()) + b">>"
    raise Unknown("its table of parts is damaged")


def _references(value, found: list[int]) -> None:
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, Ref):
            found.append(item[0])
        elif isinstance(item, dict):
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)


def take_pages(path: str, wanted: list[int], out: str, deadline: float) -> tuple[list[int], int, int]:
    """Write the pages named, in the order named, into a PDF of their own at out, with every part
    they show: their drawings, pictures and lettering. The parts are copied as the file writes them,
    never unpacked. Returns the pages taken, the file's page count and the new file's bytes."""
    try:
        pdf = Pdf(path, deadline, PAGES_SECONDS)
    except OSError:
        raise Unknown("it could not be opened")
    try:
        if pdf.size == 0:
            raise Unknown("it is empty")
        head = pdf.read(0, 1024)
        if b"%PDF" not in head:
            raise Unknown("it is not a PDF")
        version = re.search(rb"%PDF-(\d\.\d)", head)
        root, pages = pdf.page_list()
        taken = [n for n in wanted if 1 <= n <= len(pages)]
        if not taken:
            raise Unknown(f"it has only {len(pages)} pages")

        # The page groups and the catalog stay behind: each page taken is written whole on its own.
        numbers: dict[int, int | None] = {}
        parts: dict[int, tuple[object, bytes | None]] = {}
        order: list[int] = []
        first_part = 3 + len(taken)
        new_pages: list[dict] = []
        pending: list[int] = []
        for n in taken:
            node, above = pages[n - 1]
            page = {"Type": Name("Page"), "Parent": Own(2)}
            for name in PAGE_KEEPS:
                if name in node:
                    page[name] = node[name]
                elif name in above:
                    page[name] = above[name]
            if "MediaBox" not in page:
                page["MediaBox"] = [0, 0, 612, 792]
            new_pages.append(page)
            for name in PAGE_KEEPS:
                if name in page:
                    _references(page[name], pending)
        catalog: dict = {"Type": Name("Catalog"), "Pages": Own(2)}
        if "OCProperties" in root:
            # Which layers show, so the pages read as the file shows them.
            catalog["OCProperties"] = root["OCProperties"]
            _references(root["OCProperties"], pending)
        total = 0
        while pending:
            number = pending.pop()
            if number in numbers:
                continue
            got = pdf.part(number, MAX_TAKEN_BYTES - total)
            value = got[0] if got else None
            if got is None or (isinstance(value, dict) and value.get("Type") in ("Page", "Pages", "Catalog")):
                numbers[number] = None
                continue
            stream = got[1]
            if isinstance(value, dict):
                value = {k: v for k, v in value.items() if k != "PieceInfo"}
                if stream is not None:
                    value["Length"] = len(stream)
                    total += len(stream)
            numbers[number] = first_part + len(order)
            order.append(number)
            parts[number] = (value, stream)
            _references(value, pending)

        # Pages refer to their copies; the page objects take the numbers right after the page group.
        page_numbers = list(range(3, 3 + len(taken)))
        written = 0
        offsets: list[int] = []
        os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
        part_path = out + ".part"
        opened = False
        try:
            with open(part_path, "wb") as handle:
                opened = True

                def put(data: bytes) -> None:
                    nonlocal written
                    handle.write(data)
                    written += len(data)

                put(b"%PDF-" + (version.group(1) if version else b"1.7") + b"\n%\xe2\xe3\xcf\xd3\n")

                def put_object(number: int, value, stream: bytes | None) -> None:
                    pdf.tick()
                    offsets.append(written)
                    put(b"%d 0 obj\n" % number + _write_value(value, numbers))
                    if stream is not None:
                        put(b"\nstream\n")
                        put(stream)
                        put(b"\nendstream")
                    put(b"\nendobj\n")

                put_object(1, catalog, None)
                kids = [Own(n) for n in page_numbers]
                put_object(2, {"Type": Name("Pages"), "Kids": kids, "Count": len(taken)}, None)
                for number, page in zip(page_numbers, new_pages):
                    put_object(number, page, None)
                for number in order:
                    value, stream = parts[number]
                    put_object(numbers[number], value, stream)
                xref_at = written
                size = 1 + len(offsets)
                put(b"xref\n0 %d\n0000000000 65535 f \n" % size)
                put(b"".join(b"%010d 00000 n \n" % at for at in offsets))
                put(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (size, xref_at))
            # The limit is on the file a reader is handed, so the parts' own words and the table
            # count against it too, not the streams alone.
            if written > MAX_TAKEN_BYTES:
                raise Unknown(TAKEN_TOO_LARGE)
            os.replace(part_path, out)
        except BaseException:
            # Only the unfinished file this run opened is taken away: a refusal before it leaves
            # every file as it was.
            if opened:
                _drop(part_path)
            raise
        return taken, len(pages), written
    finally:
        pdf.close()


def pages(path: str, wanted: list[int], out: str) -> int:
    try:
        taken, count, size = take_pages(path, wanted, out, time.monotonic() + PAGES_SECONDS)
    except Unknown as why:
        print(f"took out no pages from '{path}' | {why}")
        return 0
    except PermissionError:
        raise
    except OSError as error:
        if not os.path.isfile(path):
            print(f"took out no pages from '{path}' | there is no such file")
        else:
            print(f"took out no pages from '{path}' | {error.strerror or error}")
        return 0
    except Exception:
        print(f"took out no pages from '{path}' | its table of parts is damaged")
        return 0
    print(f"took out pages {', '.join(map(str, taken))} of {count} from '{path}' into '{out}' | bytes {size}")
    return 0


def _same_file(source: str, target: str) -> bool:
    """Whether writing target would write over source: the same file where both are there, the
    same path otherwise."""
    try:
        if os.path.exists(source) and os.path.exists(target):
            return os.path.samefile(source, target)
    except OSError:
        pass
    return os.path.normcase(os.path.abspath(source)) == os.path.normcase(os.path.abspath(target))


def _drop(path: str) -> None:
    try:
        os.remove(path)
    except OSError:
        pass


def look(paths: list[str], out: str | None) -> int:
    lines: list[str] = []
    totals = {"drawing": [0, 0], "document": [0, 0]}
    unknown = 0
    started = time.monotonic()
    for path in paths:
        left = ALL_SECONDS - (time.monotonic() - started)
        if left <= 0:
            size = os.path.getsize(path) if os.path.isfile(path) else 0
            sizes, why = None, f"the look ran past {int(ALL_SECONDS)} seconds before reaching it"
        else:
            size, sizes, why = measure(path, time.monotonic() + min(FILE_SECONDS, left))
        if sizes is None:
            unknown += 1
            lines.append(f"file '{path}' | bytes {size} | pages unknown | large unknown | small unknown | "
                         f"sorts as unknown | {why}")
            continue
        large = sum(1 for w, h in sizes if max(w, h) > LARGE_LONG_SIDE)
        kind = "drawing" if large * 2 > len(sizes) else "document"
        totals[kind][0] += len(sizes)
        totals[kind][1] += 1
        lines.append(f"file '{path}' | bytes {size} | pages {len(sizes)} | large {large} | "
                     f"small {len(sizes) - large} | sorts as {kind}")
    lines.append(f"drawings {totals['drawing'][0]} pages in {totals['drawing'][1]} files, "
                 f"documents {totals['document'][0]} pages in {totals['document'][1]} files, "
                 f"unknown {unknown} files")
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("look", "pages"):
        print("Plumlayer was asked for a look it does not have.")
        return 1
    if argv[0] == "pages":
        return main_pages(argv[1:])
    rest = argv[1:]
    out = None
    if "--out" in rest:
        at = rest.index("--out")
        if at + 1 >= len(rest):
            print("Plumlayer was asked for a look with no file to write it to.")
            return 1
        out = rest[at + 1]
        rest = rest[:at] + rest[at + 2:]
    if not rest:
        print("Plumlayer was asked to look at no file.")
        return 1
    try:
        return look(rest, out)
    except PermissionError as refused:
        print(str(refused) or "Plumlayer could not write that file.")
        return 1
    except OSError as error:
        print(f"Plumlayer could not finish the look: {error.strerror or error}.")
        return 1


def main_pages(rest: list[str]) -> int:
    if "--out" not in rest or rest.index("--out") + 1 >= len(rest):
        print("Plumlayer was asked to take pages out with no file to write them to.")
        return 1
    at = rest.index("--out")
    out = rest[at + 1]
    rest = rest[:at] + rest[at + 2:]
    if len(rest) < 2 or not all(re.fullmatch(r"[1-9]\d{0,5}", n) for n in rest[1:]):
        print("Plumlayer was asked to take pages out with no file or no page numbers.")
        return 1
    wanted = [int(n) for n in rest[1:]]
    if len(wanted) > MAX_PAGES_TAKEN:
        print(f"Plumlayer takes out at most {MAX_PAGES_TAKEN} pages at a time.")
        return 1
    if any(_same_file(rest[0], target) for target in (out, out + ".part")):
        print("Plumlayer was asked to write the pages over the file they come from.")
        return 1
    try:
        return pages(rest[0], wanted, out)
    except PermissionError as refused:
        print(str(refused) or "Plumlayer could not write that file.")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
