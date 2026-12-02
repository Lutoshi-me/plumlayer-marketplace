"""
general_notes.py: print the general notes that state only a standard, as the window 1 and 2
readers named them, for one package's standard lines unit or one manual part in window 3 of a
scope run; and gather, once for the whole run, the notes whose standards reached no row, for the
closing report.

    sh run.sh general_notes.py --run '<run folder>' --unit <standard lines unit id or manual part id> [--start <n>]

A general note that states only the standards a trade's work meets (a design code, a referenced
standard, a tolerance) and names no piece of work makes no row. Each window 1 and window 2 reader
names every such note on its report's `standards:` line, one entry per note, in the shape
`unit_report.STANDARDS_ENTRY_RE` holds:

    <sheet> p<page> of <fileId> | box <x0> <y0> <x1> <y1> | trades <catalog code>[, <catalog code>] | standard: <as the note names it> | governs: <the kind of work> | cited on: <subjects, or none>

and, on a file's repeated lines, a note that prints only on pages with no sheet number as
`no sheet number p<page> of <fileId> | standard: ... | governs: ...`, which is counted and printed
to no unit. The sheet runs up to ` p<page> of `, so a sheet number holding a space is read whole;
an entry the reader wrapped over two or three lines is read as one where the joined lines take a
shape (`entries_of`); and an entry in no shape fails no read: it is named not read, and the
reader's other entries are kept. A package's standard lines unit cites each note on the package's rows whose work it
governs, and each manual part compares a note with the section for the same work. This script
reads the run folder alone, no record:

  ledger.md            every window 1 and window 2 unit, by its `dispatch` lines, with its latest
                       `verified` line and its skipped note, through `unit_report.unit_history`
                       and `plan_inventory.settled_units`;
  reports/             each unit's report of the read its latest `verified` line checked, chosen as
                       the pass summary chooses it (`pass_summary.report_of_read`), used where the
                       report check holds it whole. A report whole in every way but its missing
                       `standards:` line was written by a version before the line, and reads as
                       naming none;
  confirmed/           where that report is not whole, the runner's record of the read it verified
                       off the reader's returned message; one with no `standards:` line was written
                       by a runner before the line, and reads as naming none;
  plan/window-3.json   the unit's chain: a standard lines unit's package, a manual part's spans;
                       and every standard lines unit, for the notes printed to none of them;
  plan/packages.json   each package's `tradeCode` and `codes`;
  inventory.json       each sheet's discipline.

Which notes print. Every note is numbered once over the whole run, in the order the units were
first dispatched and the entries stand on each line, so a note keeps its number in every call. A
note with the same standard, governed work, trades, file and box as an earlier one is the earlier
one, printed once with `also on <sheet> p<page>` for each other page that carries it at that box.
For a standard lines unit, a note prints where one of its trades is a code of the package's
`tradeCode` and `codes`, or covered by one, or covers one, as `plan_inventory._code_covers` reads a
code's breadth. For a manual part, a note prints where one of its trades is in a division of a
section the part reads, Division 01 left out, so a welding note filed under one trade meets a
metals section on another package.

What it prints for a unit, in this order:

  notes for: <the unit and what chose its notes>
  note <n>: <sheet> p<page> of <fileId> | box <x0> <y0> <x1> <y1> | discipline <d> | trades <ids> | standard: <...> | governs: <...>[ | also on <sheet> p<page>, ...]
  notes: none                                                 where no note prints
  sheets of <discipline>: <every sheet number of that discipline, comma separated>
                                                              for a standard lines unit with notes,
                                                              one line per discipline in the set

What the run's notes could not reach is no unit's to report: `findings(run)` gathers it once, and
the closing report says it in the estimator's words: the units whose notes are not known, the
entries in no shape, the units read by a version before the line, the notes on pages with no
sheet number, and the notes no standard lines unit was printed.

The output stops before it passes CAP characters. Its last line then reads `cut at line <n> of
<m>; the rest: <the command with --start <n>>`, so the reader runs every continuation.

Exit codes: 0 printed; 1 a named failure, one line on stderr (no window 3 plan file, a unit the
plan does not carry); 2 argparse rejected the invocation.

Grounding role: reads files and copies lines. It reads no record, and no line it prints says a
page was read that no verified report says was read.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pass_summary  # noqa: E402
import plan_inventory  # noqa: E402
import unit_report  # noqa: E402

CAP = 24_000
ENTRY_RE = unit_report.STANDARDS_ENTRY_RE
NO_SHEET_RE = unit_report.NO_SHEET_ENTRY_RE
# The windows whose readers name notes, and the kind of report each writes.
WINDOWS = (("1", "vocabulary"), ("2", "sheet"))
STANDARDS = "standards"
DIVISION_01 = "01"
NOT_WHOLE_ONLY_STANDARDS = "not whole: no standards"


class NotesError(Exception):
    pass


def _fold(text: str) -> str:
    return " ".join(text.split()).lower()


def _digits(code: str) -> str:
    return re.sub(r"\D", "", code)


def _units(ledger: Path) -> list[tuple[str, str, str]]:
    """Every window 1 and window 2 unit, as (window, kind, unit id), in order of first dispatch."""
    try:
        data = ledger.read_bytes()
    except OSError as e:
        raise NotesError(f"cannot read the run ledger at {ledger}: {e}") from e
    text = data[: data.rfind(b"\n") + 1].decode("utf-8", "replace")
    kinds = dict(WINDOWS)
    seen: list[tuple[str, str, str]] = []
    for raw in text.splitlines():
        parts = raw.strip().split()
        if len(parts) >= 4 and parts[0] == "dispatch" and parts[1] in kinds:
            key = (parts[1], kinds[parts[1]], parts[3])
            if key not in seen:
                seen.append(key)
    return seen


def _earlier(text: str, kind: str) -> bool:
    """Whether a report is whole in every way but the `standards:` line a version before it lacked."""
    broken, _mismatches = unit_report.problems(text, kind)
    if broken != [NOT_WHOLE_ONLY_STANDARDS]:
        return False
    broken, mismatches = unit_report.problems(text.rstrip("\n") + "\nstandards: none\n", kind)
    return not broken and not mismatches


def _standards_of(run: Path, window: str, kind: str, unit: str, skipped: dict[str, str]) -> tuple[str, list[str]]:
    """
    `skipped`, `earlier` (read before the line, naming none), `ok` with the unit's `standards:`
    lines, or `not known` with why, off the report of the read its latest `verified` line checked,
    or the runner's confirmed file of that read.
    """
    if unit in skipped:
        return "skipped", []
    ledger = run / pass_summary.LEDGER_NAME
    history = unit_report.unit_history(ledger, window, unit)
    if history["latest"] is None:
        return "not known", ["it has no verified read"]
    read, verified = history["latest"]
    if verified["result"] != "ok":
        return "not known", [f"its read {read} did not pass its check"]
    path, _restored, problems = pass_summary.report_of_read(
        run / pass_summary.REPORTS_FOLDER, unit, read, history["dispatches"], kind,
    )
    if not problems:
        text = unit_report.report_text(path.read_bytes()) or ""
        return "ok", unit_report.sections(text, unit_report.LABELS[kind]).get(STANDARDS, [])
    if path.is_file():
        text = unit_report.report_text(path.read_bytes())
        if text is not None and _earlier(text, kind):
            return "earlier", []
    kept = run / unit_report.CONFIRMED_FOLDER / unit_report.confirmed_name(unit, read)
    if kept.is_file():
        try:
            found = unit_report.sections(kept.read_bytes().decode("utf-8"), unit_report.CONFIRMED_LABELS)
        except (OSError, UnicodeDecodeError):
            found = None
        if found is not None:
            return ("ok", found[STANDARDS]) if STANDARDS in found else ("earlier", [])
    return "not known", [
        f"its report of read {read} is not whole, and the runner kept no standards line off its returned message"
    ]


def _shaped(entry: str) -> bool:
    return bool(ENTRY_RE.match(entry) or NO_SHEET_RE.match(entry))


# The rest of a long `cited on:` list: row subjects, comma-separated, each with no space in it.
_CITED_REST_RE = re.compile(r"^\s*[^\s,|]+(\s*,\s*[^\s,|]+)*\s*,?\s*$")


def entries_of(lines: list[str]) -> list[str]:
    """
    A `standards:` line's entries, one per line. An entry the reader wrapped is read as one where
    it can be: a line in no shape that opens an entry is joined with the one or two lines after it
    where the joined line takes a shape, and a line of row subjects alone after a whole entry, as
    the rest of a long `cited on:` list, is joined onto that entry. Any other line in no shape stays as it
    is, and is named not read.
    """
    items = unit_report._report_items(lines)
    out: list[str] = []
    at = 0
    while at < len(items):
        entry, taken = items[at], 1
        if not _shaped(entry):
            if _CITED_REST_RE.match(entry) and out and _shaped(out[-1]):
                out[-1] = f"{out[-1]} {entry}" if out[-1].rstrip().endswith(",") else f"{out[-1]}, {entry.strip()}"
                at += 1
                continue
            for more in (2, 3):
                joined = " ".join(items[at:at + more])
                if at + more > len(items) or _shaped(items[at + more - 1]):
                    break
                if _shaped(joined):
                    entry, taken = joined, more
                    break
        out.append(entry)
        at += taken
    return out


def gather(run: Path) -> dict:
    """
    Every note of the run, numbered once, and what kept a unit's notes from the run: `notes`;
    `skipped`, `not_known` (with why), `earlier` and `not_read` (with the entry), each as (window,
    unit id[, ...]); and `no_sheet`, the entries for pages with no sheet number.
    """
    ledger = run / pass_summary.LEDGER_NAME
    out: dict = {"notes": [], "skipped": [], "not_known": [], "earlier": [], "not_read": [], "no_sheet": []}
    by_key: dict[tuple, dict] = {}
    settled = {window: plan_inventory.settled_units(ledger, int(window))[1] for window, _ in WINDOWS}
    for window, kind, unit in _units(ledger):
        state, lines = _standards_of(run, window, kind, unit, settled[window])
        if state in ("skipped", "earlier"):
            out[state].append((window, unit))
            continue
        if state == "not known":
            out["not_known"].append((window, unit, lines[0]))
            continue
        for entry in entries_of(lines):
            if NO_SHEET_RE.match(entry):
                out["no_sheet"].append((window, unit, entry))
                continue
            found = ENTRY_RE.match(entry)
            if found is None:
                out["not_read"].append((window, unit, entry))
                continue
            sheet, page, file_id, x0, y0, x1, y1, trades, standard, governs, _cited = found.groups()
            codes = [" ".join(code.split()) for code in trades.split(",") if code.strip()]
            box = f"{x0} {y0} {x1} {y1}"
            key = (_fold(standard), _fold(governs), tuple(sorted(plan_inventory._fold(code) for code in codes)), file_id, box)
            place = f"{sheet} p{page}"
            if key in by_key:
                note = by_key[key]
                if place != note["place"] and place not in note["also"]:
                    note["also"].append(place)
                continue
            note = {
                "number": len(out["notes"]) + 1, "sheet": sheet, "page": page, "fileId": file_id,
                "box": box, "trades": codes, "standard": standard.strip(),
                "governs": governs.strip(), "place": place, "also": [],
            }
            by_key[key] = note
            out["notes"].append(note)
    return out


def _json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise NotesError(f"no file to read at {path}: {e}") from e


def _chains(run: Path) -> list[dict]:
    plan = _json(run / "plan" / "window-3.json")
    return [chain for chain in (plan.get("chains", []) if isinstance(plan, dict) else []) if isinstance(chain, dict)]


def _package_codes(run: Path, package_id) -> tuple[str, list[str]] | None:
    packages = _json(run / "plan" / "packages.json")
    rows = packages.get("packages", []) if isinstance(packages, dict) else packages
    package = next((row for row in rows or [] if isinstance(row, dict) and row.get("id") == package_id), None)
    if package is None:
        return None
    codes = [str(package.get("tradeCode") or "").strip(), *(str(c).strip() for c in package.get("codes") or [])]
    codes = [code for code in codes if code]
    return str(package.get("name") or (codes[0] if codes else package_id)), codes


def chosen(run: Path, unit: str) -> tuple[str, str, object]:
    """
    What chooses the unit's notes: (`standard`, the said line, the package's codes) or (`manual`,
    the said line, the divisions of its sections, Division 01 left out).
    """
    for chain in _chains(run):
        for item in chain.get("units", []):
            if item.get("id") != unit:
                continue
            if item.get("kind") == plan_inventory.STANDARD_LINES_KIND:
                found = _package_codes(run, chain.get("packageId"))
                if found is None:
                    raise NotesError(f"the package of {unit} is not on plan/packages.json")
                name, codes = found
                return "standard", f"notes for: {name}, standard lines unit {unit}, trades {', '.join(codes)}", codes
            divisions: list[str] = []
            for span in item.get("sections", []):
                division = _digits(str(span.get("code", "")))[:2]
                if len(division) == 2 and division != DIVISION_01 and division not in divisions:
                    divisions.append(division)
            said = ", ".join(divisions) if divisions else "none"
            return "manual", f"notes for: manual part {unit}, divisions {said}, Division 01 left out", divisions
    raise NotesError(f"the window 3 plan carries no unit {unit}")


def _prints(how: str, chooser, note: dict) -> bool:
    if how == "standard":
        return any(
            plan_inventory._code_covers(code, trade) or plan_inventory._code_covers(trade, code)
            for code in chooser for trade in note["trades"]
        )
    return any(_digits(trade)[:2] in chooser for trade in note["trades"])


def findings(run: Path) -> dict:
    """
    What kept the run's notes from reaching a row, gathered once for the closing report: the
    units whose notes are not known, the entries in no shape, the units read before the line, the
    notes on pages with no sheet number, and the notes printed to no standard lines unit (None
    where the run folder has no window 3 plan to tell by).
    """
    gathered = gather(run)
    unplaced = None
    try:
        standards = []
        for chain in _chains(run):
            for item in chain.get("units", []):
                if item.get("kind") == plan_inventory.STANDARD_LINES_KIND:
                    found = _package_codes(run, chain.get("packageId"))
                    if found is not None:
                        standards.append(found[1])
        unplaced = [note for note in gathered["notes"]
                    if not any(_prints("standard", codes, note) for codes in standards)]
    except NotesError:
        unplaced = None
    return {**gathered, "unplaced": unplaced}


def _disciplines(run: Path) -> dict[str, list[str]]:
    """Each discipline's sheet numbers off `inventory.json`, in its order."""
    try:
        inventory = json.loads((run / "inventory.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    out: dict[str, list[str]] = {}
    for row in inventory.get("sheets") or [] if isinstance(inventory, dict) else []:
        if not isinstance(row, dict):
            continue
        discipline = str(row.get("discipline") or "").strip()
        number = str(row.get("sheetNumber") or "").strip()
        if discipline and number and number not in out.setdefault(discipline, []):
            out[discipline].append(number)
    return out


def printed(run: Path, unit: str) -> list[int]:
    """The numbers of the notes this unit's call prints, which its report names each once."""
    how, _said, chooser = chosen(run, unit)
    return [note["number"] for note in gather(run)["notes"] if _prints(how, chooser, note)]


def printed_said(run: Path, unit: str) -> dict[int, dict]:
    """Each note this unit's call prints, by its number: its `sheet`, `page` and `standard`."""
    how, _said, chooser = chosen(run, unit)
    return {note["number"]: {"sheet": note["sheet"], "page": note["page"], "standard": note["standard"]}
            for note in gather(run)["notes"] if _prints(how, chooser, note)}


def lines_for(run: Path, unit: str) -> list[str]:
    how, said, chooser = chosen(run, unit)
    notes = gather(run)["notes"]
    disciplines = _disciplines(run)
    discipline_of = {number: d for d, numbers in disciplines.items() for number in numbers}
    body: list[str] = []
    for note in notes:
        if not _prints(how, chooser, note):
            continue
        line = (
            f"note {note['number']}: {note['sheet']} p{note['page']} of {note['fileId']} | box {note['box']} | "
            f"discipline {discipline_of.get(note['sheet'], 'not known')} | trades {', '.join(note['trades'])} | "
            f"standard: {note['standard']} | governs: {note['governs']}"
        )
        if note["also"]:
            line += f" | also on {', '.join(note['also'])}"
        body.append(line)
    out = [said, *(body or ["notes: none"])]
    if body and how == "standard":
        out += [f"sheets of {d}: {', '.join(numbers)}" for d, numbers in disciplines.items()]
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print the general notes that state only a standard, for one window 3 unit.")
    parser.add_argument("--run", required=True, type=Path)
    parser.add_argument("--unit", required=True)
    parser.add_argument("--start", type=int, default=1)
    args = parser.parse_args(argv)
    try:
        lines = lines_for(args.run, args.unit)
    except (NotesError, plan_inventory.PlanError, unit_report.ReportError) as e:
        print(f"general_notes: {e}", file=sys.stderr)
        return 1
    size = 0
    start = max(1, args.start)
    for number in range(start, len(lines) + 1):
        line = lines[number - 1]
        if size + len(line) + 1 > CAP and number > start:
            print(
                f"cut at line {number} of {len(lines)}; the rest: sh '{(Path(__file__).resolve().parent / 'run.sh').as_posix()}' general_notes.py "
                f"--run '{args.run}' --unit {args.unit} --start {number}"
            )
            return 0
        print(line)
        size += len(line) + 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
