"""
pass_summary.py: sum one pass of a scope run off the run ledger, into the pass summary shape.

A pass runner verifies each unit against the record and appends that unit's `verified` line to the
ledger as it goes. Everything the pass summary says about counts is already on those lines, so the
runner does not add them up a second time: it runs this script, which writes the summary to its
file, returns what the script prints, and stops. A number worked out beside the ledger is a second
answer to a settled question, and on a real run the two answers differed.

The script copies fields and adds them. It reads no record, opens no page, and judges nothing. The
three runner line shapes are the whole grammar it knows:

    dispatch <window> <pass> <unit> sheets <sheet numbers, comma separated> purpose <words>
    verified <window> <pass> <unit> created <n> items <n> updated <n> questions <n> replied <n> sent <n> landed <n> conflicts <n> result <ok|mismatch>
    note <window> <pass> <unit-or-dash> <kind> <one clause>

The lead's own lines (`pass:`, `phase:`, and the `dispatch:` lines an earlier lead wrote) carry a
colon after the keyword and are skipped by it, so a lead figure can never reach these totals.

Which lines are the pass's own comes off the read plan, not off the pass field. A replan can fold a
discipline's part into another pass, and a unit the runner already verified under the part's own
pass id keeps its unit id and its `verified` line, and is skipped rather than read again. So the
script reads the pass's block in the read plan, and counts every line of this window whose unit
the block carries, whatever pass the line names, each unit counted once. A note on no unit (`-`)
counts when it names this pass or a part the block's `folded in:` line names. A line naming this
pass for a unit the block no longer carries reaches no total and is named on the bounds line.

A unit is verified once for each read. A runner whose check of a unit reads mismatch reads the
unit again and checks it again, and a lead may send a passed unit to be read again, so the unit
then carries a second `verified` line, with a `dispatch` line for it between the two. The summary
takes another `verified` line for a unit only where a `dispatch` line for that unit sits between
it and the unit's line before, whatever that line reads, counts the latest line alone, and says
`read twice` on the unit's `per unit:` line. Another `verified` line with no `dispatch` line
between is refused. A unit whose latest `dispatch` line has no `verified` line after it is not
verified, whatever an earlier line reads: its counts are not added, and the hand-back names it
`<unit id> read <k> no verified line`, `<k>` its `dispatch` lines.

The summary is summed off the run folder's own ledger and nothing else: the ledger has to be named
`ledger.md` and sit in the folder the read plan sits in, and the `--out` file has to sit in its
`reports` folder. It reads the ledger's whole lines alone, each ending in a newline, so a line
another runner is still appending is neither read nor hashed. The summary's `ledger lines:` line
names how many whole lines of the ledger it read and the sha256 of those lines' bytes, so the
lead's record script can show the summary was summed off this ledger and not off a copy of it.

Usage:

    sh run.sh pass_summary.py <run folder>/ledger.md <window> <pass id> --plan <run folder>/<plan file>
        --out <run folder>/reports/<pass id>.md [--trades <path>] [--stamp <stamp>]

The full summary goes to the `--out` file, where the lead's record script and the plan script read
it. Stdout carries the hand-back and nothing else, the few lines the runner returns to the lead
whole, so a pass's report costs the lead's context a fixed handful of lines however many units and
notes the pass carries. The bounds line saying what was read goes to stderr beside it.

The hand-back, in this order:

    window: <n>   pass: <pass id>   stamp: <the --stamp given>        (the stamp only with --stamp)
    units: <units the plan block carries>, verified <those whose latest verified line reads result ok>
    unverified: <unit id> mismatch | <unit id> read <k> no verified line, one line each, or "none"
    skipped: <unit id> <sheet> read <k> times, not read again, one line each, or "none"
    stopped: <unit id> <the note that stopped it>, one line each, or "none"
    unread: <unit id> <clause>, one line per `unread` note a skipped unit does not carry, or "none"
    notes: anomalies <n>, overlaps <n>, deviations <n>, kinds <n>
    review: pages opened <n>, searches <n>, reports restored <n>        (window 3 only)
    report: <the --out path>

The `notes:` figures count the pass's notes of each kind, and the summary file carries every one.

A unit is skipped, in every window, the recheck's `r` among them, where
`plan_inventory.settled_units` reads it so: an `unread` note ending `read <k> times, not read again`
after its latest `dispatch` line, and no `result ok` after that dispatch. Its `per unit:` line ends
`verified skipped`, it is named on `skipped:` and not on `unverified:`, and its pass is finished
without it. `unverified:` names only a unit that is neither verified ok nor skipped, whose pass is
dispatched again; a unit the estimator asked to read again, its grant note after its skip note and
no `dispatch` line since, is one of those until its new read settles it. In window `r` a skipped
unit's report is not read, so it adds nothing to the `recheck:` line.

A read ends one of three ways when no check confirms it. It failed its check: a `verified` line
reading mismatch, or a deviation note ending `, read <k>` of any other shape. It was interrupted:
the runner stopped and no usable report was on file, noted
`deviation <sheet> interrupted: no report on file, read <k>`. It was blocked: a tool call was
refused, the sign-in failed or the server did not answer, noted
`deviation <sheet> blocked: <tool> <sign-in, refused by the client or server>, read <k>`. A unit
not settled whose latest read was blocked, or whose last three reads were each interrupted or
blocked, is named on `stopped:`, its note copied, and the lead stops the run there. The count is
read first: where the last three reads each spent nothing, the line adds that it is the third read
in a row, whatever ended the last, so the lead stops for the estimator and never tries it again.

  --out     the summary file, `<run folder>/reports/<pass id>.md` in every window. Written whole
            on every run, so a summary run again replaces the one before it.

  --plan    the read plan the pass runs off, `<run folder>/read-plan.md`, or `reread-plan.md` beside
            it where a closed window's plan was made again to read a unit the estimator asked
            for, as the runner's dispatch names it on its `Plan:` line. The pass's block there
            lists the units it carries, under a heading `### <pass id>. <name>`, one unit line each:
            `<unit id>. <sheet number>, ...` in windows 1 and 2, and in window 3 one line per
            manual part, `<n>. <unit id>: <name>, trade <trade>, package <package id>, manual part
            after <unit id or none>, reads <spans>`, one per standard lines unit, `<n>. <unit id>:
            <name>, trade <trade>, package <package id>, standard lines after <unit id or none>`,
            and one per review, `<n>. <unit id>: <name>, trade <trade>, package <package id>`.

  --trades  the pass's own trades file, `<run folder>/trades/<pass id>.txt`, which the runner
            writes a unit at a time off its `verify_unit` results, through `unit_report.py
            trades`, each unit's latest set alone:

                <unit id> trade <catalog id> <count>
                <unit id> touched <catalog id>

            A catalog id carries spaces, so the count is read off the end of the line. Without this
            argument the `trades:` line says there is no trades file, which is a plain statement
            rather than a guess. A `touched` line is the plan's, for an addendum's reviews, and the
            summary counts no item off it.
            A unit's trades are read off the file of the pass its `verified` line names: this file
            for a unit verified under this pass, and `<pass id>.txt` beside it for a unit verified
            under another. The report script replaces a unit's earlier lines with its latest set,
            so every line a unit has in that file is added. A line here for a unit the summary
            does not count is named on the bounds line.

Window 3:

  The `pass:` line the lead writes for a window 3 pass carries the pages its reviews opened and the
  searches they ran, so the summary reads them off each review's own report,
  `<run folder>/reports/<unit id>.md` beside the ledger, for every unit whose latest `verified`
  line reads `result ok`, and adds them up: the first whole number on its `searches:` line, and
  one page for each line under its `pages opened:` label up to the next label of the reviewer's
  report shape (the label's own line counts where it names a page, and a line reading `none`
  counts nothing). A report counts only where `unit_report.py check` holds it whole for its kind,
  a review, a manual part or a standard lines unit; where it does not, the restored report of that read,
  `<unit id>.read-<k>.restored.md`, stands in for it, adds nothing to either figure, and is
  counted on the line's `reports restored`. A unit whose latest `verified` line reads mismatch adds
  nothing and needs no report. A review with no `verified` line has no report to read and adds
  nothing; the hand-back names it on `unverified:`, and where no review of the pass reads ok the
  `review:` line says so. A runner
  renames a report to `<unit id>.read-<k>.md` before read k + 1, k the unit's `dispatch` lines so
  far, so the report read is the one of the read the unit's latest `verified` line checked, that
  line's read being the unit's `dispatch` lines above it: `<unit id>.read-<k>.md` where a later
  `dispatch` line follows it, and `<unit id>.md` where none does, or `<unit id>.read-<k>.md` where
  the runner renamed it and stopped before the next `dispatch` line. A newer report no check read,
  and the report of any other read, are never read, in this window and in window r.

  A manual part, a unit that reads pages of a package's manual sections before its review, and a
  standard lines unit, the unit that writes a package's standard lines after its manual parts, are
  units of the pass their block sits in like any review: each is counted in `units:`, its
  `verified` line is summed, and its pages opened and searches are read off its own report.

The recheck, window r:

  The recheck of a new delivery reads, one unit per sheet, the scope items' references on the pages
  the delivery replaced that nothing cited again on the new page, and in its retire passes one unit
  per batch of up to 25 items. Its window is `r` on every line, its unit lines are a sheet unit's
  shape, and its `pass:` line carries what the units found. So the summary reads each verified
  unit's own report, `<run folder>/reports/<unit id>.md`, and counts its outcome lines:

      row: <row key> | <recited, updated, removed or not found> | <page> | <item name as a JSON string> | <what>
      item: <subject> | <retired, kept or refused> | <what>

  one per row of a sheet unit and one per item of a retire unit, and writes them on one line, in
  the summary and in the hand-back:

      recheck: rows recited <n>, updated <n>, removed <n>, not found <n>; items retired <n>, kept <n>, refused <n>

  A verified unit whose report is not there, or that carries an outcome line in neither shape or
  with an outcome outside these, is refused. Every count is a count of lines; nothing is added
  beside them.

Exit codes:
  0  the summary written to the --out file, the hand-back on stdout, one bounds line on stderr.
  1  a named failure, one line on stderr: a ledger not named `ledger.md`, one in another folder
     than the read plan, or an `--out` file outside the ledger's `reports` folder, a read plan or
     ledger file that is not there, a read plan
     of another window, one with no block for the pass, or a block whose unit lines are not its
     `units:` count, a line whose first word is none of the three shapes, a `verified` line missing
     a field the shape names or carrying a count that is not a whole number, a `verified` line for
     a unit, under any pass, after another with no `dispatch` line for the unit between them, a
     `dispatch` line with no `sheets` field, a `note` line whose
     kind is outside the closed set, a pass with no lines at all, a trades file that is not there,
     a trades file line in neither of its two shapes, a summary file that cannot be written, and
     in window 3 any unit whose latest verified line reads ok with neither a whole report of that
     read nor a restored one, and in window r any verified unit whose
     report is not there or carries an outcome line this summary cannot read.
  2  argparse rejected the invocation, a summary with no read plan among them.

Grounding role: reads a file and copies byte values. Nothing here fills a gap. A unit dispatched
with no `verified` line prints its counts as a dash and is named on the bounds line; a note kind
the summary shape has no line for is counted on the bounds line rather than dropped in silence.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

# The report check is the report script's own, so the summary and the runner hold a report whole
# by one rule.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan_inventory  # noqa: E402
import unit_report as unit_report_script  # noqa: E402

# The recheck's window, which the ledger writes as `r` beside the three numbered ones.
RECHECK_WINDOW = "r"

# The two shapes of a read that spent nothing, as the runner writes them on a `deviation` note.
# `ledger.py` holds a note carrying `blocked:` or `interrupted:` to them.
BLOCK_CLASSES = ("sign-in", "refused by the client", "server")
BLOCKED_NOTE_RE = re.compile(
    r"(?:^| )blocked: (\S+) (sign-in|refused by the client|server), read ([1-9][0-9]*)$"
)
INTERRUPTED_NOTE_RE = re.compile(r"(?:^| )interrupted: no report on file, read ([1-9][0-9]*)$")
# How many interrupted or blocked reads in a row on one unit stop the run, and the note the lead
# appends when the estimator says to go on after that stop.
ENDED_IN_A_ROW = 3
GO_ON_NOTE = "go on given after three reads that spent nothing"

# The outcomes a rechecker gives a row of a sheet unit and an item of a retire unit, in the order
# the summary's `recheck:` line counts them.
ROW_OUTCOMES = ("recited", "updated", "removed", "not found")
ITEM_OUTCOMES = ("retired", "kept", "refused")
_ROW_LINE_RE = re.compile(r"^row: (\S+) \| (recited|updated|removed|not found) \| (.+?) \| (.*)$")
_ITEM_LINE_RE = re.compile(r"^item: (scopeItem:\S+) \| (retired|kept|refused) \| (.+)$")


def parse_window(text: str):
    """A window as the ledger writes it: 1, 2 or 3 as a number, or `r` for the recheck."""
    if text == RECHECK_WINDOW:
        return RECHECK_WINDOW
    try:
        number = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a window: 1, 2, 3 or r") from None
    if number not in (1, 2, 3):
        raise argparse.ArgumentTypeError(f"{text!r} is not a window: 1, 2, 3 or r")
    return number


def _window_of(text: str):
    """The window a header names, as `parse_window` reads it."""
    return RECHECK_WINDOW if text == RECHECK_WINDOW else int(text)


def read_outcome_line(line: str, where: str) -> dict | None:
    """
    One outcome line of a rechecker's report, as a row's key, outcome, page, item name and what it
    found, or an item's subject, outcome and what it found. None for a line that opens with neither
    label; a refusal for one that opens with a label and is in neither shape.
    """
    if line.startswith("row: "):
        row = _ROW_LINE_RE.match(line)
        if row is None:
            raise SummaryError(
                f"{where}: `{line[:120]}` is no `row: <row key> | <outcome> | <page> | <item name> | "
                f"<what>` line with an outcome of {', '.join(ROW_OUTCOMES)}"
            )
        try:
            name, end = json.JSONDecoder().raw_decode(row.group(4))
        except json.JSONDecodeError:
            raise SummaryError(f"{where}: row {row.group(1)} carries no item name as a JSON string") from None
        rest = row.group(4)[end:]
        if not isinstance(name, str) or not rest.startswith(" | "):
            raise SummaryError(f"{where}: row {row.group(1)} carries no item name as a JSON string before ` | <what>`")
        return {
            "kind": "row", "key": row.group(1), "outcome": row.group(2), "page": row.group(3),
            "name": name, "what": rest[3:],
        }
    if line.startswith("item: "):
        item = _ITEM_LINE_RE.match(line)
        if item is None:
            raise SummaryError(
                f"{where}: `{line[:120]}` is no `item: <subject> | <outcome> | <what>` line with an "
                f"outcome of {', '.join(ITEM_OUTCOMES)}"
            )
        return {"kind": "item", "subject": item.group(1), "outcome": item.group(2), "what": item.group(3)}
    return None


def read_outcomes(path: Path) -> list[dict]:
    """Every outcome line of one rechecker's report, in its order."""
    if not path.is_file():
        raise SummaryError(f"no recheck report at {path}, so what its unit found cannot be counted")
    try:
        text = unit_report_script.report_text(path.read_bytes())
    except Exception as e:
        raise SummaryError(f"cannot read the recheck report at {path}: {e}") from e
    if text is None:
        raise SummaryError(f"the recheck report at {path} is not UTF-8 text")
    found: list[dict] = []
    for number, raw in enumerate(text.splitlines(), 1):
        outcome = read_outcome_line(raw.strip(), f"{path} line {number}")
        if outcome is not None:
            found.append(outcome)
    return found


