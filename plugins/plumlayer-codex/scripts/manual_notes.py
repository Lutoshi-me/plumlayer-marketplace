"""
manual_notes.py: print one package's manual as its manual parts read it, for the package's review
and its standard lines unit in window 3 of a scope run.

    sh run.sh manual_notes.py --run '<run folder>' --review <review unit id> [--start <n>]
    sh run.sh manual_notes.py --run '<run folder>' --review <review unit id> --items <2-3, or 4,7>

Every page of a package's manual sections is read by the package's manual parts before its
review, and its standard lines are written by its standard lines unit, the last unit of the
package's chain (`plan_inventory.py`, window 3). This script reads the run folder alone, no record:

  plan/window-3.json     the package's chain and each part's spans;
  read-plan.md           its `## Manual sections not read`, each section or run of pages no unit
                         reads, with its reason, this package's lines;
  plan/spec-sections.json  the section list the lead copied from the record, for each section's
                         title and pages, and the count of sections on the project;
  plan/packages.json     the package's `manualSections`, so a section it lists that no part
                         reads still has its line;
  ledger.md             each unit's latest `verified` line and its skipped note, through
                         `unit_report.unit_history` and `plan_inventory.settled_units`;
  reports/               each unit's report of the read its latest `verified` line checked, chosen
                         as the pass summary chooses it (`pass_summary.report_of_read`).

A part's report is read only where its latest `verified` line reads ok and the report check holds
that report whole for its kind, its `spans read:` and `section lines:` held to the part's planned
spans as its runner held them. A part whose report of that read was written from the record is
printed as `not known, report written from the record`; a part whose latest `verified` line reads
mismatch, one with no `verified` line, and one skipped are printed as `not read`, with their
spans. A planned span the verified report leaves off its `spans read:` line, as a part does for a
section whose manual changed, left the package or was removed, is printed as `not read` with the
reason the part named for it on `sections not checked:`. A line in the report's shape is never
taken as proof that a section was read.

What it prints, in this order:

  sections on the project: <n>
  not read: <code> pages <a> to <b>, <the reason>              one per span or section, or `none`
  not known: <code> pages <a> to <b>, <the reason>
  items: <n> left, <n> silence, by shape <shape> <n>, ...; list <the saved list's path>
  changed since the list was saved: <part unit id>, read <k>   one per part re-read since
  section <code>: <its title>, pages <a> to <b> of <fileId>   one per section the package lists,
                                                              a part's or not; one with no pages
                                                              says its pages are not known, and
                                                              one the section list lacks says so
  part <unit id>: <ok, not read or not known>
    section line <span> | puts: <...> | rows: <n> | items <the numbers of its items, or none>
    silent sections: / compared: / sections not checked: <each entry the part's report names>
  standard lines: <how the unit ended>, then each entry of its `standard lines:` line

The output stops before it passes CAP characters. Its last line then reads `cut at line <n> of <m>;
the rest: <the command with --start <n>>`, so the reader runs every continuation.

The items are each item of a verified part's section line's `left:` field, split as the report
check splits it, with its shape (`unit_report.left_item_shape`: one of the five shapes, or
`outside`), and its `silence:` field as one item. Each left item is paired with the first `not
written:` line of the same part and read, not yet paired, with the same section code and row. The
first run for a package saves them, numbered in order, to `reports/<the first review's id>-items.txt`
(one JSON object a line), a package whose parts left none among them; a later run keeps every
saved number, appends with new numbers each item a part's current verified report holds that the
list does not, marks a saved item no current report holds `gone`, and saves the list again. An item
is known by its part, kind, span and words and by which occurrence of those it is in its part's
report, so an item a report holds twice keeps two numbers. No item's text is printed in the index:
`--items` reads the saved list alone, merging and saving nothing, and prints the items it names,
`item <k>: <shape> | <part> | <span> | <the item>`, with ` | gone` where the list marks it so, each
whole, stopping before CAP with `cut at item <k>; the rest: <the command with --items naming those
not printed>`. CAP is held to the items printed before that line, which it does not count, and an
item longer than CAP is printed whole.

Exit codes: 0 printed; 1 a named failure, one line on stderr (no window 3 plan file, a review the
plan does not carry); 2 argparse rejected the invocation.

Exit 1 also names an `--items` number the list does not hold, and a list not yet saved.

Grounding role: reads files and copies lines, and writes the package's list of items in the run
folder. It reads no record, and no line it prints says a page was read that no verified report
says was read.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import manual_parts  # noqa: E402
import pass_summary  # noqa: E402
import plan_inventory  # noqa: E402
import unit_report  # noqa: E402

CAP = 24_000
# A line of the read plan's `## Manual sections not read`, as plan_inventory.py writes it.
NOT_READ_LINE_RE = re.compile(r"^[1-9][0-9]*\. (\S+)(?: pages ([1-9][0-9]*) to ([1-9][0-9]*))? on (\S+), package \S+: (.+)$")
PART_ITEMS = ("silent sections", "compared", "sections not checked")
NOT_KNOWN = "not known, report written from the record"


class NotesError(Exception):
    pass


def _span_said(span: dict) -> str:
    return f"{span['code']} p{span['fromPage']}-p{span['toPage']} of {span['fileId']}" + (
        f" (section p{span['pageStart']}-p{span['pageEnd']})"
        if (span["fromPage"], span["toPage"]) != (span["pageStart"], span["pageEnd"]) else ""
    )


def _pages(span: dict) -> str:
    return f"{span['code']} pages {span['fromPage']} to {span['toPage']}"


def unit_state(run: Path, unit: str, kind: str, settled: set[str], skipped: dict[str, str],
               spans: list[str] | None = None) -> tuple[str, dict]:
    """
    `ok` with the report's sections, `not known`, `not read` or `skipped`, for one unit of the
    chain. A manual part's report is held to its planned spans, as its runner's check held it.
    """
    if unit in skipped:
        return "skipped", {}
    if unit not in settled:
        return "not read", {}
    history = unit_report.unit_history(run / pass_summary.LEDGER_NAME, "3", unit)
    if history["latest"] is None or history["latest"][1]["result"] != "ok":
        return "not read", {}
    read, _verified = history["latest"]
    path, restored, problems = pass_summary.report_of_read(
        run / pass_summary.REPORTS_FOLDER, unit, read, history["dispatches"], kind,
    )
    if problems:
        return ("not known" if restored else "not read"), {}
    text = unit_report.report_text(path.read_bytes()) or ""
    if spans is not None:
        broken, mismatches = unit_report.problems(text, kind, spans=spans)
        if broken or any(m.startswith(("spans", "section lines")) for m in mismatches):
            return "not held", {}
    return "ok", unit_report.sections(text, unit_report.LABELS[kind])


def _unread_reason(found: dict, code: str) -> str:
    """The reason a part named on `sections not checked:` for a section it left unread."""
    for entry in unit_report._report_items(found.get("sections not checked", [])):
        words = entry.split(None, 1)
        if words and words[0] == code and len(words) > 1:
            return words[1].strip()
    return "its manual part's report does not name these pages as read"


def _section_line(code: str, row: dict | None) -> str:
    """A section's title and pages off the section list, or what of them is not known."""
    if row is None:
        return f"section {code}: not on the section list, so its title and pages are not known"
    title = row.get("title") if isinstance(row.get("title"), str) and row.get("title") else None
    said = title or "no title on the section list"
    start, end, file_id = row.get("pageStart"), row.get("pageEnd"), row.get("fileId")
    if type(start) is int and type(end) is int and isinstance(file_id, str) and file_id:
        return f"section {code}: {said}, pages {start} to {end} of {file_id}"
    return f"section {code}: {said}, its pages are not known"


