"""pdf_fixtures.py: invented PDFs for the look check, written the same bytes on every run.

Each case is built from plain objects here, so no fixture holds a real drawing. The page sizes the
look has to report for each case are in fixtures/pdf-look-expected.json, measured once with the
worker's own reader (PyMuPDF's `page_cropbox`, as the worker's `probe_pdf(page_sizes=True)` reads
them), so the check holds the look to the worker, not to a tally of its own.

`content_cases()` builds the same shapes again with every page showing something no other page
shows: its own lettering in a content stream, its own font under its resources, and in some its
own turn, some of them taken from the page group above the page. The page copy check compares
each page taken out with what that page shows here.
"""

from __future__ import annotations

import zlib


def _obj(number: int, body: bytes) -> bytes:
    return b"%d 0 obj\n" % number + body + b"\nendobj\n"


def _head() -> bytes:
    return b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n"


def _classic(objects: dict[int, bytes], trailer_extra: bytes = b"", head: bytes | None = None) -> bytes:
    out = head if head is not None else _head()
    offsets: dict[int, int] = {}
    for number in sorted(objects):
        offsets[number] = len(out)
        out += _obj(number, objects[number])
    size = max(objects) + 1
    xref_at = len(out)
    rows = [b"0000000000 65535 f \n"]
    for number in range(1, size):
        rows.append(b"%010d 00000 n \n" % offsets[number] if number in offsets else b"0000000000 00001 f \n")
    out += b"xref\n0 %d\n" % size + b"".join(rows)
    out += b"trailer\n<< /Size %d /Root 1 0 R %s>>\nstartxref\n%d\n%%%%EOF\n" % (size, trailer_extra, xref_at)
    return out


def _page(box: bytes = b"", extra: bytes = b"") -> bytes:
    return b"<< /Type /Page /Parent 2 0 R " + box + b" " + extra + b" >>"


def _tree(page_bodies: list[bytes], pages_extra: bytes = b"") -> dict[int, bytes]:
    kids = b" ".join(b"%d 0 R" % (3 + i) for i in range(len(page_bodies)))
    objects = {
        1: b"<< /Type /Catalog /Pages 2 0 R >>",
        2: b"<< /Type /Pages /Kids [" + kids + b"] /Count %d " % len(page_bodies) + pages_extra + b" >>",
    }
    for i, body in enumerate(page_bodies):
        objects[3 + i] = body
    return objects


ARCH = b"/MediaBox [0 0 2592 1728]"
LETTER = b"/MediaBox [0 0 612 792]"


def _png_rows(rows: list[bytes]) -> bytes:
    """Rows filtered with the PNG Up filter, the way many writers pack a part table."""
    out = b""
    previous = bytes(len(rows[0]))
    for row in rows:
        out += b"\x02" + bytes((row[i] - previous[i]) & 0xFF for i in range(len(row)))
        previous = row
    return out