def recheck_line(reports: list[list[dict]]) -> str:
    """The outcome lines of the pass's verified units, counted by outcome."""
    counts = {outcome: 0 for outcome in ROW_OUTCOMES + ITEM_OUTCOMES}
    for outcomes in reports:
        for outcome in outcomes:
            counts[outcome["outcome"]] += 1
    rows = ", ".join(f"{outcome} {counts[outcome]}" for outcome in ROW_OUTCOMES)
    items = ", ".join(f"{outcome} {counts[outcome]}" for outcome in ITEM_OUTCOMES)
    return f"recheck: rows {rows}; items {items}"


# The closed set the runner definition declares, copied here so a kind added in one place and not
# the other is a refusal rather than a note with nowhere to go.
NOTE_KINDS = ("anomaly", "unread", "kinds", "deviation", "overlap", "grain", "door", "packet", "set")

# Which summary line each note kind lands on, one line per note. The `kinds` notes land too, as
# the union on the definitions line, so they are counted as placed alongside these six.
NOTE_LINES = {
    "overlap": "overlap notes",
    "anomaly": "anomalies",
    "unread": "unread pages",
    "grain": "grain questions",
    "door": "door-owned suggestions",
    "deviation": "deviations and repairs",
}

KINDS_LINE = "definitions kinds added"