# --------------------------------------------------------------------------- #
# The items the parts handed on, numbered and saved
# --------------------------------------------------------------------------- #

# Where a package's items are saved, and in what shape: `unit_report.items_path` and
# `unit_report.load_items`. Each part's line holds the verified read the list was made from and the
# latest one read since.
SILENCE = unit_report.ITEM_SILENCE
_ROW_OF_ITEM_RE = re.compile(r" for (scopeItem:[^\s,;()]+|no row) because ")
items_path = unit_report.items_path
load_items = unit_report.load_items


def _span_id(span: str):
    """A span as the report check matches it, with or without its `(section ...)` ending."""
    return unit_report.span_key(span) or " ".join(span.split())


def _item_key(item: dict) -> tuple:
    return (item["part"], item["kind"], _span_id(item["span"]), " ".join(item["text"].split()))


def _identities(items: list[dict]) -> list[tuple]:
    """
    Each item's identity: its key and which occurrence of that key it is, in the order given. A
    part's report holding one item twice gives two items, each its own number and its own pairing;
    the saved list, in number order, gives each key's occurrences in the order they were numbered.
    """
    seen: dict[tuple, int] = {}
    out = []
    for item in items:
        key = _item_key(item)
        out.append((key, seen.get(key, 0)))
        seen[key] = seen.get(key, 0) + 1
    return out