def _stream_file(plain: dict[int, bytes], packed: dict[int, bytes], hybrid: bool = False) -> bytes:
    """A file whose `packed` objects sit in one object stream, listed by a part table stream with
    the PNG predictor; with `hybrid`, a plain table lists the rest and points at that stream."""
    holder = max([*plain, *packed]) + 1
    table = holder + 1
    out = _head()
    offsets: dict[int, int] = {}
    for number in sorted(plain):
        offsets[number] = len(out)
        out += _obj(number, plain[number])
    header = b""
    body = b""
    for number in sorted(packed):
        header += b"%d %d " % (number, len(body))
        body += packed[number] + b"\n"
    data = header + body
    first = len(header)
    packed_data = zlib.compress(data)
    offsets[holder] = len(out)
    out += _obj(holder, b"<< /Type /ObjStm /N %d /First %d /Filter /FlateDecode /Length %d >>\nstream\n"
                % (len(packed), first, len(packed_data)) + packed_data + b"\nendstream")
    size = table + 1
    rows = []
    for number in range(size):
        if number in packed:
            index = sorted(packed).index(number)
            rows.append(bytes([2]) + holder.to_bytes(4, "big") + index.to_bytes(2, "big"))
        elif number in offsets:
            rows.append(bytes([1]) + offsets[number].to_bytes(4, "big") + bytes(2))
        elif number == table:
            rows.append(None)
        else:
            rows.append(bytes([0]) + bytes(4) + b"\xff\xff")
    table_at = len(out)
    rows[table] = bytes([1]) + table_at.to_bytes(4, "big") + bytes(2)
    stream = zlib.compress(_png_rows(rows))
    dictionary = (b"<< /Type /XRef /Size %d /W [1 4 2] /Root 1 0 R /Filter /FlateDecode "
                  b"/DecodeParms << /Predictor 12 /Columns 7 >> /Length %d >>" % (size, len(stream)))
    out += _obj(table, dictionary + b"\nstream\n" + stream + b"\nendstream")
    if not hybrid:
        return out + b"startxref\n%d\n%%%%EOF\n" % table_at
    # The plain table lists only the parts it holds, one subsection each, and leaves the packed
    # parts out, so a reader that knows only plain tables finds no entry for them.
    plain_rows = b"0 1\n0000000000 65535 f \n"
    for number in range(1, size):
        if number in offsets and number not in packed:
            plain_rows += b"%d 1\n%010d 00000 n \n" % (number, offsets[number])
        elif number == table:
            plain_rows += b"%d 1\n%010d 00000 n \n" % (number, table_at)
    xref_at = len(out)
    out += b"xref\n" + plain_rows
    out += b"trailer\n<< /Size %d /Root 1 0 R /XRefStm %d >>\nstartxref\n%d\n%%%%EOF\n" % (size, table_at, xref_at)
    return out


def _update(base: bytes, changed: dict[int, bytes], size: int, prev_at: int | None = None) -> bytes:
    """An incremental update: the changed objects and a plain table section pointing back."""
    previous = prev_at if prev_at is not None else int(base.rsplit(b"startxref", 1)[1].split()[0])
    out = base
    offsets = {}
    for number in sorted(changed):
        offsets[number] = len(out)
        out += _obj(number, changed[number])
    xref_at = len(out)
    section = b"xref\n"
    for number in sorted(offsets):
        section += b"%d 1\n%010d 00000 n \n" % (number, offsets[number])
    back = xref_at if prev_at == -1 else previous
    out += section + b"trailer\n<< /Size %d /Root 1 0 R /Prev %d >>\nstartxref\n%d\n%%%%EOF\n" % (size, back, xref_at)
    return out