# The kind `packet` has no line in this shape, and `set` is the set version a repeated lines unit
# read, which the window 2 plan reads off the ledger. The bounds line counts them rather than
# letting a note land nowhere in silence.
PLACED_KINDS = set(NOTE_LINES) | {"kinds"}

# The `verified` line's count fields, in the order the shape names them.
VERIFIED_FIELDS = (
    "created", "items", "updated", "questions", "replied", "sent", "landed", "conflicts",
)

# The five that reach the summary. `sent`, `landed` and `conflicts` are read for the bounds line
# and for the conflicting rows line.
SUMMARY_FIELDS = ("created", "items", "updated", "questions", "replied")

MAX_NAMED = 5

# Where the summary and a review's own report sit, beside the ledger.
REPORTS_FOLDER = "reports"

# The one ledger a summary is summed off: the run folder's own.
LEDGER_NAME = "ledger.md"

# The labels of the reviewer's report shape, in its order, as the skill publishes it. The pages a
# review opened are the lines under `pages opened:` up to the next of these. The report script
# holds a report to the same list.
REVIEWER_LABELS = unit_report_script.REVIEW_LABELS
# Every label of the three window 3 report shapes, longest first, so the pages a report opened end
# at its next label whichever kind of unit wrote it.
WINDOW_3_LABELS = tuple(sorted(
    {label for kind in unit_report_script.WINDOW_3_KINDS for label in unit_report_script.LABELS[kind]},
    key=len, reverse=True,
))

# What a window 3 unit line carries where the unit is a manual part, not a review.
MANUAL_PART_MARK = ", manual part after "
# What a window 3 unit line carries where the unit is a package's standard lines unit.
STANDARD_LINES_MARK = ", standard lines after "


def kind_of_line(line: str) -> str:
    """The kind of report a window 3 unit line's unit writes, as `unit_report.py check` takes it."""
    if MANUAL_PART_MARK in line:
        return "manual"
    if STANDARD_LINES_MARK in line:
        return "standard"
    return "review"


class SummaryError(Exception):
    """A named failure with a one-line reason, reported on stderr and exiting 1."""


def _named(items: list[str]) -> str:
    """The first few offenders plus a count, so a refusal stays one line however many there are."""
    if len(items) <= MAX_NAMED:
        return ", ".join(items)
    return ", ".join(items[:MAX_NAMED]) + f", and {len(items) - MAX_NAMED} more"


def _whole_number(text: str, field: str, where: str) -> int:
    try:
        return int(text)
    except ValueError:
        raise SummaryError(
            f"{where}: `{field}` reads {text!r}, which is not a whole number; the summary adds "
            f"these up and will not guess at one"
        ) from None


# --------------------------------------------------------------------------- #
# Reading the read plan
# --------------------------------------------------------------------------- #

# The shapes plan_inventory.py writes. A sheet unit line leads with its unit id, a part id and a
# number; a review unit line leads with an ordinal and carries the unit id after it.
_PLAN_HEADER_RE = re.compile(r"^# Read plan: window ([1-9][0-9]*|r)$")
_PASS_HEADING_RE = re.compile(r"^### (\S+?)\.\s")
_SHEET_UNIT_RE = re.compile(r"^(\S+-[1-9][0-9]*)\. ")
_REVIEW_UNIT_RE = re.compile(r"^[1-9][0-9]*\. (\S+): ")
_PLAN_FIELD_RE = re.compile(r"^([a-z][a-z ]*): (.*)$")
# The left-out entries share the sheet unit line's shape behind a plain ordinal, and every planned
# block sits above them, so reading stops there.
_LEFT_OUT_HEADING = "## Deliberately left out"