def _section_code(where: str) -> str:
    words = where.split()
    if words and words[0].lower() == "section" and len(words) > 1:
        return words[1]
    return words[0] if words else ""


def item_row(text: str) -> str | None:
    """The row a left item names, a subject or `no row`, or None where it names neither."""
    match = _ROW_OF_ITEM_RE.search(f" {text.strip()}")
    return match.group(1) if match else None


def _pair(items: list[dict], not_written: list[str]) -> None:
    """
    Each left item's `not_written`: the first `not written:` line of the same part and read, not yet
    paired, with the same section code and the same row, or None where none matches.
    """
    free = [(line, unit_report.not_written_fields(line)) for line in not_written]
    for item in items:
        item["not_written"] = None
        if item["kind"] != "left":
            continue
        code, row = _section_code(item["span"]), item_row(item["text"])
        for at, (line, fields) in enumerate(free):
            if fields and row and _section_code(fields[0]) == code and fields[2].strip("`") == row:
                item["not_written"] = line
                del free[at]
                break


def part_items(unit: str, read: int, found: dict) -> list[dict]:
    """A verified part's items, in the order its section lines give them: each item of a line's
    `left:` field, then its `silence:` field as one item."""
    out: list[dict] = []
    for line in unit_report._section_lines(found):
        fields = unit_report._SECTION_LINE_RE.match(line)
        if fields is None:
            continue
        span = fields.group(1).strip()
        for text in unit_report.left_items(fields.group(4)):
            out.append({"kind": "left", "shape": unit_report.left_item_shape(text), "part": unit, "read": read,
                        "span": span, "text": text})
        if fields.group(5).strip() != "none":
            out.append({"kind": SILENCE, "shape": SILENCE, "part": unit, "read": read, "span": span,
                        "text": fields.group(5).strip()})
    _pair(out, unit_report._report_items(found.get("not written", [])))
    return out