def cases() -> dict[str, bytes]:
    """Every fixture by name. The names ending in a reason are read as unknown."""
    out: dict[str, bytes] = {}
    out["classic-mixed"] = _classic(_tree([
        _page(ARCH), _page(b"/MediaBox [0 0 1728 2592]", b"/Rotate 90"), _page(LETTER)]))
    out["stream-packed"] = _stream_file(
        {1: b"<< /Type /Catalog /Pages 2 0 R >>", 2: b"<< /Type /Pages /Kids [3 0 R 4 0 R 5 0 R] /Count 3 >>"},
        {3: _page(ARCH), 4: _page(ARCH), 5: _page(b"/MediaBox [0 0 842 595]")})
    out["hybrid"] = _stream_file(
        {1: b"<< /Type /Catalog /Pages 2 0 R >>", 2: b"<< /Type /Pages /Kids [3 0 R 4 0 R] /Count 2 >>",
         3: _page(LETTER)},
        {4: _page(b"/MediaBox [0 0 3024 2160]")}, hybrid=True)
    base = _classic(_tree([_page(ARCH), _page(ARCH)]))
    out["prev-chain"] = _update(base, {4: _page(LETTER)}, 5)
    out["crop-smaller"] = _classic(_tree([_page(ARCH + b" /CropBox [36 36 1036 736]"), _page(ARCH)]))
    out["crop-inherited"] = _classic(_tree([_page(ARCH), _page(ARCH), _page(ARCH + b" /CropBox [0 0 2592 1728]")],
                                           pages_extra=b"/CropBox [0 0 1000 700]"))
    out["media-inherited"] = _classic(_tree([_page(), _page(), _page(LETTER)], pages_extra=b"/MediaBox [0 0 3024 2160]"))
    indirect = _tree([_page(b"/MediaBox 6 0 R"), _page(b"/MediaBox [0 0 7 0 R 792]"), _page(b"/MediaBox [2592 1728 0 0]")])
    indirect[6] = b"[0 0 2592 1728]"
    indirect[7] = b"612"
    out["indirect-boxes"] = _classic(indirect)
    out["edge-1100-1101"] = _classic(_tree([
        _page(b"/MediaBox [0 0 1100 800]"), _page(b"/MediaBox [0 0 1101 800]"), _page(b"/MediaBox [0 0 800 1101]")]))
    out["tie"] = _classic(_tree([_page(ARCH), _page(LETTER)]))
    out["zero-crop"] = _classic(_tree([_page(ARCH + b" /CropBox [0 0 0 0]")]))

    # Unknown, never guessed.
    out["unknown-locked"] = _classic(_tree([_page(ARCH)]),
                                     trailer_extra=b"/Encrypt << /Filter /Standard /V 1 /R 2 /O <00> /U <00> /P -4 >> ")
    broken = _classic(_tree([_page(ARCH)]))
    out["unknown-damaged"] = broken.rsplit(b"startxref", 1)[0] + b"startxref\n9\n%%EOF\n"
    out["unknown-empty"] = b""
    out["unknown-not-a-pdf"] = b"Bid form, invented text.\n"
    cyc = _classic(_tree([_page(ARCH)]))
    out["unknown-prev-cycle"] = _update(cyc, {3: _page(LETTER)}, 4, prev_at=-1)
    deep: dict[int, bytes] = {1: b"<< /Type /Catalog /Pages 2 0 R >>"}
    depth = 40
    for level in range(depth):
        number = 2 + level
        parent = b"/Parent %d 0 R " % (number - 1) if level else b""
        deep[number] = b"<< /Type /Pages " + parent + b"/Kids [%d 0 R] /Count 1 >>" % (number + 1)
    deep[2 + depth] = b"<< /Type /Page /Parent %d 0 R " % (1 + depth) + ARCH + b" >>"
    out["unknown-deep-tree"] = _classic(deep)
    out["unknown-bomb"] = _bomb()
    many = 60
    out["unknown-many-parts"] = _classic(_tree([_page(ARCH) for _ in range(many)]))
    packed = out["stream-packed"]
    parms = b"/DecodeParms << /Predictor 12 /Columns 7 >>"
    assert packed.count(parms) == 1
    out["unknown-bad-parms"] = packed.replace(parms, b"/DecodeParms 42" + b" " * (len(parms) - len(b"/DecodeParms 42")))
    out["unknown-count-differs"] = _classic(_tree([_page(ARCH), _page(ARCH)])).replace(b"/Count 2", b"/Count 5", 1)
    return out


def _bomb() -> bytes:
    """A part table stream that unpacks past 16 MB."""
    out = _head()
    offsets = {}
    for number, body in sorted(_tree([_page(ARCH)]).items()):
        offsets[number] = len(out)
        out += _obj(number, body)
    table = 4
    table_at = len(out)
    rows = b""
    for number in range(table + 1):
        at = offsets.get(number, table_at if number == table else 0)
        rows += bytes([1 if number else 0]) + at.to_bytes(4, "big") + bytes(2)
    data = zlib.compress(rows + bytes(17 * 1024 * 1024), 9)
    out += _obj(table, b"<< /Type /XRef /Size %d /W [1 4 2] /Root 1 0 R /Filter /FlateDecode /Length %d >>\nstream\n"
                % (table + 1, len(data)) + data + b"\nendstream")
    return out + b"startxref\n%d\n%%%%EOF\n" % table_at


# --------------------------------------------------------------------------- what the pages show

# The read window of pdf_look.py's reader, in bytes from the start of a part.
READ_WINDOW = 8192