def plan_passes(path: Path) -> tuple[int, list[str]]:
    """The read plan's window and every pass id its blocks carry, in the plan's order."""
    if not path.is_file():
        raise SummaryError(f"no read plan at {path}")
    try:
        text = path.read_text(encoding="utf-8")
    except Exception as e:
        raise SummaryError(f"cannot read the read plan at {path}: {e}") from e
    lines = text.splitlines()
    first = next((line.strip() for line in lines if line.strip()), "")
    header = _PLAN_HEADER_RE.match(first)
    if header is None:
        raise SummaryError(f"{path} does not open with `# Read plan: window <n>`, so it is no read plan")
    pass_ids: list[str] = []
    for line in lines:
        if line.strip() == _LEFT_OUT_HEADING:
            break
        heading = _PASS_HEADING_RE.match(line)
        if heading:
            pass_ids.append(heading.group(1))
    return _window_of(header.group(1)), pass_ids


def read_plan(path: Path, window: int, pass_id: str) -> dict:
    """
    The unit ids the pass's block carries, in the plan's order, the parts it folded in, and the
    block's own field lines (`units`, `units verified` and `summed` among them).
    """
    if not path.is_file():
        raise SummaryError(f"no read plan at {path}")
    try:
        text = path.read_text(encoding="utf-8")
    except Exception as e:
        raise SummaryError(f"cannot read the read plan at {path}: {e}") from e

    lines = text.splitlines()
    first = next((line.strip() for line in lines if line.strip()), "")
    header = _PLAN_HEADER_RE.match(first)
    if header is None:
        raise SummaryError(f"{path} does not open with `# Read plan: window <n>`, so it is no read plan")
    if _window_of(header.group(1)) != window:
        raise SummaryError(
            f"{path} is the read plan for window {header.group(1)}, and this summary is for window "
            f"{window}"
        )

    unit_re = _REVIEW_UNIT_RE if window == 3 else _SHEET_UNIT_RE
    found = False
    units: list[str] = []
    kinds: dict[str, str] = {}
    fields: dict[str, str] = {}
    for line in lines:
        if line.strip() == _LEFT_OUT_HEADING:
            break
        heading = _PASS_HEADING_RE.match(line)
        if heading:
            if found:
                break
            found = heading.group(1) == pass_id
            continue
        if not found:
            continue
        unit = unit_re.match(line)
        if unit:
            if unit.group(1) in units:
                raise SummaryError(f"{path}: pass {pass_id}'s block lists unit {unit.group(1)} twice")
            units.append(unit.group(1))
            if window == 3:
                kinds[unit.group(1)] = kind_of_line(line)
            continue
        field = _PLAN_FIELD_RE.match(line)
        if field:
            fields[field.group(1)] = field.group(2).strip()

    if not found:
        raise SummaryError(f"{path} carries no pass {pass_id} in window {window}")
    if "units" not in fields:
        raise SummaryError(f"{path}: pass {pass_id}'s block names no `units` line")
    if fields["units"] != str(len(units)):
        raise SummaryError(
            f"{path}: pass {pass_id}'s block names units {fields['units']} and lists "
            f"{len(units)} unit lines"
        )
    folded_in = [part.strip() for part in fields.get("folded in", "").split(",") if part.strip()]
    return {"path": path, "units": units, "kinds": kinds, "foldedIn": folded_in, "fields": fields}


# --------------------------------------------------------------------------- #
# Reading the ledger
# --------------------------------------------------------------------------- #

def _read_verified(parts: list[str], where: str) -> dict:
    """The keyword and value pairs of one `verified` line, every field the shape names required."""
    fields: dict[str, int] = {}
    rest = parts[4:]
    for field in VERIFIED_FIELDS:
        if field not in rest:
            raise SummaryError(f"{where}: the verified line names no `{field}` field")
        at = rest.index(field)
        if at + 1 >= len(rest):
            raise SummaryError(f"{where}: the verified line ends after `{field}` with no count")
        fields[field] = _whole_number(rest[at + 1], field, where)
    if "result" not in rest:
        raise SummaryError(f"{where}: the verified line names no `result` field")
    at = rest.index("result")
    if at + 1 >= len(rest):
        raise SummaryError(f"{where}: the verified line ends after `result` with no verdict")
    return {"unit": parts[3], "pass": parts[2], "fields": fields, "result": rest[at + 1]}


def parse_runner_line(parts: list[str], where: str) -> dict:
    """
    One runner line, split into words, read as its shape: its keyword, window, pass and unit, and
    for a `verified` line its fields and result, for a `note` line its kind and clause. A line in
    none of the three shapes is refused. `ledger.py` checks every line it appends with this.
    """
    keyword = parts[0]
    if keyword not in ("dispatch", "verified", "note"):
        raise SummaryError(
            f"{where}: the line starts with {keyword!r}, which is none of the three shapes the "
            f"ledger holds"
        )
    if len(parts) < 4:
        raise SummaryError(f"{where}: the {keyword} line names no window, pass and unit")
    line = {"keyword": keyword, "window": parts[1], "pass": parts[2], "unit": parts[3]}
    if keyword == "dispatch":
        if len(parts) < 5 or parts[4] != "sheets":
            raise SummaryError(f"{where}: the dispatch line names no `sheets` field")
    elif keyword == "verified":
        line.update(_read_verified(parts, where))
    else:
        if len(parts) < 5:
            raise SummaryError(f"{where}: the note line carries no kind and no clause")
        if parts[4] not in NOTE_KINDS:
            raise SummaryError(
                f"{where}: `{parts[4]}` is not one of the note kinds the ledger holds "
                f"({', '.join(f'`{k}`' for k in NOTE_KINDS)})"
            )
        line.update(kind=parts[4], clause=" ".join(parts[5:]))
    return line