def _save_items(path: Path, parts: dict[str, dict], items: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in [*parts.values(), *items])
    temporary = path.with_name(path.name + ".part")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def merge_items(path: Path, current: list[dict], reads: dict[str, int]) -> tuple[list[dict], list[str]]:
    """
    The saved list brought up to the parts' current verified reports, saved again, and the
    `changed since the list was saved:` lines: every saved item keeps its number, an item a current
    report holds that the list does not is appended with the next number, and a saved item no
    current report holds is marked gone. An item is known by its key and which occurrence of that
    key it is (`_identities`), so an item a report holds twice is two items, and neither is marked
    gone while the report holds both. The first run for a package numbers the items in order.
    """
    saved = load_items(path)
    parts, items = saved if saved is not None else ({}, [])
    changed: list[str] = []
    for unit, read in reads.items():
        if unit in parts:
            parts[unit]["latest"] = read
            if read != parts[unit]["read"]:
                changed.append(f"changed since the list was saved: {unit}, read {read}")
        else:
            parts[unit] = {"part": unit, "read": read, "latest": read}
    now = dict(zip(_identities(current), current))
    ordered = sorted(items, key=lambda item: item["number"])
    for identity, item in zip(_identities(ordered), ordered):
        fresh = now.pop(identity, None)
        item["gone"] = fresh is None
        if fresh is not None:
            item["read"], item["shape"], item["not_written"] = fresh["read"], fresh["shape"], fresh["not_written"]
    number = max((item["number"] for item in items), default=0)
    for identity, item in zip(_identities(current), current):
        if identity in now:
            number += 1
            items.append({"number": number, **item, "gone": False})
    _save_items(path, parts, items)
    return items, changed


def items_line(items: list[dict], path: Path) -> str:
    live = [item for item in items if not item["gone"]]
    left = [item for item in live if item["kind"] == "left"]
    counts = [(shape, sum(1 for item in left if item["shape"] == shape))
              for shape in (*unit_report.LEFT_SHAPES, unit_report.LEFT_OUTSIDE)]
    by_shape = ", ".join(f"{shape} {n}" for shape, n in counts if n) or "none"
    return (f"items: {len(left)} left, {len(live) - len(left)} silence, by shape {by_shape}; "
            f"list {path.as_posix()}")


def item_said(item: dict) -> str:
    return (f"item {item['number']}: {item['shape']} | {item['part']} | {item['span']} | {item['text']}"
            + (" | gone" if item["gone"] else ""))


def items(run: Path, review: str) -> list[dict]:
    """The package's items, as the saved list holds them once the index has run."""
    return _read(run, review)[1]


def notes(run: Path, review: str) -> list[str]:
    """The lines the index prints, the package's saved list of items brought up to date."""
    return _read(run, review)[0]