class _Shows:
    """What each page of one fixture shows, its parts numbered from `start` up: a content stream of
    its own lettering and a font of its own under its resources. `expected` holds, by page number,
    what the page copy has to carry: each content stream's bytes as the file writes them, the names
    under its resources, and its turn."""

    def __init__(self, case: str, start: int = 100):
        self.case = case.encode("ascii")
        self.next = start
        self.objects: dict[int, bytes] = {}
        self.fonts: dict[int, bytes] = {}
        self.expected: dict[int, dict] = {}

    def _number(self) -> int:
        self.next += 1
        return self.next - 1

    def stream(self, text: bytes, packed: bool = False, edge: bool = False) -> tuple[int, bytes]:
        """A content stream; packed with Flate, or with `edge` written so the reader's first window
        ends right after the `\\r` of the `\\r\\n` that follows the word `stream`."""
        number = self._number()
        data = zlib.compress(text) if packed else text
        head = b"<< " + (b"/Filter /FlateDecode " if packed else b"") + b"/Length %d" % len(data)
        if edge:
            opening = b"%d 0 obj\n" % number
            pad = READ_WINDOW - len(opening) - len(head) - len(b" >>\nstream\r")
            assert pad > 0
            self.objects[number] = head + b" " * pad + b" >>\nstream\r\n" + data + b"\nendstream"
        else:
            self.objects[number] = head + b" >>\nstream\n" + data + b"\nendstream"
        return number, data

    def font(self, name: bytes) -> int:
        number = self._number()
        self.fonts[number] = b"<< /Type /Font /Subtype /Type1 /BaseFont /" + name + b" >>"
        return number

    def lettering(self, at: int, font: bytes, part: int = 0) -> bytes:
        return b"BT /%s 12 Tf 72 %d Td (%s, page %d, part %d) Tj ET" % (font, 72 + 20 * part, self.case, at, part)

    def page(self, at: int, box: bytes = b"", extra: bytes = b"", rotate: int | None = None,
             own_resources: bool = True, inherited: tuple[list[str], int | None] = ([], None),
             parts: int = 1, packed: bool = False, edge: bool = False, indirect: bool = False) -> bytes:
        """A page body showing its own lettering. Where the page names no resources or turn of its
        own, `inherited` gives the ones its page group gives it."""
        font_name = b"F%d" % at
        streams = []
        for part in range(parts):
            number, data = self.stream(self.lettering(at, font_name, part), packed=packed, edge=edge and part == 0)
            streams.append((number, data))
        contents = (b"/Contents %d 0 R" % streams[0][0] if parts == 1
                    else b"/Contents [" + b" ".join(b"%d 0 R" % n for n, _d in streams) + b"]")
        body = b"<< /Type /Page /Parent 2 0 R " + box + b" " + extra + b" " + contents
        names, turn = inherited
        if own_resources:
            font = self.font(b"Invented-%s-%d" % (self.case, at))
            resources = b"<< /Font << /%s %d 0 R >> /ProcSet [/PDF /Text] >>" % (font_name, font)
            if indirect:
                holder = self._number()
                self.fonts[holder] = resources
                resources = b"%d 0 R" % holder
            body += b" /Resources " + resources
            names = [f"Font/{font_name.decode()}"]
        if rotate is not None:
            body += b" /Rotate %d" % rotate
            turn = rotate
        self.expected[at] = {"contents": [d for _n, d in streams], "resources": sorted(names), "rotate": turn}
        return body + b" >>"

    def group_font(self, name: bytes) -> tuple[bytes, list[str]]:
        """Resources a page group gives every page under it that names none of its own."""
        font = self.font(b"Invented-%s-group" % self.case)
        return b"/Resources << /Font << /%s %d 0 R >> >>" % (name, font), [f"Font/{name.decode()}"]