def read_pass(path: Path, window: int, pass_id: str, plan: dict) -> dict:
    """
    Every line of this window whose unit the pass's plan block carries, whatever pass it names, in
    file order, as the three shapes, plus each note on no unit that names this pass or a part it
    folded in. A line the grammar does not hold is a refusal rather than a line stepped over: the
    ledger is a fixed-shape log, and a line nobody can read is a line nobody is counting.

    A unit whose latest `dispatch` line has no `verified` line after it is not verified, whatever
    an earlier line reads: its counts are not added, and it is named as read again with no
    verified line.
    """
    if not path.is_file():
        raise SummaryError(f"no ledger at {path}")
    # Only the whole lines, each ending in a newline, are read and hashed, so a line another runner
    # is still appending is outside both, and the lead finds these bytes again unchanged.
    try:
        data = path.read_bytes()
        whole = data[: data.rfind(b"\n") + 1]
        text = whole.decode("utf-8")
    except Exception as e:
        raise SummaryError(f"cannot read the ledger at {path}: {e}") from e

    want_window = str(window)
    members = set(plan["units"])
    parts_named = {pass_id, *plan["foldedIn"]}
    dispatched: list[str] = []
    verified: list[dict] = []
    # Each unit's latest verified line: its line number, its pass, its result, and where it sits
    # in `verified`, which keeps a unit read again at the place its first line put it.
    verified_units: dict[str, dict] = {}
    # The units with a dispatch line after their latest verified line, that is, read again.
    dispatched_since: set[str] = set()
    reads: dict[str, int] = {}
    # Each unit's dispatch lines so far, which number its reads.
    dispatch_count: dict[str, int] = {}
    notes: list[dict] = []
    notes_by_kind: dict[str, int] = {kind: 0 for kind in NOTE_KINDS}
    left_behind: dict[str, int] = {}
    lead_lines = 0
    other_lines = 0
    total_lines = 0
    last_line = ""
    # The pass's own unit lines, which settle each unit, and each read that spent nothing, by unit
    # and read: `blocked` or `interrupted`, with its note.
    member_lines: list[str] = []
    ended: dict[str, dict[int, tuple[str, str]]] = {}

    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        total_lines += 1
        parts = line.split()
        keyword = parts[0]
        if keyword.endswith(":"):
            lead_lines += 1
            continue
        where = f"{path} line {number}"
        # A malformed line of another pass is still refused here, because the grammar is the
        # file's, not this pass's.
        parsed = parse_runner_line(parts, where)
        unit = parts[3]
        if parts[1] != want_window:
            other_lines += 1
            continue
        if unit == "-":
            if parts[2] not in parts_named:
                other_lines += 1
                continue
        elif unit not in members:
            if parts[2] == pass_id:
                left_behind[unit] = left_behind.get(unit, 0) + 1
            else:
                other_lines += 1
            continue

        if keyword == "dispatch":
            if unit not in dispatched:
                dispatched.append(unit)
            dispatched_since.add(unit)
            dispatch_count[unit] = dispatch_count.get(unit, 0) + 1
        elif keyword == "verified":
            entry = {key: parsed[key] for key in ("unit", "pass", "fields", "result")}
            entry["read"] = dispatch_count.get(unit, 0)
            entry["line"] = number
            before = verified_units.get(unit)
            if before is None:
                verified_units[unit] = {
                    "line": number, "pass": parts[2], "result": entry["result"], "at": len(verified),
                }
                verified.append(entry)
                reads[unit] = 1
            elif unit not in dispatched_since:
                # Another verified line is taken only after the unit was read again, its dispatch
                # line between the two, whatever the line before reads.
                raise SummaryError(
                    f"{where}: unit {unit} already carries a verified line at line "
                    f"{before['line']}, under pass {before['pass']}, reading result "
                    f"{before['result']}, and no dispatch line for it sits between the two; a "
                    f"unit is verified again only after it is read again"
                )
            else:
                verified[before["at"]] = entry
                before.update(line=number, result=entry["result"])
                before["pass"] = parts[2]
                reads[unit] += 1
            dispatched_since.discard(unit)
        else:
            kind = parsed["kind"]
            notes_by_kind[kind] += 1
            notes.append({"unit": parts[3], "kind": kind, "clause": parsed["clause"]})
            if kind == "deviation" and unit != "-":
                if GO_ON_NOTE in parsed["clause"]:
                    # The estimator said to go on after the stop: the reads before it stop nothing.
                    ended[unit] = {}
                blocked = BLOCKED_NOTE_RE.search(parsed["clause"])
                interrupted = INTERRUPTED_NOTE_RE.search(parsed["clause"])
                if blocked:
                    ended.setdefault(unit, {})[int(blocked.group(3))] = ("blocked", parsed["clause"])
                elif interrupted:
                    ended.setdefault(unit, {})[int(interrupted.group(1))] = ("interrupted", parsed["clause"])
        if unit != "-":
            member_lines.append(line)
        last_line = line

    if not dispatched and not verified and not notes:
        raise SummaryError(
            f"{path} carries no dispatch, verified or note line for window {window} pass {pass_id}"
        )

    # A unit dispatched again after its latest verified line is being read again, and that line no
    # longer speaks for it: its counts are left out until the new read is checked.
    read_again = {
        entry["unit"]: dispatch_count[entry["unit"]]
        for entry in verified if entry["unit"] in dispatched_since
    }
    verified = [entry for entry in verified if entry["unit"] not in read_again]

    ok, skipped = plan_inventory.settled_of_lines(member_lines, window)
    # A unit not settled stops the run where its latest read was blocked, or where its last
    # ENDED_IN_A_ROW reads each spent nothing.
    stopped: dict[str, str] = {}
    for unit, reads_ended in ended.items():
        if unit in ok or unit in skipped:
            continue
        latest = dispatch_count.get(unit, 0)
        here = reads_ended.get(latest)
        if here is None:
            continue
        tail = [reads_ended.get(k) for k in range(latest - ENDED_IN_A_ROW + 1, latest + 1)]
        # The count comes first: a third read in a row that spent nothing is the estimator's to
        # clear, whatever ended it, and is never tried again as a lone block would be.
        if latest >= ENDED_IN_A_ROW and all(tail):
            stopped[unit] = f"{here[1]}, the third read in a row that was interrupted or blocked"
        elif here[0] == "blocked":
            stopped[unit] = here[1]

    return {
        "ok": ok,
        "skipped": skipped,
        "stopped": stopped,
        "dispatched": dispatched,
        "verified": verified,
        "readAgain": read_again,
        "reads": reads,
        "dispatchCount": dispatch_count,
        "ledgerLines": whole.count(b"\n"),
        "ledgerHash": hashlib.sha256(whole).hexdigest(),
        "notes": notes,
        "notesByKind": notes_by_kind,
        "leftBehind": left_behind,
        "leadLines": lead_lines,
        "otherLines": other_lines,
        "totalLines": total_lines,
        "lastLine": last_line,
    }


# --------------------------------------------------------------------------- #
# The trades file
# --------------------------------------------------------------------------- #

# The trades line where the pass's units created nothing on any trade, and where it was summed with no
# trades file. The lead's record script reads the first as a pass that wrote no item and refuses the
# second, since a pass summed with no trades file has no item count to report.
TRADES_NONE_LINE = "trades: no trade on any unit of this pass"
TRADES_NO_FILE_LINE = "trades: no trades file for this pass"


def read_trades(path: Path) -> dict[str, list[tuple[str, int]]]:
    """
    One trades file, as each unit's trade lines: (catalog id, item count). A catalog id carries
    spaces, so the count is the last word of the line and the id is everything between the keyword
    and it.

    A runner writes a unit's trades through `unit_report.py trades`, which replaces the unit's
    earlier lines with its latest set, so the file holds one set per unit and every line a unit has
    is added.
    """
    if not path.is_file():
        raise SummaryError(f"no trades file at {path}")
    try:
        text = path.read_text(encoding="utf-8")
    except Exception as e:
        raise SummaryError(f"cannot read the trades file at {path}: {e}") from e

    by_unit: dict[str, list[tuple[str, int]]] = {}
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        parts = line.split()
        where = f"{path} line {number}"
        if len(parts) >= 4 and parts[1] == "trade":
            by_unit.setdefault(parts[0], []).append(
                (" ".join(parts[2:-1]), _whole_number(parts[-1], "trade count", where))
            )
            continue
        # A trade the unit updated a row on or raised a Question naming. The plan reads it to choose
        # an addendum's reviews; the summary's trades line counts created items only, so it is skipped.
        if len(parts) >= 3 and parts[1] == "touched":
            continue
        raise SummaryError(
            f"{where}: the line is neither `<unit id> trade <catalog id> <count>` nor "
            f"`<unit id> touched <catalog id>`"
        )
    return by_unit


