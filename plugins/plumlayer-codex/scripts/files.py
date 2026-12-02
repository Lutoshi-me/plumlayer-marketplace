"""files.py: the plain file steps of a Plumlayer run, the same on every computer.

    sh '<scripts path>/run.sh' files.py copy '<from>' '<to>'
    sh '<scripts path>/run.sh' files.py append '<file>' <<'EOF'
    <lines>
    EOF
    sh '<scripts path>/run.sh' files.py append '<file>' --from '<another file>'
    sh '<scripts path>/run.sh' files.py empty '<file>'
    sh '<scripts path>/run.sh' files.py new '<file>' <<'EOF'
    <lines>
    EOF
    sh '<scripts path>/run.sh' files.py time '<file>'
    sh '<scripts path>/run.sh' files.py now
    sh '<scripts path>/run.sh' files.py lines '<file>'
    sh '<scripts path>/run.sh' files.py folder '<folder>'
    sh '<scripts path>/run.sh' files.py move '<from>' '<to>'
    sh '<scripts path>/run.sh' files.py unzip '<archive>' '<folder>'
    sh '<scripts path>/run.sh' files.py packages '<package list file>'
    sh '<scripts path>/run.sh' files.py rows '<answer>'
    sh '<scripts path>/run.sh' files.py rows '<answer>' '<to>' [--list <path>] [<field> ...]

copy   copies a file, such as a Plumlayer answer Claude Code saved, to <to>, making its folders.
append  adds the lines on standard input to the end of <file>, making it and its folders, and ends
        what it adds with a line break. With --from, it adds that file's lines instead, so a long
        section reaches the file without passing through the agent's context.
empty   makes <file> empty where it is not there yet, and leaves a file already there as it is.
new     makes <file> holding the lines on standard input, making its folders, and refuses, changing
        nothing, where <file> is already there: one start of a runner gets one file of its own.
time    writes the time now, UTC, as 2026-01-31T14:05:09Z, over <file>.
now     prints the time now, UTC, as `now 2026-01-31T14:05:09Z 20260131-140509`: the time a line
        carries, then the same time as a folder name takes it. It writes nothing.
lines   counts the lines of <file>, a last line with no line break included, and prints
        `lines <n> <file>`. It reads the file anywhere the user's own account can, and writes
        nothing.
folder  makes the folder and the folders above it; a folder already there is fine.
move    renames a file; both places are in the runs folder, and a file already at <to> is never
        written over.
unzip   unpacks a .zip file into <folder>, refusing any other file and an entry that names a
        place outside the folder, is a link, or has a link on its way or at its own name.
packages  reads a saved package list and prints `packages <n>`, then one line per package with
        its id, name, tradeCode, codes and manualSections, and changes nothing.
rows    reads a Plumlayer answer saved to a file, one in the runs folder or one Claude Code saved,
        at most 4 MB: a JSON answer, or a list of content blocks whose text blocks each hold one.
        Its rows are each list of objects at its top or one level down, named by its path: `-` for
        a list at the top, otherwise `rows`, `sheets`, `referenceRows.rows` and so on. With no
        <to>, it prints `rows <path> <n>; <path> <n> bytes <b> <answer>`, then ` matched <m>`,
        ` truncated <true or false>` and ` nextOffset <k>` where the answer's top carries them, and
        writes nothing. With <to>, it writes one JSON line per row of the one list to <to>, a new
        file, keeping only the fields named, in their order, or every field where none is named,
        and prints `rows <path> <n> <to>` and the same paging fields. Where the answer holds more
        than one list, --list names the one to write. It refuses an answer it cannot read, more
        than one list with no --list, a --list path the answer lacks, and a <to> already there,
        and on a refusal writes nothing.

append and new check their file first, then take the lines on standard input; where none come,
from a terminal, an empty input or a pipe no one writes to, they refuse and change nothing
(`_stdin.py`: a pipe left open with nothing in it is waited on for at most two seconds), so
neither stays open.

Each prints one line, `copied <to>`, `appended <n> lines to <file>`, `empty <file>`,
`new <file>`, `time <file>`, `now <time> <stamp>`, `lines <n> <file>`, `folder <folder>`, `moved <to>`,
`unpacked <n> files into <folder>` or the `rows` line above, or one plain sentence and exits 1.

These are Plumlayer's own steps: run.sh starts this script through _guard.py, which lets it change
files only in the Plumlayer runs folder, `~/.plumlayer/runs`. A <to>, <file>, <folder> or move
outside it is stopped before anything changes. The file copied, or added with --from, is one in
the runs folder or a Plumlayer answer Claude Code saved in a `tool-results` folder under its own
`projects` folder, since a copy of any other file would let the file tools read it without a
question; so is the answer rows reads. The archive unpacked can be anywhere the user's own account can read, since a delivery
comes as a zip from wherever it was saved.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import sys
import time as clock
import zipfile
import zlib


PACKAGE_FIELDS = ("id", "name", "tradeCode", "codes", "manualSections")


def fail(sentence: str) -> int:
    print(sentence)
    return 1


def _plain(path: str) -> str:
    """The real path in one comparable form; on Windows `\\\\?\\C:\\x` and `C:\\x` are one place."""
    real = os.path.normcase(os.path.realpath(path))
    if os.name == "nt" and real.startswith("\\\\?\\") and real[5:6] == ":":
        real = real[4:]
    return real


def _within(real: str, folder: str) -> bool:
    folder = _plain(folder)
    return real.startswith(folder.rstrip(os.sep) + os.sep)


def plumlayer_source(path: str) -> bool:
    """A file copy and append --from may read: one in the Plumlayer runs folder, or a Plumlayer
    answer Claude Code saved in a `tool-results` folder of its own. A copy that reached any other
    file would carry it where the file tools read without a question."""
    real = _plain(path)
    home = os.path.expanduser("~")
    if _within(real, os.path.join(home, ".plumlayer", "runs")):
        return True
    config = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(home, ".claude")
    projects = _plain(os.path.join(config, "projects"))
    return _within(real, projects) and "tool-results" in real[len(projects):].split(os.sep)[:-1]


def copy(source: str, target: str) -> int:
    if not os.path.isfile(source):
        return fail(f"Plumlayer could not copy {source}: there is no such file.")
    if not plumlayer_source(source):
        return fail(f"Plumlayer did not copy {source}: it copies only a file in the Plumlayer folder or a "
                    f"Plumlayer answer Claude Code saved.")
    os.makedirs(os.path.dirname(os.path.abspath(target)) or ".", exist_ok=True)
    shutil.copyfile(source, target)
    print(f"copied {target}")
    return 0


def append(target: str, *rest: str) -> int:
    if rest:
        if len(rest) != 2 or rest[0] != "--from":
            return fail("Plumlayer was asked for a file step it does not have.")
        if not os.path.isfile(rest[1]):
            return fail(f"Plumlayer could not add {rest[1]}: there is no such file.")
        if not plumlayer_source(rest[1]):
            return fail(f"Plumlayer did not add {rest[1]}: it adds only a file in the Plumlayer folder or a "
                        f"Plumlayer answer Claude Code saved.")
        with open(rest[1], encoding="utf-8", errors="replace", newline="") as handle:
            text = handle.read()
    else:
        if os.path.isdir(target):
            return fail(f"Plumlayer did not add to {target}: a folder is there.")
        text = _piped_lines()
        if text is None:
            return fail(f"Plumlayer did not add to {target}: no lines came on standard input.")
    lines = text.splitlines()
    while lines and not lines[-1].strip():
        lines.pop()
    os.makedirs(os.path.dirname(os.path.abspath(target)) or ".", exist_ok=True)
    # A file written whole may lack its last line break; the first added line starts a line of its own.
    unended = False
    if lines and os.path.isfile(target) and os.path.getsize(target):
        with open(target, "rb") as handle:
            handle.seek(-1, os.SEEK_END)
            unended = handle.read(1) not in (b"\n", b"\r")
    with open(target, "a", encoding="utf-8", newline="\n") as handle:
        if unended:
            handle.write("\n")
        for line in lines:
            handle.write(line + "\n")
    print(f"appended {len(lines)} lines to {target}")
    return 0


def empty(target: str) -> int:
    if os.path.isdir(target):
        return fail(f"Plumlayer did not make {target}: a folder is there.")
    os.makedirs(os.path.dirname(os.path.abspath(target)) or ".", exist_ok=True)
    if not os.path.exists(target):
        open(target, "x", encoding="utf-8").close()
    print(f"empty {target}")
    return 0


def _piped_lines() -> str | None:
    """The text piped in on standard input, or None where nothing is (`_stdin.py`)."""
    from _stdin import NothingPiped, piped

    try:
        return piped().decode("utf-8", errors="replace")
    except NothingPiped:
        return None


def new(target: str) -> int:
    if os.path.exists(target):
        return fail(f"Plumlayer did not make {target}: it is already there.")
    text = _piped_lines()
    if text is None:
        return fail(f"Plumlayer did not make {target}: no lines came on standard input.")
    lines = text.splitlines()
    while lines and not lines[-1].strip():
        lines.pop()
    os.makedirs(os.path.dirname(os.path.abspath(target)) or ".", exist_ok=True)
    try:
        # Made only where nothing is there yet, in one step, so two starts never share a file.
        with open(target, "x", encoding="utf-8", newline="\n") as handle:
            for line in lines:
                handle.write(line + "\n")
    except FileExistsError:
        return fail(f"Plumlayer did not make {target}: it is already there.")
    print(f"new {target}")
    return 0


def time(target: str) -> int:
    os.makedirs(os.path.dirname(os.path.abspath(target)) or ".", exist_ok=True)
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(clock.strftime("%Y-%m-%dT%H:%M:%SZ", clock.gmtime()) + "\n")
    print(f"time {target}")
    return 0


def now() -> int:
    moment = clock.gmtime()
    print(f"now {clock.strftime('%Y-%m-%dT%H:%M:%SZ', moment)} {clock.strftime('%Y%m%d-%H%M%S', moment)}")
    return 0


def lines(source: str) -> int:
    if not os.path.isfile(source):
        return fail(f"Plumlayer could not count the lines of {source}: there is no such file.")
    count = 0
    last = b""
    with open(source, "rb") as handle:
        while True:
            block = handle.read(1 << 20)
            if not block:
                break
            count += block.count(b"\n")
            last = block[-1:]
    if last not in (b"", b"\n"):
        count += 1  # a last line with no line break is a line too
    print(f"lines {count} {source}")
    return 0


def folder(target: str) -> int:
    os.makedirs(target, exist_ok=True)
    print(f"folder {target}")
    return 0


def move(source: str, target: str) -> int:
    if not os.path.isfile(source):
        return fail(f"Plumlayer could not move {source}: there is no such file.")
    if os.path.lexists(target):
        return fail(f"Plumlayer did not move {source}: {target} is already there.")
    os.makedirs(os.path.dirname(os.path.abspath(target)) or ".", exist_ok=True)
    os.rename(source, target)
    print(f"moved {target}")
    return 0


def unzip(archive: str, target: str) -> int:
    # Only a file named as a zip: a Word, Excel or PowerPoint file is a zip inside, and unpacking
    # one would let the file tools read it without a question.
    if not archive.lower().endswith(".zip"):
        return fail(f"Plumlayer did not unpack {archive}: it unpacks only a .zip file.")
    try:
        bundle = zipfile.ZipFile(archive)
    except (OSError, zipfile.BadZipFile, ValueError, NotImplementedError, RuntimeError):
        return fail(f"Plumlayer could not open {archive} as a zip file.")
    base = os.path.realpath(target)
    with bundle:
        entries = bundle.infolist()
        places = []
        for entry in entries:
            kind = (entry.external_attr >> 16) & 0o170000
            parts = entry.filename.replace("\\", "/").split("/")
            # Each entry names a plain place below the folder: no `..`, no drive or root (on Windows
            # no colon at all, which also names a second stream), and no link already on its way or
            # at its own name, so the place checked is the place written.
            drive = len(parts[0]) >= 2 and parts[0][1] == ":" and parts[0][0].isalpha()
            plain = kind != stat.S_IFLNK and parts[0] != "" and not drive and \
                not (os.name == "nt" and ":" in entry.filename) and not any(part == ".." for part in parts)
            at = base
            for part in parts if plain else ():
                if not part:
                    continue
                at = os.path.join(at, part)
                if os.path.islink(at) or getattr(os.path, "isjunction", lambda _p: False)(at):
                    plain = False
                    break
            if not plain:
                return fail(f"Plumlayer did not unpack {archive}: {entry.filename} names a place outside "
                            f"the folder.")
            places.append(at)
        os.makedirs(base, exist_ok=True)
        count = 0
        try:
            # Each entry is written to the very place checked above, never to a name the zip
            # library would make of it.
            for entry, at in zip(entries, places):
                if entry.is_dir() or entry.filename.endswith(("/", "\\")):
                    os.makedirs(at, exist_ok=True)
                    continue
                os.makedirs(os.path.dirname(at), exist_ok=True)
                with bundle.open(entry) as source, open(at, "wb") as out:
                    shutil.copyfileobj(source, out)
                count += 1
        except (zipfile.BadZipFile, RuntimeError, NotImplementedError, EOFError, ValueError, zlib.error):
            return fail(f"Plumlayer could not unpack {archive}: the zip file is damaged or locked, "
                        f"after {count} files.")
    print(f"unpacked {count} files into {target}")
    return 0


def packages(source: str) -> int:
    try:
        with open(source, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return fail(f"Plumlayer could not read {source} as a package list.")
    rows = data.get("packages") if isinstance(data, dict) else data
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        return fail(f"{source} holds no package list.")
    print(f"packages {len(rows)}")
    for row in rows:
        print(json.dumps({key: row.get(key) for key in PACKAGE_FIELDS}, ensure_ascii=False))
    return 0


# The largest answer rows reads: 4 MiB. The largest saved on a measured run was about 770 KB.
ROWS_MAX_BYTES = 4 * 1024 * 1024
# The paging fields an answer carries at its top, printed where they are there.
ROWS_PAGING = ("matched", "truncated", "nextOffset")


class _Unread(Exception):
    pass


def _row_lists(data) -> list[tuple[str, list]]:
    """Each list of objects at the answer's top or one level down, with its path, in the answer's order."""
    def holds_rows(value) -> bool:
        return isinstance(value, list) and all(isinstance(item, dict) for item in value)

    if holds_rows(data):
        return [("-", data)]
    found = []
    if isinstance(data, dict):
        for key, value in data.items():
            if holds_rows(value):
                found.append((key, value))
            elif isinstance(value, dict):
                found += [(f"{key}.{inner}", rows_) for inner, rows_ in value.items() if holds_rows(rows_)]
    return found


def _text_block(item: dict) -> bool:
    return item.get("type") == "text" and isinstance(item.get("text"), str)


# The types a saved answer's content block has. A list holding an object of any other type is a
# list of rows, whatever its rows call their own `type`.
_BLOCK_TYPES = ("text", "image", "audio", "resource", "resource_link", "document")


def _content_blocks(data) -> bool:
    """A saved answer's content blocks: each an object of a block's type, each `text` one holding
    its text, one at least a text block. A block of another type beside the text, an image say,
    is no row and is left out."""
    return isinstance(data, list) and bool(data) and all(
        isinstance(item, dict) and item.get("type") in _BLOCK_TYPES
        and (item["type"] != "text" or isinstance(item.get("text"), str)) for item in data) and any(
        _text_block(item) for item in data)


def _read_answer(source: str) -> tuple[list[tuple[str, list]], dict, int]:
    """(its lists of rows, its paging fields, its size in bytes), or _Unread with the sentence to print."""
    refused = (f"Plumlayer did not read {source}: it reads only a file in the Plumlayer folder or in a folder "
               f"where Claude Code saves answers.")
    if not plumlayer_source(source):
        raise _Unread(refused)
    try:
        # An ordinary file only, asked before it is opened, since opening a pipe would wait on it.
        if not stat.S_ISREG(os.stat(source).st_mode):
            raise _Unread(refused)
        with open(source, "rb") as handle:
            facts = os.fstat(handle.fileno())
            if not stat.S_ISREG(facts.st_mode):
                raise _Unread(refused)
            if facts.st_size > ROWS_MAX_BYTES:
                raise _Unread(f"Plumlayer did not read {source}: it is larger than 4 MB.")
            body = handle.read(ROWS_MAX_BYTES + 1)
    except OSError:
        raise _Unread(refused)
    if len(body) > ROWS_MAX_BYTES:
        raise _Unread(f"Plumlayer did not read {source}: it is larger than 4 MB.")
    try:
        data = json.loads(body.decode("utf-8"))
        answers = [json.loads(item["text"]) for item in data if _text_block(item)] \
            if _content_blocks(data) else [data]
    except (UnicodeDecodeError, ValueError, RecursionError):
        raise _Unread(f"Plumlayer could not read {source} as a Plumlayer answer.")
    found: dict[str, list] = {}
    paging: dict = {}
    for answer in answers:
        for path, rows_ in _row_lists(answer):
            found.setdefault(path, []).extend(rows_)
        if isinstance(answer, dict):
            for key in ROWS_PAGING:
                if key in answer and key not in paging:
                    paging[key] = answer[key]
    return list(found.items()), paging, len(body)


def _paging_text(paging: dict) -> str:
    return "".join(f" {key} {json.dumps(paging[key], ensure_ascii=False)}" for key in ROWS_PAGING if key in paging)


def rows(source: str, *rest: str) -> int:
    usage = "Plumlayer was asked for a file step it does not have."
    target = None
    named = None
    fields: list[str] = []
    if rest:
        target, rest = rest[0], list(rest[1:])
        if target.startswith("--"):
            return fail(usage)
        while rest:
            word = rest.pop(0)
            if word == "--list":
                if named is not None or not rest:
                    return fail(usage)
                named = rest.pop(0)
            elif word.startswith("--"):
                return fail(usage)
            else:
                fields.append(word)
    try:
        lists, paging, size = _read_answer(source)
    except _Unread as unread:
        return fail(str(unread))
    if target is None:
        counts = "; ".join(f"{path} {len(rows_)}" for path, rows_ in lists) or "none"
        print(f"rows {counts} bytes {size} {source}{_paging_text(paging)}")
        return 0
    paths = ", ".join(path for path, _rows in lists) or "none"
    if named is not None:
        chosen = [(path, rows_) for path, rows_ in lists if path == named]
        if not chosen:
            return fail(f"Plumlayer did not write {target}: {source} holds no list of rows at {named} "
                        f"(it holds {paths}); name one with --list <path>.")
    else:
        # A list with rows in it is the one meant, where only one has any.
        full = [(path, rows_) for path, rows_ in lists if rows_]
        chosen = full if full else lists
        if not chosen:
            return fail(f"Plumlayer did not write {target}: {source} holds no list of rows.")
        if len(chosen) > 1:
            return fail(f"Plumlayer did not write {target}: {source} holds more than one list of rows "
                        f"({', '.join(path for path, _rows in chosen)}); name one with --list <path>.")
    path, rows_ = chosen[0]
    try:
        # Every byte of the new file is made before the file is, so a row that cannot be written
        # (text that is no UTF-8, a lone surrogate say) refuses with nothing left behind.
        body = "".join(json.dumps({key: row.get(key) for key in fields} if fields else row, ensure_ascii=False) + "\n"
                       for row in rows_).encode("utf-8")
    except (ValueError, RecursionError):
        return fail(f"Plumlayer could not read {source} as a Plumlayer answer.")
    if os.path.lexists(target):
        return fail(f"Plumlayer did not write {target}: it is already there.")
    os.makedirs(os.path.dirname(os.path.abspath(target)) or ".", exist_ok=True)
    made = False
    try:
        # Made only where nothing is there yet, in one step, so a file already there is never written over.
        with open(target, "xb") as handle:
            made = True
            handle.write(body)
    except FileExistsError:
        return fail(f"Plumlayer did not write {target}: it is already there.")
    except PermissionError:
        raise
    except OSError:
        # A write that stopped part way, a full disk say, leaves no part of the file behind. Only a
        # file this call made is removed: an open that failed made none.
        if made:
            try:
                os.remove(target)
            except OSError:
                pass
        return fail(f"Plumlayer did not write {target}: the write did not finish.")
    print(f"rows {path} {len(rows_)} {target}{_paging_text(paging)}")
    return 0


def main(argv: list[str]) -> int:
    usage = "Plumlayer was asked for a file step it does not have."
    if not argv:
        return fail(usage)
    step, args = argv[0], argv[1:]
    steps = {"copy": (copy, (2,)), "append": (append, (1, 3)), "empty": (empty, (1,)), "new": (new, (1,)),
             "time": (time, (1,)), "now": (now, (0,)), "lines": (lines, (1,)), "folder": (folder, (1,)), "move": (move, (2,)),
             "unzip": (unzip, (2,)), "packages": (packages, (1,)), "rows": (rows, None)}
    if step not in steps or (len(args) not in steps[step][1] if steps[step][1] else not args):
        return fail(usage)
    try:
        return steps[step][0](*args)
    except PermissionError as refused:
        return fail(str(refused) or "Plumlayer could not change that file.")
    except OSError as error:
        return fail(f"Plumlayer could not finish the file step: {error.strerror or error}.")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