def content_cases() -> dict[str, tuple[bytes, dict[int, dict]]]:
    """The shapes of `cases()` with every page showing its own content, each with what its pages
    show by page number; and the shapes the page copy alone has to get right or refuse."""
    out: dict[str, tuple[bytes, dict[int, dict]]] = {}

    def classic(name: str, build) -> None:
        shows = _Shows(name)
        objects = build(shows)
        objects.update(shows.objects)
        objects.update(shows.fonts)
        out[name] = (_classic(objects), shows.expected)

    classic("classic-mixed", lambda s: _tree([
        s.page(1, ARCH), s.page(2, b"/MediaBox [0 0 1728 2592]", rotate=90), s.page(3, LETTER, packed=True)]))

    def stream_file(name: str, plain_pages: dict[int, tuple], packed_pages: dict[int, tuple], kids: list[int],
                    hybrid: bool = False) -> None:
        shows = _Shows(name)
        plain = {1: b"<< /Type /Catalog /Pages 2 0 R >>",
                 2: b"<< /Type /Pages /Kids [" + b" ".join(b"%d 0 R" % k for k in kids) + b"] /Count %d >>" % len(kids)}
        packed: dict[int, bytes] = {}
        for number, (at, kwargs) in plain_pages.items():
            plain[number] = shows.page(at, **kwargs)
        for number, (at, kwargs) in packed_pages.items():
            packed[number] = shows.page(at, **kwargs)
        plain.update(shows.objects)
        packed.update(shows.fonts)
        out[name] = (_stream_file(plain, packed, hybrid=hybrid), shows.expected)

    stream_file("stream-packed", {}, {3: (1, {"box": ARCH, "packed": True}), 4: (2, {"box": ARCH, "parts": 2}),
                                      5: (3, {"box": b"/MediaBox [0 0 842 595]", "rotate": 180})}, [3, 4, 5])
    stream_file("hybrid", {3: (1, {"box": LETTER})}, {4: (2, {"box": b"/MediaBox [0 0 3024 2160]", "rotate": 270})},
                [3, 4], hybrid=True)

    shows = _Shows("prev-chain")
    base_objects = _tree([shows.page(1, ARCH), shows.page(2, ARCH)])
    base_objects.update(shows.objects)
    base_objects.update(shows.fonts)
    base = _classic(base_objects)
    later = _Shows("prev-chain", start=shows.next)
    changed = {4: later.page(2, LETTER, rotate=90)}
    changed.update(later.objects)
    changed.update(later.fonts)
    expected = dict(shows.expected)
    expected.update(later.expected)
    out["prev-chain"] = (_update(base, changed, later.next), expected)

    classic("crop-smaller", lambda s: _tree([s.page(1, ARCH + b" /CropBox [36 36 1036 736]"), s.page(2, ARCH)]))

    def crop_inherited(s: _Shows) -> dict[int, bytes]:
        group, names = s.group_font(b"G1")
        given = (names, 180)
        return _tree([s.page(1, ARCH, own_resources=False, inherited=given),
                      s.page(2, ARCH, own_resources=False, inherited=given),
                      s.page(3, ARCH + b" /CropBox [0 0 2592 1728]", inherited=given)],
                     pages_extra=b"/CropBox [0 0 1000 700] /Rotate 180 " + group)

    classic("crop-inherited", crop_inherited)

    def media_inherited(s: _Shows) -> dict[int, bytes]:
        group, names = s.group_font(b"G1")
        return _tree([s.page(1, own_resources=False, inherited=(names, None)), s.page(2),
                      s.page(3, LETTER, rotate=270)], pages_extra=b"/MediaBox [0 0 3024 2160] " + group)

    classic("media-inherited", media_inherited)

    def indirect_boxes(s: _Shows) -> dict[int, bytes]:
        objects = _tree([s.page(1, b"/MediaBox 6 0 R", indirect=True), s.page(2, b"/MediaBox [0 0 7 0 R 792]"),
                         s.page(3, b"/MediaBox [2592 1728 0 0]", indirect=True)])
        objects[6] = b"[0 0 2592 1728]"
        objects[7] = b"612"
        return objects

    classic("indirect-boxes", indirect_boxes)
    classic("edge-1100-1101", lambda s: _tree([
        s.page(1, b"/MediaBox [0 0 1100 800]"), s.page(2, b"/MediaBox [0 0 1101 800]"),
        s.page(3, b"/MediaBox [0 0 800 1101]")]))
    classic("tie", lambda s: _tree([s.page(1, ARCH), s.page(2, LETTER)]))
    classic("zero-crop", lambda s: _tree([s.page(1, ARCH + b" /CropBox [0 0 0 0]")]))

    # The first page's content stream starts right past the reader's first window: the `\r\n` after
    # the word `stream` is split by the window's end.
    classic("stream-at-edge", lambda s: _tree([s.page(1, ARCH, edge=True), s.page(2, LETTER)]))
    # A page group with no list of its pages, counted as one of the file's two pages.
    shows = _Shows("group-without-pages")
    objects = {1: b"<< /Type /Catalog /Pages 2 0 R >>",
               2: b"<< /Type /Pages /Kids [3 0 R 4 0 R] /Count 2 >>",
               3: shows.page(1, ARCH),
               4: b"<< /Type /Pages /Parent 2 0 R /Count 0 >>"}
    objects.update(shows.objects)
    objects.update(shows.fonts)
    out["group-without-pages"] = (_classic(objects), {})
    return out