def sum_trades(pass_data: dict, pass_id: str, path: Path) -> tuple[dict[str, int], dict]:
    """
    The trades of every unit the summary counts, each read off the file of the pass its `verified`
    line names, plus what the bounds line says about the files: the other passes' files read and
    the lines of this file for a unit the summary does not count.
    """
    files: dict[Path, dict] = {path: read_trades(path)}
    by_trade: dict[str, int] = {}
    read_here: set[str] = set()
    for entry in pass_data["verified"]:
        source = path if entry["pass"] == pass_id else path.parent / f"{entry['pass']}.txt"
        if source not in files:
            files[source] = read_trades(source)
        if source == path:
            read_here.add(entry["unit"])
        for code, count in files[source].get(entry["unit"], []):
            by_trade[code] = by_trade.get(code, 0) + count
    left_out = {
        unit: len(lines) for unit, lines in files[path].items() if unit not in read_here
    }
    return by_trade, {
        "beside": [source for source in files if source != path],
        "leftOut": left_out,
    }


def _trades_line(by_trade: dict[str, int]) -> str:
    """Ordered by item count, highest first, then by catalog id, so the reading is stable."""
    if not by_trade:
        return TRADES_NONE_LINE
    ordered = sorted(by_trade.items(), key=lambda pair: (-pair[1], pair[0]))
    return "trades: " + ", ".join(f"{code} x{count}" for code, count in ordered)


# --------------------------------------------------------------------------- #
# The summary
# --------------------------------------------------------------------------- #

def summary_lines(
    pass_data: dict, window: int, pass_id: str, ledger: Path, trades_line: str,
    review_line: str | None,
) -> list[str]:
    by_unit = {entry["unit"]: entry for entry in pass_data["verified"]}
    # A unit verified with no dispatch line is still this pass's work, so it is read in the order
    # its verified line arrived rather than left out of the list.
    order = list(pass_data["dispatched"])
    for entry in pass_data["verified"]:
        if entry["unit"] not in order:
            order.append(entry["unit"])

    lines = [f"window: {window}   pass: {pass_id}"]
    lines.append("units read: " + (", ".join(order) if order else "none"))

    for unit in order:
        entry = by_unit.get(unit)
        if entry is None:
            counts = " ".join(f"{field} -" for field in SUMMARY_FIELDS)
            lines.append(f"per unit: {unit} {counts} verified {'skipped' if unit in pass_data['skipped'] else 'no'}")
            continue
        counts = " ".join(f"{field} {entry['fields'][field]}" for field in SUMMARY_FIELDS)
        verdict = "yes" if entry["result"] == "ok" else "skipped" if unit in pass_data["skipped"] else "no"
        again = _read_again(pass_data["reads"][unit])
        lines.append(f"per unit: {unit} {counts}{again} verified {verdict}")

    totals = {
        field: sum(entry["fields"][field] for entry in pass_data["verified"])
        for field in VERIFIED_FIELDS
    }
    lines.append(
        f"totals verified: created {totals['created']} (entry count under the unit prefixes), "
        f"items {totals['items']} (reader's own item count), updated {totals['updated']}, "
        f"questions {totals['questions']} replied {totals['replied']}"
    )

    lines.append(trades_line)

    conflicted = [entry["unit"] for entry in pass_data["verified"] if entry["fields"]["conflicts"]]
    if totals["conflicts"]:
        lines.append(f"conflicting rows: {totals['conflicts']}, on units {', '.join(conflicted)}")
    else:
        lines.append("conflicting rows: none")

    for kind in ("overlap", "anomaly", "unread", "grain", "door"):
        lines.extend(_note_lines(pass_data["notes"], kind))

    kinds: list[str] = []
    for note in pass_data["notes"]:
        if note["kind"] != "kinds":
            continue
        for word in note["clause"].split():
            if word not in kinds:
                kinds.append(word)
    lines.append(f"{KINDS_LINE}: " + (", ".join(kinds) if kinds else "none"))

    lines.extend(_note_lines(pass_data["notes"], "deviation"))

    if review_line is not None:
        lines.append(review_line)

    through = pass_data["lastLine"] or "nothing"
    lines.append(f"ledger: {ledger}, appended through {through}")
    lines.append(f"ledger lines: {pass_data['ledgerLines']} sha256 {pass_data['ledgerHash']}")
    return lines


def _read_again(reads: int) -> str:
    """What a unit's `per unit:` line says where its runner read it again after a mismatch."""
    if reads == 1:
        return ""
    return " read twice" if reads == 2 else f" read {reads} times"


def ledger_digest(data: bytes, lines: int) -> str | None:
    """
    The sha256 of a ledger's first whole lines, as the summary's `ledger lines:` line names it, or
    None where the ledger holds fewer whole lines than that.
    """
    end = 0
    for _ in range(lines):
        at = data.find(b"\n", end)
        if at < 0:
            return None
        end = at + 1
    return hashlib.sha256(data[:end]).hexdigest()


def _same_place(one: Path, other: Path) -> bool:
    return os.path.normcase(str(one.resolve())) == os.path.normcase(str(other.resolve()))


def check_placement(ledger: Path, plan: Path, out: Path) -> None:
    """
    The ledger is the run folder's own: named `ledger.md`, in the folder the read plan sits in, its
    summary written into the `reports` folder beside it. A copy of the ledger, or a ledger filtered
    into another file, is refused, since a summary of it is no summary of the pass.
    """
    if ledger.name != LEDGER_NAME:
        raise SummaryError(
            f"{ledger} is not the run folder's {LEDGER_NAME}; a pass is summed off that file alone, "
            f"never off a copy or a filtered part of it"
        )
    if not _same_place(ledger.parent, plan.parent):
        raise SummaryError(
            f"{ledger} is not in the folder of the read plan {plan}; a pass is summed off the run "
            f"folder's own {LEDGER_NAME}"
        )
    if not _same_place(out.parent, ledger.parent / REPORTS_FOLDER):
        raise SummaryError(
            f"{out} is not in {ledger.parent / REPORTS_FOLDER}, where the lead's record script "
            f"reads the summary"
        )


def _note_lines(notes: list[dict], kind: str) -> list[str]:
    label = NOTE_LINES[kind]
    of_kind = [note for note in notes if note["kind"] == kind]
    if not of_kind:
        return [f"{label}: none"]
    out: list[str] = []
    for note in of_kind:
        where = "" if note["unit"] == "-" else f"{note['unit']} "
        out.append(f"{label}: {where}{note['clause']}")
    return out


# --------------------------------------------------------------------------- #
# Window 3: the review's own report
# --------------------------------------------------------------------------- #