def _read(run: Path, review: str) -> tuple[list[str], list[dict]]:
    plan_path = run / "plan" / "window-3.json"
    try:
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise NotesError(f"no window 3 plan file to read at {plan_path}: {e}") from e
    # A second review (its review's id with `r-1` after it) reads the notes of its first review.
    if review.endswith(plan_inventory.SECOND_REVIEW_SUFFIX):
        review = review[: -len(plan_inventory.SECOND_REVIEW_SUFFIX)]
    chain = next((c for c in plan.get("chains", []) if c.get("review") == review), None)
    if chain is None:
        raise NotesError(f"the window 3 plan carries no chain for {review}")
    try:
        listed = json.loads((run / "plan" / "spec-sections.json").read_text(encoding="utf-8"))
        sections = {row["csi"]: row for row in listed.get("sections", []) if isinstance(row, dict)}
    except (OSError, ValueError, KeyError):
        listed, sections = {}, {}
    settled, skipped = plan_inventory.settled_units(run / pass_summary.LEDGER_NAME, 3)

    not_read: list[str] = []
    not_known: list[str] = []
    current: list[dict] = []
    reads: dict[str, int] = {}
    # A line of the body, or a section line to print once its items are numbered: (part, span,
    # puts, rows).
    body: list = []
    codes: list[str] = []
    # Every section the package lists, a part's or not: its `manualSections` off the package list
    # the plan was made from, then each section of this package's not read lines.
    listed_codes: list[str] = []
    try:
        packages = json.loads((run / "plan" / "packages.json").read_text(encoding="utf-8"))
        rows = packages.get("packages", []) if isinstance(packages, dict) else packages
        package = next((row for row in rows if isinstance(row, dict) and row.get("id") == chain.get("packageId")), None)
        listed_codes += manual_parts.section_codes(package) if package else []
    except (OSError, ValueError, AttributeError, TypeError, manual_parts.SectionError):
        pass
    # The read plan's own list of what no unit reads, this package's lines; a skipped part's pages
    # are named off the ledger below.
    try:
        plan_text = (run / "read-plan.md").read_text(encoding="utf-8")
    except OSError:
        plan_text = ""
    listing = plan_text.split("## Manual sections not read", 1)[-1].split("\n## ", 1)[0] if plan_text else ""
    for line in listing.splitlines():
        found = NOT_READ_LINE_RE.match(line.strip())
        own = found and re.fullmatch(re.escape(review) + r"(?:c-[1-9][0-9]*|s-1)?", found.group(4))
        if own and found.group(1) not in listed_codes:
            listed_codes.append(found.group(1))
        if own and found.group(5) != plan_inventory.NOT_READ_SKIPPED:
            pages = f" pages {found.group(2)} to {found.group(3)}" if found.group(2) else ""
            not_read.append(f"not read: {found.group(1)}{pages}, {found.group(5)}")
    standard = None
    for unit in chain["units"]:
        if unit["kind"] == plan_inventory.STANDARD_LINES_KIND:
            standard = unit["id"]
            continue
        spans = unit.get("sections", [])
        codes += [span["code"] for span in spans if span["code"] not in codes]
        planned = [manual_parts.span_text(span) for span in spans]
        state, found = unit_state(run, unit["id"], "manual", settled, skipped, planned)
        if state in ("not read", "skipped", "not held"):
            why = {
                "skipped": "its manual part was read twice and not confirmed",
                "not held": "its manual part's report does not hold its pages to the plan",
            }.get(state, "its manual part has no verified read")
            not_read += [f"not read: {_pages(span)}, {why}" for span in spans]
            body.append(f"part {unit['id']}: not read")
            continue
        if state == "not known":
            not_known += [f"not known: {_pages(span)}, {NOT_KNOWN}" for span in spans]
            body.append(f"part {unit['id']}: {NOT_KNOWN}")
            continue
        # A planned span the verified report did not read, as the part's definition has it leave a
        # section whose manual changed, left the package or was removed, is not read, with the
        # reason the part named for it.
        # A span matches with or without its `(section ...)` ending, as the report check reads it.
        read = {unit_report.span_key(text) for text in unit_report._report_items(found.get("spans read", []))}
        unread = [span for span, text in zip(spans, planned) if unit_report.span_key(text) not in read]
        not_read += [f"not read: {_pages(span)}, {_unread_reason(found, span['code'])}" for span in unread]
        body.append(f"part {unit['id']}: ok" + (", and it read none of the pages named not read above" if unread else ""))
        # Each section line as the report check reads it: a line wrapped before one of its fields is
        # joined to the line before it, so its `left:` and `silence:` items reach the package review,
        # each by its number on the saved list.
        latest = unit_report.unit_history(run / pass_summary.LEDGER_NAME, "3", unit["id"])["latest"]
        reads[unit["id"]] = latest[0]
        current += part_items(unit["id"], latest[0], found)
        for line in unit_report._section_lines(found):
            fields = unit_report._SECTION_LINE_RE.match(line)
            if fields is None:
                body.append(f"  section line: {line}")
                continue
            rows = len(unit_report._distinct(unit_report._SUBJECT_RE, [fields.group(3)]))
            body.append((unit["id"], fields.group(1).strip(), fields.group(2).strip(), rows))
        for label in PART_ITEMS:
            for entry in unit_report._report_items(found.get(label, [])):
                body.append(f"  {label}: {entry}")
    body = [_section_line(code, sections.get(code)) for code in dict.fromkeys([*listed_codes, *codes])] + body
    if standard is not None:
        state, found = unit_state(run, standard, "standard", settled, skipped)
        if state == "ok":
            entries = unit_report._report_items(found.get("standard lines", []))
            body.append(f"standard lines: written by {standard}" + ("" if entries else ", none printed"))
            body += [f"  {entry}" for entry in entries]
        elif state == "skipped":
            body.append("standard lines: not written, the standard lines unit was read twice and not confirmed")
        elif state == "not known":
            body.append(f"standard lines: {NOT_KNOWN}")
        else:
            body.append("standard lines: not known, the standard lines unit has no verified read")
    path = items_path(run, review)
    numbered, changed = merge_items(path, current, reads)

    def section_line(entry) -> str:
        if isinstance(entry, str):
            return entry
        unit, span, puts, rows = entry
        mine = {item["number"] for item in numbered if not item["gone"] and item["part"] == unit
                and _span_id(item["span"]) == _span_id(span)}
        return (f"  section line {span} | puts: {puts} | rows: {rows} | "
                + (f"items {unit_report.ranges_text(mine)}" if mine else "items none"))

    head = [f"sections on the project: {len(listed.get('sections', [])) if isinstance(listed, dict) else 0}"]
    head += not_read or ["not read: none"]
    head += not_known or ["not known: none"]
    head.append(items_line(numbered, path))
    head += changed
    return head + [section_line(entry) for entry in body], numbered


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print a package's manual as its manual parts read it.")
    parser.add_argument("--run", required=True, type=Path)
    parser.add_argument("--review", required=True)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--items", help="the items to print off the saved list: `2-3`, or `4,7`")
    args = parser.parse_args(argv)
    if args.items is not None:
        # The saved list alone: no report is read, and nothing is merged or saved.
        saved = load_items(items_path(args.run, args.review))
        if saved is None:
            print(f"manual_notes: no saved list of items at {items_path(args.run, args.review).as_posix()}; run the "
                  f"index first, without --items", file=sys.stderr)
            return 1
        return _print_items(args, saved[1])
    try:
        lines, _numbered = _read(args.run, args.review)
    except (NotesError, plan_inventory.PlanError, unit_report.ReportError, OSError) as e:
        print(f"manual_notes: {e}", file=sys.stderr)
        return 1
    size = 0
    start = max(1, args.start)
    for number in range(start, len(lines) + 1):
        line = lines[number - 1]
        if size + len(line) + 1 > CAP and number > start:
            print(
                f"cut at line {number} of {len(lines)}; the rest: sh '{(Path(__file__).resolve().parent / 'run.sh').as_posix()}' manual_notes.py "
                f"--run '{args.run}' --review {args.review} --start {number}"
            )
            return 0
        print(line)
        size += len(line) + 1
    return 0