def _reviewer_label(line: str) -> str | None:
    """
    The window 3 report label a line opens with, or None where it opens with none of them: a
    review's, a manual part's or a standard lines unit's, longest first.
    """
    for label in WINDOW_3_LABELS:
        if line == f"{label}:" or line.startswith(f"{label}: "):
            return label
    return None


def read_review(path: Path) -> dict:
    """
    The searches a review ran and the pages it opened, off its own report: the first whole number on
    `searches:`, and one page per line under `pages opened:` up to the next label of the shape, a
    list that reads none as the report check reads none (`none (no drawing pages)` among them)
    opening no page.
    """
    if not path.is_file():
        raise SummaryError(f"no review report at {path}, so the pages it opened cannot be counted")
    try:
        text = unit_report_script.report_text(path.read_bytes())
    except Exception as e:
        raise SummaryError(f"cannot read the review report at {path}: {e}") from e
    if text is None:
        raise SummaryError(f"the review report at {path} is not UTF-8 text")
    # Counted off the same text the report check held it to.
    text = unit_report_script.chosen_text(text, unit_report_script.WINDOW_3_KINDS)

    searches: int | None = None
    searches_seen = False
    opened: list[str] = []
    pages_seen = False
    inside = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        label = _reviewer_label(line)
        if label is None:
            if inside:
                opened.append(line)
            continue
        inside = label == "pages opened"
        rest = line[len(label) + 1:].strip()
        if inside:
            pages_seen = True
            if rest:
                opened.append(rest)
        elif label == "searches" and not searches_seen:
            searches_seen = True
            number = re.search(r"\d+", rest)
            if number is not None:
                searches = int(number.group(0))
    if not searches_seen:
        raise SummaryError(f"{path} carries no `searches:` line")
    if searches is None:
        raise SummaryError(f"{path}: the `searches:` line carries no whole number")
    if not pages_seen:
        raise SummaryError(f"{path} carries no `pages opened:` line")
    pages = len([item for item in unit_report_script._report_items(opened) if item.lower() != "none"])
    return {"pagesOpened": pages, "searches": searches}


def unit_report(folder: Path, unit: str, read: int, dispatched: int) -> Path:
    """
    The report of the read a unit's latest verified line checked, `read` the unit's dispatch lines
    above that line and `dispatched` all of them. A runner renames `<unit id>.md` to
    `<unit id>.read-<k>.md` before read k + 1, so a read that a later dispatch line follows left
    its report at `<unit id>.read-<read>.md`, and the latest read's report is `<unit id>.md`, or
    `<unit id>.read-<read>.md` where the runner renamed it and stopped before the next dispatch
    line. A newer report that no check read, and any other read's, are never taken. Where the one
    named is not there, the reader of the report refuses it by name.
    """
    current = folder / f"{unit}.md"
    renamed = folder / f"{unit}.read-{read}.md"
    if read < dispatched:
        return renamed
    return renamed if not current.is_file() and renamed.is_file() else current


def review_line(reviews: list[dict], restored: int = 0) -> str:
    """
    The pages opened and searches run, added up over the reports the readers wrote of the pass's
    units verified ok, and beside them how many units' figures are not known because their report
    was restored from the record.
    """
    if not reviews and not restored:
        return REVIEW_NOT_READ_LINE
    pages = sum(review["pagesOpened"] for review in reviews)
    searches = sum(review["searches"] for review in reviews)
    return f"review: pages opened {pages}, searches {searches}, reports restored {restored}"


REVIEW_NOT_READ_LINE = "review: not read, no review of this pass carries a verified line reading ok"


def window_3_reports(folder: Path, plan: dict, pass_data: dict) -> tuple[list[dict], int, list[Path]]:
    """
    The pages opened and searches of each unit of the pass whose latest verified line reads ok, off
    the report of the read that line checked where `unit_report.py check` holds it whole, and the
    count of those units whose report was restored instead. A unit whose latest verified line reads
    mismatch adds nothing and needs no report. A unit with neither a whole report nor a restored one
    of that read is refused by name, with the command that restores it.
    """
    reviews: list[dict] = []
    restored = 0
    paths: list[Path] = []
    by_unit = {entry["unit"]: entry for entry in pass_data["verified"]}
    for unit in plan["units"]:
        entry = by_unit.get(unit)
        if entry is None or entry["result"] != "ok":
            continue
        read = entry["read"]
        path, was_restored, problems = report_of_read(
            folder, unit, read, pass_data["dispatchCount"].get(unit, 0), plan["kinds"].get(unit, "review"),
        )
        if not problems:
            reviews.append(read_review(path))
            paths.append(path)
            continue
        if was_restored:
            restored += 1
            paths.append(path)
            continue
        raise SummaryError(
            f"{path} is no whole report ({problems[0]}), and no restored report of that read is at "
            f"{folder / unit_report_script.restored_name(unit, read)}; run `unit_report.py restore` "
            f"for unit {unit} and sum the pass again"
        )
    return reviews, restored, paths


def report_of_read(folder: Path, unit: str, read: int, dispatched: int, kind: str) -> tuple[Path, bool, list[str]]:
    """
    The report a unit's verified read `read` counts off, as this summary selects it: the reader's
    report of that read where `unit_report.py check` holds it whole, otherwise the restored report
    of that read where one is on file. Returns the path, whether it is the restored one, and what
    keeps the reader's report from counting (empty where it counts). The lead's record script names
    a manual part's pages by the same selection.
    """
    path = unit_report(folder, unit, read, dispatched)
    problems = unit_report_script.problems_of_file(path, kind)
    if not problems:
        return path, False, []
    kept = folder / unit_report_script.restored_name(unit, read)
    if kept.is_file():
        return kept, True, problems
    return path, False, problems


# --------------------------------------------------------------------------- #
# The hand-back
# --------------------------------------------------------------------------- #

def hand_back_lines(
    pass_data: dict, plan: dict, window: int, pass_id: str, out: Path, review: str | None,
    stamp: str | None = None,
) -> list[str]:
    """The few lines the runner returns to the lead; the summary file carries the rest."""
    result_of = {entry["unit"]: entry["result"] for entry in pass_data["verified"]}
    skipped = pass_data["skipped"]
    unverified: list[str] = []
    for unit in plan["units"]:
        if unit in skipped:
            continue
        if unit not in result_of:
            # A unit whose latest dispatch line has no verified line after it names that read.
            read = pass_data["dispatchCount"].get(unit, 0)
            unverified.append(f"{unit} read {read} no verified line" if read else f"{unit} no verified line")
        elif result_of[unit] != "ok":
            unverified.append(f"{unit} mismatch")

    # The stamp names the dispatch this hand-back answers, so the lead takes it from that dispatch alone.
    lines = [f"window: {window}   pass: {pass_id}" + (f"   stamp: {stamp}" if stamp else "")]
    lines.append(f"units: {len(plan['units'])}, verified {len(plan['units']) - len(unverified) - len(skipped)}")
    lines.extend(f"unverified: {entry}" for entry in unverified or ["none"])
    lines.extend(
        [f"skipped: {unit} {skipped[unit]}" for unit in plan["units"] if unit in skipped] or ["skipped: none"]
    )
    stopped = pass_data["stopped"]
    lines.extend(
        [f"stopped: {unit} {stopped[unit]}" for unit in plan["units"] if unit in stopped] or ["stopped: none"]
    )
    unread = [
        note for note in pass_data["notes"]
        if note["kind"] == "unread" and not (note["unit"] in skipped and note["clause"] == skipped[note["unit"]])
    ]
    if unread:
        for note in unread:
            where = "" if note["unit"] == "-" else f"{note['unit']} "
            lines.append(f"unread: {where}{note['clause']}")
    else:
        lines.append("unread: none")
    by_kind = pass_data["notesByKind"]
    lines.append(
        f"notes: anomalies {by_kind['anomaly']}, overlaps {by_kind['overlap']}, deviations "
        f"{by_kind['deviation']}, kinds {by_kind['kinds']}"
    )
    if review is not None:
        lines.append(review)
    lines.append(f"report: {out}")
    return lines


def _lines_named(counts: dict[str, int]) -> str:
    if not counts:
        return "none"
    return _named([f"{unit} ({n} line{'' if n == 1 else 's'})" for unit, n in counts.items()])


def bounds_line(
    pass_data: dict, plan: dict, window: int, pass_id: str, ledger: Path, trades: Path | None,
    trades_read: dict | None,
) -> str:
    placed = sum(
        count for kind, count in pass_data["notesByKind"].items() if kind in PLACED_KINDS
    )
    read = sum(pass_data["notesByKind"].values())
    by_kind = ", ".join(
        f"`{kind}` {pass_data['notesByKind'][kind]}"
        + ("" if kind in PLACED_KINDS else " with no summary line")
        for kind in NOTE_KINDS
    )
    verified_units = {entry["unit"] for entry in pass_data["verified"]}
    unverified = [
        f"{unit} (read {pass_data['readAgain'][unit]})" if unit in pass_data["readAgain"] else unit
        for unit in pass_data["dispatched"] if unit not in verified_units
    ]
    moved = [
        f"{entry['unit']} ({entry['pass']})"
        for entry in pass_data["verified"] if entry["pass"] != pass_id
    ]
    read_again = [
        f"{unit} ({n} verified lines)" for unit, n in pass_data["reads"].items() if n > 1
    ]
    folded_in = ", ".join(plan["foldedIn"]) if plan["foldedIn"] else "none"
    if trades is None or trades_read is None:
        trades_said = "none given"
    else:
        beside = trades_read["beside"]
        trades_said = (
            f"{trades}"
            + (f", and beside it {_named([str(p) for p in beside])}" if beside else "")
            + f"; trades lines for a unit this summary does not count: "
            + _lines_named(trades_read["leftOut"])
        )
    return (
        f"pass_summary: read {ledger}, {pass_data['totalLines']} lines, and the read plan "
        f"{plan['path']}; window {window} pass {pass_id} carries units {len(plan['units'])}, "
        f"folded in {folded_in}: units dispatched {len(pass_data['dispatched'])}, verified "
        f"{len(pass_data['verified'])}, notes read {read} placed {placed} ({by_kind}); "
        f"lines of another window or pass {pass_data['otherLines']}, lead lines "
        f"{pass_data['leadLines']}; dispatched with no verified line: "
        f"{_named(unverified) if unverified else 'none'}; verified under another pass: "
        f"{_named(moved) if moved else 'none'}; verified again after a read again: "
        f"{_named(read_again) if read_again else 'none'}; lines naming this pass for a unit its plan block "
        f"does not carry: {_lines_named(pass_data['leftBehind'])}; trades file {trades_said}"
    )


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Sum one pass of a scope run off the run ledger, into the pass summary shape.",
    )
    parser.add_argument("ledger", type=Path, help="the run folder's ledger.md")
    parser.add_argument("window", type=parse_window, help="the window the pass belongs to: 1, 2, 3, or r for the recheck")
    parser.add_argument("pass_id", metavar="pass", help="the pass id, exactly as the ledger spells it")
    parser.add_argument(
        "--plan", type=Path, required=True,
        help="the read plan the pass runs off, whose block for the pass lists the units it carries",
    )
    parser.add_argument(
        "--out", type=Path, required=True,
        help="the summary file, <run folder>/reports/<pass id>.md",
    )
    parser.add_argument(
        "--stamp",
        help="the stamp of the dispatch this pass runs under, off its runner file's name, printed on the "
             "hand-back's first line",
    )
    parser.add_argument(
        "--trades", type=Path,
        help="the pass's trades file, one line per trade per unit and one per trade a unit touched",
    )

    args = parser.parse_args(argv)

    try:
        check_placement(args.ledger, args.plan, args.out)
        plan = read_plan(args.plan, args.window, args.pass_id)
        pass_data = read_pass(args.ledger, args.window, args.pass_id, plan)
        trades_read = None
        if args.trades is None:
            trades_line = TRADES_NO_FILE_LINE
        else:
            by_trade, trades_read = sum_trades(pass_data, args.pass_id, args.trades)
            trades_line = _trades_line(by_trade)
        review = None
        review_paths: list[Path] = []
        if args.window == 3:
            reviews, restored, review_paths = window_3_reports(
                args.ledger.parent / REPORTS_FOLDER, plan, pass_data,
            )
            review = review_line(reviews, restored)
        elif args.window == RECHECK_WINDOW:
            # Only a unit verified ok counts what its report found; a skipped unit's last read
            # failed its check, so its rows read as not confirmed in the retire step instead.
            read_of = {entry["unit"]: entry["read"] for entry in pass_data["verified"] if entry["unit"] in pass_data["ok"]}
            review_paths = [
                unit_report(
                    args.ledger.parent / REPORTS_FOLDER, unit, read_of[unit],
                    pass_data["dispatchCount"].get(unit, 0),
                )
                for unit in plan["units"] if unit in read_of
            ]
            review = recheck_line([read_outcomes(path) for path in review_paths])
        summary = summary_lines(
            pass_data, args.window, args.pass_id, args.ledger, trades_line, review,
        )
        # Replaced whole through the ledger script's one helper, so a stop partway leaves the last
        # summary or this one. Bytes, so the file is the same on every seat: a text write ends
        # Windows lines in CRLF.
        import ledger as ledger_script

        try:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            ledger_script.publish(args.out, "".join(f"{line}\n" for line in summary).encode("utf-8"))
        except (OSError, ledger_script.LedgerError) as e:
            raise SummaryError(f"cannot write the summary to {args.out}: {e}") from e
        for line in hand_back_lines(pass_data, plan, args.window, args.pass_id, args.out, review, args.stamp):
            print(line)
        bounds = bounds_line(
            pass_data, plan, args.window, args.pass_id, args.ledger, args.trades, trades_read,
        )
        if review_paths:
            bounds += f"; review reports {_named([str(path) for path in review_paths])}"
        print(f"{bounds}; summary written to {args.out}", file=sys.stderr)
    except SummaryError as e:
        print(f"pass_summary: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