def _print_items(args, numbered: list[dict]) -> int:
    """
    `--items`, off the saved list alone: each item named, whole, until the next would pass CAP; then
    the command for the rest. CAP is held to the items printed before the continuation line, which
    is not counted, and the first item is printed whole however long it is, so one item longer
    than CAP prints whole.
    """
    chosen = unit_report.parse_ranges(args.items)
    if not chosen:
        print(f"manual_notes: --items {args.items!r} names no item numbers, as `2-3` or `4,7`", file=sys.stderr)
        return 1
    by_number = {item["number"]: item for item in numbered}
    missing = sorted(n for n in chosen if n not in by_number)
    if missing:
        print(f"manual_notes: item {missing[0]} is not on the list of {len(by_number)} items at "
              f"{items_path(args.run, args.review).as_posix()}", file=sys.stderr)
        return 1
    wanted = sorted(chosen)
    size = 0
    for at, number in enumerate(wanted):
        line = item_said(by_number[number])
        if at and size + len(line) + 1 > CAP:
            rest = unit_report.ranges_text(set(wanted[at:])).replace(" ", "")
            print(f"cut at item {number}; the rest: sh '{(Path(__file__).resolve().parent / 'run.sh').as_posix()}' "
                  f"manual_notes.py --run '{args.run}' --review {args.review} --items {rest}")
            return 0
        print(line)
        size += len(line) + 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
