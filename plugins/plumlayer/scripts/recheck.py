"""
recheck.py: plan the recheck of a new delivery's scope items, check what each unit found, choose
the items to retire, and report the recheck by package.

A new delivery replaces pages the scope list cites. The carry adds every box that reads the same
onto the new page; the scope pass cites the new pages it reads; what is left is each scope item's
reference on a replaced page that nothing cited again on the new page, which the comparison names
`open`. The recheck reads those rows one sheet at a time and, for each, cites the item again on the
new page, updates the row, reads it as removed, or names it as not found. A row read removed names
what on the new delivery says so, on a box, or, where nothing on its drawings says the work was
removed, the whole sheet and one `asked:` line naming the Question the rechecker raised or linked to
ask the design team to confirm the removal. An item whose every open row reads removed with a note,
and that holds no source on a current page, is retired as removed by the delivery, on the
estimator's approval of the plan; an item with a row not found is his to settle, and an item with an
asked row stays on his list until he retires it.

A delivery that came with its project manual also lists, in `manualRows`, each scope item citing a
section of an earlier manual, with the section and how the new manual carries it. Each such row is
read the same way, one unit per section, keyed `section <packed number>`: cited again on the new
manual or on a current sheet, updated, read as removed, or not found. Its old file is named by its
delivery's label where it has one and by its filename otherwise.

This script copies field values, counts them and refuses. It reads no record and opens no page:
the rows come off copies of `compare_delivery_status` a fresh agent put on disk byte for byte, and
what a unit found comes off its own report. It never sums a figure the lead says out loud by hand.

Files, all under `<run folder>/recheck/` except the read plan and the reports:

    rows-before/page-NNN.json   compare_delivery_status(kind: "scopeItem", limit: 200, offset: n),
                                taken once the pass's packages are folded
    rows-after/page-NNN.json    the same, taken again once every sheet unit is settled
    files.json                  list_files, which names each file's delivery
    packages.json               solicitation_list_packages, for each package's name by its trade
    plan.json                   this script's own: each unit id with the sheet or the items it
                                carries, so an id keeps on a run again
    units/<unit id>.json        a sheet unit's rows, each copied whole with its row key
    retire/<unit id>.json       a retire unit's items, each with its reason, basis and sources
    <run folder>/read-plan.md   the read plan, `# Read plan: window r`, which the runner, the
                                passes listing, the record script and the check-in read

Four modes:

    sh run.sh recheck.py plan --run <run folder> --delivery-plan <plan.md> --deliveries <deliveries.json>

        Reads every page of rows-before, refuses a page of another delivery than `run.json` names,
        one measured under another rule version than the plan file names, one whose comparison is
        not complete, pages that leave a row out or carry one twice, and a row that is not a scope
        item's. A row is one reference, known by its own identity as the comparison names it: its
        subject, its entry ids, its sheet, its old page and its box; pages carrying one identity
        twice, or fewer identities than their total, are refused; `referenceRows` and `manualRows`
        are held to their own totals, and a manual row's identity adds its section. Takes the rows reading `open:
        true`, one unit per sheet number, a row of a sheet the delivery no longer prints under its
        old number and a row naming no sheet under its old page, each row keyed `<unit id>.<n>`,
        its `n` bound to its identity in plan.json so rows fetched in another order keep their
        keys. Each old page's delivery is read off files.json and
        its label off the delivery list; a file of no delivery the list carries is refused, since
        the retire reason names it. Units are grouped by the letters their sheet number opens
        with, numbered `<tag>-R<letters>-<n>`, at most 12 to a pass, a pass under three folded into
        its neighbour as the plan script folds, and an id already bound to a sheet in plan.json
        keeps it while that sheet's rows read the same, identity for identity and field for field.
        A sheet whose rows changed takes a new id, never one handed out before, so a report written
        over the old rows counts for nothing. The retire passes plan.json already binds are written
        again beside them.

    sh run.sh recheck.py retire --run <run folder> --delivery-plan <plan.md>

        Once every sheet unit is settled, its `verified r` line reading ok or its two reads spent
        and skipped as `plan_inventory.settled_units` reads it, reads rows-after and each verified
        sheet unit's report. Every row of a skipped sheet unit reads `unresolved`, its report never
        opened, and an item with any such row is his to settle, never retired, since what the
        recheck found on that sheet is not confirmed. An item each of whose open rows reads removed, none not found, and
        none of whose rows on the replaced pages reads `open: false` or `itemOnCurrentPage: true`
        in rows-after, and none of whose rows carries an `asked:` line, is retired. An item with an
        asked row stays on his list and is never retired here: it is held after an item with an
        unresolved row and before an item with a row not found; `itemOnCurrentPage` is the comparison's answer that the item
        holds a source other than one index_citations wrote on some page of the current set, such
        as a sheet its work moved to. A row the comparison wrote before it gave that answer carries
        none: only its `open` keeps the item, and the printed line counts those rows. Items to
        retire go up to 25 to a unit, `<tag>-rt-<n>`, each with the approval's words as its basis, its
        reason `Removed by <label>: on <old sheet> in <old label>, no longer on <new sheet>`, and
        as its sources the sheets its rows name as showing the removal, at most 10, a page with no
        sheet number as a `document-page`. A reason past
        the REASON_MAX characters retire_scope_item takes names its old sheets by group, then only
        their count, the sources naming where the removal shows; nothing is cut. An item with a
        row not found, with more than 10 such sheets, or whose basis or reason still runs past
        REASON_MAX, is his to settle and is never retired.
        Writes the read plan with the sheet passes and the retire passes.

    sh run.sh recheck.py check --report <run folder>/reports/<unit id>.md

        One unit's report against its rows file or items file: every row or item carries exactly
        one outcome line, none carries two, none names a row or an item the unit does not carry,
        a row cited again or changed names the page it was cited on and the box or the whole
        sheet, a row read as removed names the sheet that shows it the same way, and a row not
        found names no page. A page on the manual reads `section <packed> <fileId> p<page>` with a
        box or `section: <what it says>`, and its file must be one the delivery's manual names.
        A row read removed names a page of a file the new delivery carries, by files.json, and a
        page with no sheet number as `page <fileId> p<page>`, never as the sheet `unnumbered`.
        A row of a sheet read removed on the whole sheet carries exactly one `asked:` line,
        `asked: <row key> | <question id> | <raised, linked or closed> | <the title as a JSON
        string>`, and no other row carries one: a removal on a box, a manual row and a row not read
        removed are refused with one, and two on one row are refused. Its Question must be on the
        report's `questions linked:` line with the row's subject, and a raised one on `questions
        raised ids:`. The report's Questions raised count is its raised ids, its replied count is 0
        exactly where it names no replied id and never fewer than it names, every row a `questions
        linked:` line names is one of the unit's, and a unit whose only writes are Questions counts
        each citation of a Question on a row as sent and landed.
        Prints the counts and what the runner finds back on the record: each subject on the sheet
        page it was cited on, each subject cited on the manual as one `manualUpdates` claim for
        verify_unit, and each item retired. A sheet unit that cited and
        changed nothing prints `verify sheets (0): none`. Where its report names no Question, it
        must read 0 created, 0 updated, 0 Questions raised and replied, 0 sent and 0 landed, since
        the runner then makes no verify_unit call; where it names one, it must read 0 created and 0
        updated, and the runner finds its Questions back in a verify_unit call of their own.

    sh run.sh recheck.py report --run <run folder> --delivery-plan <plan.md> [--start <lines>]

        The recheck by package, off rows-before, rows-after, the unit reports and plan.md: the
        references carried forward, counted only where the plan's `carried:` line records a carry
        that ran, held against what the carry wrote and found there on scope items, off its last
        call split by kind, or, on a `carried:` line that splits no last call by kind, off the
        boxes it wrote on scope items where that call found none already there and off the rows
        alone otherwise, saying which; re-cited by the pass, a closed row that read the same with
        no carry among them; re-cited by the recheck; rows changed; rows removed, each
        named; rows left for him, each named; each row on a sheet the recheck skipped, named
        `not confirmed:` by its item's subject, which the closing report turns into its name;
        each row read removed with no note, counted by package apart from those and named
        `asked:` with its Question's title, after the other named rows; each item two units of two
        passes, which run at the same time, each raised a Question about, named once as `may be
        the same Question twice:`, while two Questions from the units of one pass, which run one
        after another, are two changes; and
        each row of an item a skipped retire unit carried, named `retire not confirmed:`, counted
        as no retire. An item on two packages counts in each, and a line
        says how many do; a line over the project counts each row once. Its first line is the
        `phase: recheck complete` line the lead appends as it prints. Output stops before
        PRINT_CAP characters, its last line naming the command that prints the rest.

Exit codes:
  0  wrote or printed what the mode names.
  1  a named failure, one line on stderr: a file that is not there or does not parse, a page or
     row refused as above, a plan file not approved or of another delivery, a retire run while a
     sheet unit is neither verified nor skipped, a report whose outcome lines do not cover its unit's rows or
     items exactly once, and a partition of the open rows by outcome that does not add up.
  2  argparse rejected the invocation.

Grounding role: copies and counts. A row's outcome, an item's name and what showed its removal are
the rechecker's reading, copied off its report as it wrote them; nothing here fills a gap.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pass_summary  # noqa: E402
import plan_inventory  # noqa: E402

PlanError = plan_inventory.PlanError

WINDOW = pass_summary.RECHECK_WINDOW
FOLDER = "recheck"
ROWS_BEFORE = "rows-before"
ROWS_AFTER = "rows-after"
PLAN_FILE = "plan.json"
UNITS_FOLDER = "units"
RETIRE_FOLDER = "retire"
READ_PLAN = "read-plan.md"
ITEMS_PER_RETIRE_UNIT = 25
SOURCES_PER_RETIRE = 10
# FIELD_VALUE_MAX, the most characters retire_scope_item's reason and basis each take, counted as
# the api counts a string's length, in UTF-16 code units.
REASON_MAX = 2000
RETIRE_PASS = "rt"
# What the retire step reads for every row of a sheet unit the recheck skipped, its two reads
# spent on checks that failed: what the rechecker found there is not confirmed.
UNRESOLVED = "unresolved"
PRINT_CAP = 25_000
NO_LETTERS = "NONE"
# The letters a section unit groups under, and its key, so a section never shares a sheet's unit.
SECTION_LETTERS = "SPEC"
SECTION_KEY = "section "
# How an outcome line names a page with no sheet number that shows a removal, cited as a document page.
DOCUMENT_PAGE = "page"
# How the new manual carries a section, in the words the report gives a row left for him.
MANUAL_ANSWER_WORDS = {
    "sectionReprinted": "the new manual prints the section again",
    "manualNotReadYet": "a file of the new manual is not read yet",
    "sectionNotPrinted": "the new manual lists the section in its contents and prints no page of it",
    "sectionNotInManual": "the new manual does not carry the section",
}

_LETTERS_RE = re.compile(r"[A-Za-z]+")
_PAGE_FIELD_RE = re.compile(r"^(.+) (\S+) p([1-9][0-9]*)$")
_BOX_RE = re.compile(r"^box \[(-?[0-9.]+), (-?[0-9.]+), (-?[0-9.]+), (-?[0-9.]+)\] (.+)$")
_WHOLE_SHEET_RE = re.compile(r"^whole sheet: (.+)$")
_SECTION_PLACE_RE = re.compile(r"^section ([0-9]{6}(?:\.[0-9]+)?) (\S+) p([1-9][0-9]*)$")
_SECTION_SHOWN_RE = re.compile(r"^section: (.+)$")
_HEADER_RE = re.compile(r"^unit: (\S+)\s+pass: (\S+)\s+window: r$")
_LAST_CALL_RE = re.compile(
    r"last call: carried ([0-9]+) on scope items and [0-9]+ on Questions, already there ([0-9]+) "
    r"on scope items and [0-9]+ on Questions"
)
# The `carried:` line a sizer before the split by kind wrote: the boxes by kind over every call, and
# the last call's carried and already there over both kinds together.
_OLD_CARRIED_RE = re.compile(
    r"^[0-9]+ boxes over [0-9]+ calls, ([0-9]+) on scope items and [0-9]+ on Questions; "
    r"last call: carried [0-9]+, already there ([0-9]+),"
)
_REPORT_COUNTS_RE = re.compile(
    r"^created: ([0-9]+)\s+updated: ([0-9]+)\s+questions raised: ([0-9]+)\s+questions replied: ([0-9]+)$"
)
_REPORT_SENT_RE = re.compile(r"^sent: ([0-9]+)\s+landed: ([0-9]+)\s+conflicts: ")
# A row read removed with no note on the new drawings, and the Question to the design team about it.
# `linked` names an open Question already on the project, and `closed` a closed one.
_ASKED_RE = re.compile(r"^asked: (\S+) \| (question:[^\s|]+) \| (raised|linked|closed) \| (.+)$")
# A recheck unit's dispatch line, for the pass it ran in.
_DISPATCH_R_RE = re.compile(r"^dispatch r (\S+) (\S+) ")
_QUESTION_ID_RE = re.compile(r"question:[^\s,;()|]+")
_SUBJECT_ID_RE = re.compile(r"scopeItem:[^\s,;()|]+")
# The report's labelled lines a Question is named on, each running on over the lines after it.
_QUESTION_FIELDS = ("questions raised ids", "questions replied ids", "questions linked")
_REPORT_LABEL_RE = re.compile(r"^([a-z][a-z -]*?):(?:\s|$)")


def _named(items: list[str]) -> str:
    return plan_inventory._named(items)


def _write(path: Path, payload) -> int:
    data = (payload if isinstance(payload, str) else json.dumps(payload, indent=2) + "\n").encode("utf-8")
    plan_inventory._write_atomically(path, data)
    return len(data)


def _page(page) -> str:
    return "none" if page is None else f"{page['fileId']} p{page['page']}"


def _length(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


def row_identity(row: dict) -> str:
    """One reference as the comparison names it: its subject, entry ids, sheet, old page and box,
    and on a manual row its section, added only there so a sheet row's identity reads as before."""
    held = [row.get("subject"), sorted(row.get("entryIds") or []), row.get("sheetNumber"), row.get("old"), row.get("box")]
    if row.get("section"):
        held.append(row["section"])
    return json.dumps(held, sort_keys=True)


def _contents(row: dict) -> str:
    return hashlib.sha256(json.dumps(row, sort_keys=True).encode("utf-8")).hexdigest()[:16]


# --------------------------------------------------------------------------- #
# The inputs
# --------------------------------------------------------------------------- #

def _run(folder: Path) -> dict:
    run = plan_inventory._read_run(folder)
    if run is None:
        raise PlanError(f"{folder} holds no {plan_inventory.RUN_FILE}, so the recheck has no delivery or unit tag to hold to")
    return run


def read_rows(folder: Path, run: dict, plan_doc: dict) -> list[dict]:
    """Every row of the pages a fetch put in `folder`, held to the delivery and the rule version:
    the reference rows, then the manual rows, each list held to its own total."""
    if plan_doc["ruleVersion"] is None:
        raise PlanError(f"{plan_doc['path']}: its `measured:` line names no rule version to hold the rows to")
    pages = sorted(folder.glob("page-*.json")) if folder.is_dir() else []
    if not pages:
        raise PlanError(f"no page of compare_delivery_status under {folder}; the fetch puts them there")
    rows: list[dict] = []
    seen: set[str] = set()
    # The pages page both lists with one offset, so a page past one list's end carries none of its
    # rows. A page written before the comparison listed the manual carries no `manualRows`.
    held: dict[str, int] = {"referenceRows": 0, "manualRows": 0}
    totals: dict[str, int | None] = {"referenceRows": None, "manualRows": None}
    for path in pages:
        data = plan_inventory._read_json(path, "a page of the comparison")
        delivery = data.get("delivery") if isinstance(data, dict) else None
        if not isinstance(delivery, dict) or delivery.get("id") != run["deliveryId"]:
            raise PlanError(
                f"{path} is the comparison of delivery {delivery.get('id') if isinstance(delivery, dict) else 'none'}, "
                f"and this pass reads {run['deliveryId']}"
            )
        if data.get("ruleVersion") != plan_doc["ruleVersion"]:
            raise PlanError(
                f"{path} was measured under rule version {data.get('ruleVersion')}, and the plan he "
                f"approved under {plan_doc['ruleVersion']}"
            )
        if data.get("complete") is not True:
            raise PlanError(f"{path}: the comparison reads not complete, so its answers can still change")
        if not isinstance(data.get("referenceRows"), dict):
            raise PlanError(f"{path} carries no `referenceRows` list")
        for field in held:
            listed = data.get(field)
            if listed is None and field == "manualRows":
                listed = {"total": 0, "offset": data["referenceRows"].get("offset"), "rows": []}
            if not isinstance(listed, dict) or not isinstance(listed.get("rows"), list):
                raise PlanError(f"{path} carries no `{field}` list")
            if totals[field] is None:
                totals[field] = listed.get("total")
            total = totals[field]
            past = isinstance(total, int) and isinstance(listed.get("offset"), int) and listed["offset"] >= total and not listed["rows"]
            if listed.get("total") != total or (not past and listed.get("offset") != held[field]):
                raise PlanError(
                    f"{path} starts its `{field}` at row {listed.get('offset')} of {listed.get('total')}, and "
                    f"the pages before it hold {held[field]} of {total}; fetch the pages again in order"
                )
            for row in listed["rows"]:
                if not isinstance(row, dict) or row.get("kind") != "scopeItem":
                    raise PlanError(f"{path} carries a row that is no scope item's; fetch with kind scopeItem")
                if not isinstance(row.get("open"), bool) or not isinstance(row.get("subject"), str):
                    raise PlanError(f"{path} carries a scope item's row with no `open` answer or no subject")
                if "itemOnCurrentPage" in row and not isinstance(row["itemOnCurrentPage"], bool):
                    raise PlanError(f"{path} carries a scope item's row whose `itemOnCurrentPage` is no true or false")
                if field == "manualRows" and not isinstance(row.get("section"), str):
                    raise PlanError(f"{path} carries a manual row of {row['subject']} that names no section")
                identity = row_identity(row)
                if identity in seen:
                    raise PlanError(
                        f"{path} carries the row of {row['subject']} on {_where(row)} "
                        f"box {row.get('box')} twice; the comparison lists each reference once, so fetch the pages again in order"
                    )
                seen.add(identity)
                rows.append(row)
                held[field] += 1
    total = sum(t or 0 for t in totals.values())
    if any(held[field] != (totals[field] or 0) for field in held):
        raise PlanError(f"the pages under {folder} hold {len(rows)} rows of {total}; fetch the rest")
    if len(seen) != total:
        raise PlanError(f"the pages under {folder} hold {len(seen)} distinct rows of {total}; fetch the pages again in order")
    return rows


def _where(row: dict) -> str:
    """Where a row stands, as a line names it: its section, its sheet, or its old page."""
    if row.get("section"):
        return f"{SECTION_KEY}{row['section']}"
    return row.get("sheetNumber") or _page(row.get("old"))


def manual_files(folder: Path) -> list[str]:
    """The files of the manual the delivery came with, off the first page of a fetch; none where the
    comparison names no manual."""
    pages = sorted(folder.glob("page-*.json")) if folder.is_dir() else []
    data = plan_inventory._read_json(pages[0], "a page of the comparison") if pages else {}
    manual = data.get("manual") if isinstance(data, dict) else None
    files = manual.get("files") if isinstance(manual, dict) else None
    return [f["fileId"] for f in files if isinstance(f, dict) and isinstance(f.get("fileId"), str)] if isinstance(files, list) else []


def _labels(folder: Path, deliveries_path: Path) -> tuple[dict[str, str], dict[str, str]]:
    """Each file's delivery label, off list_files and the delivery list, and each file's filename."""
    files = plan_inventory._read_json(folder / FOLDER / "files.json", "the list_files copy")
    deliveries = plan_inventory._read_json(deliveries_path, "the delivery list")
    rows = deliveries.get("deliveries") if isinstance(deliveries, dict) else None
    files_rows = files.get("files") if isinstance(files, dict) else None
    if not isinstance(rows, list) or not isinstance(files_rows, list):
        raise PlanError("the list_files copy or the delivery list carries no array of rows")
    label_of = {d.get("id"): d.get("label") for d in rows if isinstance(d, dict)}
    labels = {
        f.get("id"): label_of[f.get("deliveryId")]
        for f in files_rows
        if isinstance(f, dict) and f.get("deliveryId") in label_of
    }
    names = {f.get("id"): f.get("filename") for f in files_rows if isinstance(f, dict) and isinstance(f.get("filename"), str)}
    return labels, names


def _unit_key(row: dict) -> str:
    if row.get("section"):
        return f"{SECTION_KEY}{row['section']}"
    if row.get("sheetNumber"):
        return row["sheetNumber"]
    old = row.get("old") or {}
    return f"page {old.get('fileId')} p{old.get('page')}"


def _letters(key: str) -> str:
    if key.startswith(SECTION_KEY):
        return SECTION_LETTERS
    if key.startswith("page "):
        return NO_LETTERS
    found = _LETTERS_RE.match(key)
    return found.group(0).upper() if found else NO_LETTERS


def _state(folder: Path) -> dict:
    path = folder / FOLDER / PLAN_FILE
    if not path.is_file():
        return {"window": WINDOW, "units": [], "retire": []}
    data = plan_inventory._read_json(path, "the recheck plan file")
    if not isinstance(data, dict) or data.get("window") != WINDOW:
        raise PlanError(f"{path} is not a recheck plan file written by this script")
    return data


def _settled(folder: Path) -> tuple[set[str], dict[str, str]]:
    """The recheck's units verified ok, and its units skipped with their skip notes' clauses."""
    return plan_inventory.settled_units(folder / plan_inventory.LEDGER_FILE, WINDOW)


def _reads_spent(clause: str) -> int:
    found = re.search(r"read ([1-9][0-9]*) times", clause)
    return int(found.group(1)) if found else 2


# --------------------------------------------------------------------------- #
# The read plan
# --------------------------------------------------------------------------- #

def _new_page(page: dict) -> str:
    """A new page as a unit line names it; a section's new pages are the range its file prints."""
    if "pageEnd" not in page:
        return f"file {page['fileId']} page {page['page']}"
    if page["pageEnd"] is None:
        return f"file {page['fileId']} from page {page['page']}"
    return f"file {page['fileId']} pages {page['page']}-{page['pageEnd']}"


def _sheet_line(unit: dict) -> str:
    news = unit["new"] or []
    new = " and ".join(_new_page(p) for p in news) if news else "file none"
    old = " and ".join(
        f"file {p['fileId']} page {'none' if p.get('page') is None else p['page']}" + (f" in {p['label']}" if p["label"] else "")
        for p in unit["old"]
    )
    return (
        f"{unit['id']}. {unit['sheet']}, {new}, old {old}, rows {len(unit['rows'])}"
        + (", no new page" if not news else "")
        + f", rows file {FOLDER}/{UNITS_FOLDER}/{unit['id']}.json"
    )


def _retire_line(unit: dict) -> str:
    return f"{unit['id']}. retire, items {len(unit['subjects'])}, items file {FOLDER}/{RETIRE_FOLDER}/{unit['id']}.json"


def _render(folder: Path, sheet_units: list[dict], retire_units: list[dict], tag: str) -> tuple[str, int, list[str]]:
    """The read plan, sheet passes then retire passes, and its pass count and folds."""
    verified, skipped = _settled(folder)
    by_letters: dict[str, list[dict]] = {}
    for unit in sheet_units:
        by_letters.setdefault(unit["letters"], []).append(unit)
    plan = {"passes": [
        {"id": f"{tag}-R{letters}", "name": f"Recheck, sheets {letters}", "discipline": letters,
         "readsFor": "the recheck", "units": units}
        for letters, units in by_letters.items()
    ]}
    runner_passes = plan_inventory._fold_small_parts(plan_inventory._window_parts(plan)) if sheet_units else []
    if retire_units:
        retire_plan = {"passes": [{"id": f"{tag}-{RETIRE_PASS}", "name": "Retire the items removed",
                                   "discipline": RETIRE_PASS, "readsFor": "retiring", "units": retire_units}]}
        runner_passes += [[part] for part in plan_inventory._window_parts(retire_plan)]
    units_by_pass = {
        plan_inventory._host(rp)["id"]: [u["id"] for part in rp for u in part["units"]] for rp in runner_passes
    }
    live = plan_inventory.live_pass_state(WINDOW, units_by_pass, folder)
    lines = [
        f"# Read plan: window {WINDOW}",
        "",
        "Written by scripts/recheck.py off the comparison's rows on disk. Run the script again",
        "rather than editing this file: a unit id already planned keeps its sheet or its items.",
        "",
        f"## Window {WINDOW}",
        "",
    ]
    for rp in runner_passes:
        host = plan_inventory._host(rp)
        folded = [part for part in rp if part is not host]
        units = [u for part in rp for u in part["units"]]
        lines.append(f"### {host['id']}. {host['name']}" + (
            f", with sheets {', '.join(part['pass']['discipline'] for part in folded)}" if folded else ""))
        lines.append("")
        lines.append(f"window: {WINDOW}")
        lines.append(f"reads for: {host['pass']['readsFor']}")
        if folded:
            lines.append(f"folded in: {', '.join(part['id'] for part in folded)}")
        lines.append(f"units: {len(units)}")
        lines.append(f"units verified: {live[host['id']][0]}")
        lines.append(f"summed: {live[host['id']][1]}")
        lines.append("starts after: none")
        lines.append("")
        for unit in units:
            line = _retire_line(unit) if "subjects" in unit else _sheet_line(unit)
            lines.append(line + (" verified" if unit["id"] in verified else " skipped" if unit["id"] in skipped else ""))
        lines.append("")
    lines += [
        "## Deliberately left out",
        "",
        "Nothing. The recheck plans every row the comparison reads as open.",
        "",
        "## Totals",
        "",
        f"sheet units {len(sheet_units)}, rows {sum(len(u['rows']) for u in sheet_units)}, retire units "
        f"{len(retire_units)}, items to retire {sum(len(u['subjects']) for u in retire_units)}, passes {len(runner_passes)}",
    ]
    return "\n".join(lines) + "\n", len(runner_passes), plan_inventory._folds(runner_passes)


def _sheet_units(folder: Path, run: dict, plan_doc: dict, labels: tuple[dict[str, str], dict[str, str]], state: dict) -> tuple[list[dict], dict]:
    """The sheet units off rows-before, with each id plan.json already binds kept."""
    rows = read_rows(folder / FOLDER / ROWS_BEFORE, run, plan_doc)
    labels, filenames = labels
    manual = manual_files(folder / FOLDER / ROWS_BEFORE)
    by_key: dict[str, list[dict]] = {}
    for row in rows:
        if row["open"]:
            by_key.setdefault(_unit_key(row), []).append(row)
    bound = {entry["key"]: entry for entry in state.get("units", [])}
    # Every id ever handed out, so a sheet whose rows changed never takes back an id a report or a
    # ledger line already names.
    spent = set(state.get("spent", [])) | {entry["id"] for entry in state.get("units", [])}
    numbers: dict[str, int] = {}
    for unit_id in spent:
        stem, _dash, number = unit_id.rpartition("-")
        numbers[stem] = max(numbers.get(stem, 0), int(number))
    tag = run["unitTag"]
    units: list[dict] = []
    kept = new = replaced = 0
    for key, key_rows in by_key.items():
        letters = _letters(key)
        stem = f"{tag}-R{letters}"
        contents = {row_identity(row): _contents(row) for row in key_rows}
        held = bound.get(key)
        held_rows = {r["identity"]: r for r in (held or {}).get("rows", [])}
        if held is not None and {i: r["contents"] for i, r in held_rows.items()} == contents:
            unit_id = held["id"]
            number_of = {i: r["n"] for i, r in held_rows.items()}
            kept += 1
        else:
            numbers[stem] = numbers.get(stem, 0) + 1
            unit_id = f"{stem}-{numbers[stem]}"
            number_of = {row_identity(row): n for n, row in enumerate(key_rows, 1)}
            new += 1
            replaced += held is not None
        spent.add(unit_id)
        olds: list[dict] = []
        news: list[dict] = []
        keyed: list[dict] = []
        for row in sorted(key_rows, key=lambda r: number_of[row_identity(r)]):
            old = row.get("old")
            label = None
            # A row naming no single page has no old page, and so no delivery to name.
            if old:
                label = labels.get(old.get("fileId"))
                if label is None and row.get("section"):
                    # A manual filed with no delivery is named by its file, and a deleted one by nothing.
                    label = filenames.get(old.get("fileId"))
                elif label is None:
                    raise PlanError(
                        f"the row of {row['subject']} on {key} cites file {(old or {}).get('fileId')}, which "
                        f"no delivery on the list holds, so its retire reason could name no label"
                    )
            if old and {**old, "label": label} not in olds:
                olds.append({**old, "label": label})
            fresh = ([{"fileId": n["fileId"], "page": n["pageStart"], "pageEnd": n.get("pageEnd")} for n in row.get("newPages") or []]
                     if row.get("section") else [row["new"]] if row.get("new") else [])
            for page in fresh:
                if page not in news:
                    news.append(page)
            identity = row_identity(row)
            keyed.append({"key": f"{unit_id}.{number_of[identity]}", "oldLabel": label, "row": row,
                          "identity": identity, "contents": contents[identity]})
        units.append({"id": unit_id, "sheet": key, "letters": letters, "old": olds, "new": news, "rows": keyed,
                      "manualFiles": manual})
    # Each group's units by number, the ones already bound first, so the order holds on a run again.
    order = {letters: i for i, letters in enumerate(dict.fromkeys(u["letters"] for u in units))}
    units.sort(key=lambda u: (order[u["letters"]], int(u["id"].rpartition("-")[2])))
    return units, {"rows": len(rows), "open": sum(len(r) for r in by_key.values()), "kept": kept, "new": new,
                   "replaced": replaced, "spent": sorted(spent)}


def plan(folder: Path, plan_path: Path, deliveries: Path) -> str:
    run = _run(folder)
    plan_doc = plan_inventory.approved_delivery_plan(plan_path, run)
    state = _state(folder)
    units, counts = _sheet_units(folder, run, plan_doc, _labels(folder, deliveries), state)
    written = 0
    for unit in units:
        written += _write(folder / FOLDER / UNITS_FOLDER / f"{unit['id']}.json", {
            "unit": unit["id"], "sheet": unit["sheet"],
            "delivery": {"id": run["deliveryId"], "label": plan_doc["label"]},
            "old": unit["old"], "new": unit["new"], "rows": unit["rows"], "manualFiles": unit["manualFiles"],
        })
    retire_units = state.get("retire", [])
    state = {"window": WINDOW, "deliveryId": run["deliveryId"], "deliveryPlan": str(plan_path),
             "units": [{"id": u["id"], "key": u["sheet"], "rows": [
                 {"identity": r["identity"], "n": int(r["key"].rpartition(".")[2]), "contents": r["contents"]}
                 for r in u["rows"]]} for u in units],
             "spent": counts["spent"], "retire": retire_units}
    body, passes, folds = _render(folder, units, retire_units, run["unitTag"])
    written += _write(folder / READ_PLAN, body) + _write(folder / FOLDER / PLAN_FILE, state)
    return (
        f"wrote {folder / READ_PLAN} and {folder / FOLDER / PLAN_FILE}: window r, unit tag "
        f"{run['unitTag']} for drawing issue {run['deliveryId']}, rows read {counts['rows']}, open "
        f"{counts['open']}, units {len(units)}, passes {passes}, folds {len(folds)}"
        + (f" ({', '.join(folds)})" if folds else "")
        + f", ids kept {counts['kept']}, ids new {counts['new']}, of them for a sheet whose rows changed "
        f"{counts['replaced']}, retire units {len(retire_units)}; "
        f"{written:,} bytes"
    )


# --------------------------------------------------------------------------- #
# A unit's outcomes
# --------------------------------------------------------------------------- #

def _report_outcomes(report: Path) -> tuple[str, list[dict]]:
    try:
        first = next((line.strip() for line in report.read_text(encoding="utf-8").splitlines() if line.strip()), "")
    except OSError as e:
        raise PlanError(f"no recheck report at {report}: {e}") from None
    header = _HEADER_RE.match(first)
    if header is None:
        raise PlanError(f"{report} does not open with `unit: <unit id>   pass: <pass id>   window: r`")
    try:
        return header.group(1), pass_summary.read_outcomes(report)
    except pass_summary.SummaryError as e:
        raise PlanError(str(e)) from None


def _place(text: str, where: str, removed: bool = False) -> dict:
    """
    A page as an outcome line names it. A removal's note on a page with no sheet number, such as an
    addendum or a value engineering log, is named `page <fileId> p<page>` and cited as that
    document page, since a sheet-region needs a sheet the drawing set carries.
    """
    page = _PAGE_FIELD_RE.match(text)
    if page is None:
        raise PlanError(f"{where}: `{text}` is no `<sheet> <fileId> p<page>`")
    if removed and page.group(1) == DOCUMENT_PAGE:
        return {"sheet": None, "fileId": page.group(2), "pageInPdf": int(page.group(3))}
    if removed and page.group(1).lower() == "unnumbered":
        raise PlanError(
            f"{where}: a removal shown on a page with no sheet number names it `{DOCUMENT_PAGE} <fileId> p<page>`, "
            f"and this one names it as the sheet `{page.group(1)}`, which no retire could cite"
        )
    return {"sheet": page.group(1), "fileId": page.group(2), "pageInPdf": int(page.group(3))}


def _delivery_of_files(folder: Path) -> dict[str, str | None]:
    """Each project file's delivery, off the list_files copy."""
    data = plan_inventory._read_json(folder / FOLDER / "files.json", "the list_files copy")
    rows = data.get("files") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise PlanError(f"{folder / FOLDER / 'files.json'} carries no array of files")
    return {f.get("id"): f.get("deliveryId") for f in rows if isinstance(f, dict) and isinstance(f.get("id"), str)}


def _report_counts(report: Path) -> dict[str, int]:
    """The report's own counts: created, updated, Questions raised and replied, sent and landed."""
    lines = _report_text(report)
    counts = next((_REPORT_COUNTS_RE.match(l) for l in lines if l.startswith("created:")), None)
    sent = next((_REPORT_SENT_RE.match(l) for l in lines if l.startswith("sent:")), None)
    if counts is None or sent is None:
        raise PlanError(
            f"{report} carries no `created: <n>   updated: <n>   questions raised: <n>   questions "
            f"replied: <n>` line or no `sent: <n>   landed: <n>   conflicts:` line"
        )
    return dict(zip(("created", "updated", "raised", "replied", "sent", "landed"),
                    (int(n) for n in (*counts.groups(), *sent.groups()))))


def _hold_question_counts(report: Path, unit: dict, questions: dict, counts: dict[str, int]) -> None:
    """The report's Question counts held to its own lists of ids and rows."""
    raised, replied = questions["raised"], questions["replied"]
    if counts["raised"] != len(raised):
        raise PlanError(
            f"{report} reads questions raised {counts['raised']} and names {len(raised)} on `questions raised ids:`; "
            f"the count is the Questions it names"
        )
    if (counts["replied"] == 0) != (not replied) or counts["replied"] < len(replied):
        raise PlanError(
            f"{report} reads questions replied {counts['replied']} and names {len(replied)} on `questions replied ids:`; "
            f"a reply counted is named, and one named is counted"
        )
    rows = {row["row"]["subject"] for row in unit["rows"]}
    # verify_unit takes each linked Question with at least one row, so a Question cited on no row is
    # named on the raised or replied ids alone, which the runner reads as no mismatch.
    for question, subjects in questions["linked"].items():
        if not subjects:
            raise PlanError(
                f"{report}: Question {question} on `questions linked:` names no row it was cited on; a Question "
                f"cited on no row is named on `questions raised ids:` or `questions replied ids:` alone"
            )
        stray = sorted(subjects - rows)
        if stray:
            raise PlanError(f"{report}: Question {question} on `questions linked:` names {_named(stray)}, which unit carries no row of")


def _shown(what: str, where: str, manual: bool = False) -> dict:
    box = _BOX_RE.match(what)
    if box:
        return {"bboxPts": [float(n) for n in box.groups()[:4]], "words": box.group(5)}
    whole = (_SECTION_SHOWN_RE if manual else _WHOLE_SHEET_RE).match(what)
    if whole:
        return {"bboxPts": None, "words": whole.group(1)}
    other = "`section: <what it says>`" if manual else "`whole sheet: <what it shows>`"
    raise PlanError(f"{where}: `{what[:80]}` is neither `box [x0, y0, x1, y1] <words read>` nor {other}")


def unit_outcomes(report: Path) -> dict:
    """One unit's outcome lines held to its rows or items, each exactly once."""
    unit_id, outcomes = _report_outcomes(report)
    folder = report.resolve().parent.parent
    rows_file = folder / FOLDER / UNITS_FOLDER / f"{unit_id}.json"
    items_file = folder / FOLDER / RETIRE_FOLDER / f"{unit_id}.json"
    if rows_file.is_file():
        unit = plan_inventory._read_json(rows_file, "the unit's rows file")
        wanted = [row["key"] for row in unit["rows"]]
        kind, field = "row", "key"
    elif items_file.is_file():
        unit = plan_inventory._read_json(items_file, "the unit's items file")
        wanted = [item["subject"] for item in unit["items"]]
        kind, field = "item", "subject"
    else:
        raise PlanError(f"unit {unit_id} has no rows file and no items file under {folder / FOLDER}")
    seen: dict[str, dict] = {}
    files: dict[str, str | None] | None = None
    for outcome in outcomes:
        where = f"{report}, {kind} {outcome.get(field)}"
        if outcome["kind"] != kind:
            raise PlanError(f"{report} carries a `{outcome['kind']}:` line, and unit {unit_id} is a {kind} unit")
        if outcome[field] not in wanted:
            raise PlanError(f"{where}: unit {unit_id} carries no such {kind}")
        if outcome[field] in seen:
            raise PlanError(f"{where}: the {kind} has two outcome lines; one {kind} has one outcome")
        if kind == "row":
            if outcome["outcome"] == "not found":
                if outcome["page"] != "none":
                    raise PlanError(f"{where}: a row not found names no page, and this one names {outcome['page']}")
            else:
                section = _SECTION_PLACE_RE.match(outcome["page"])
                if section is None:
                    outcome["place"] = _place(outcome["page"], where, removed=outcome["outcome"] == "removed")
                    if outcome["outcome"] == "removed":
                        # What shows a removal is on the new delivery: a page of an earlier one is
                        # the work as it stood, never the note that it went.
                        if files is None:
                            files = _delivery_of_files(folder)
                        delivery = (unit.get("delivery") or {}).get("id")
                        if files.get(outcome["place"]["fileId"]) != delivery:
                            raise PlanError(
                                f"{where}: the removal is shown on file {outcome['place']['fileId']}, which is "
                                f"no file of the new delivery {delivery}"
                            )
                elif section.group(2) not in unit.get("manualFiles", []):
                    raise PlanError(
                        f"{where}: section {section.group(1)} is named on file {section.group(2)}, which is no "
                        f"file of the manual that came with this delivery"
                    )
                else:
                    outcome["place"] = {"section": section.group(1), "fileId": section.group(2), "pageInPdf": int(section.group(3))}
                outcome["shown"] = _shown(outcome["what"], where, manual=section is not None)
                printed = next((r["row"].get("new") for r in unit["rows"] if r["key"] == outcome["key"]), None)
                if (outcome["outcome"] == "removed" and "sheet" in outcome["place"] and outcome["place"]["sheet"] is None
                        and outcome["shown"]["bboxPts"] is None and printed):
                    # A page with no sheet number is named for the note it carries, on a box, or, for a
                    # sheet the delivery no longer prints, as the drawing index that no longer lists it;
                    # any other removal nothing notes is shown on the sheet that no longer draws the work.
                    raise PlanError(
                        f"{where}: a removal on the whole sheet names the sheet that no longer shows the work, "
                        f"never a page with no sheet number, which only a sheet the delivery no longer prints, "
                        f"shown on a drawing index with no sheet number, is named on"
                    )
        seen[outcome[field]] = outcome
    missing = [key for key in wanted if key not in seen]
    if missing:
        raise PlanError(f"{report} carries no outcome line for {kind} {_named(missing)} of unit {unit_id}")
    questions = _question_fields(report)
    if kind == "item" and asked_lines(report):
        raise PlanError(f"{report} carries an `asked:` line, and unit {unit_id} retires items; only a sheet unit asks")
    asked = _asked(report, unit_id, unit, seen, questions) if kind == "row" else {}
    return {"unit": unit_id, "kind": kind, "file": unit, "outcomes": [seen[key] for key in wanted],
            "asked": asked, "questions": questions}


def _report_text(report: Path) -> list[str]:
    return [line.strip() for line in report.read_text(encoding="utf-8").splitlines()]


def asked_lines(report: Path) -> list[str]:
    """The report's `asked:` lines, each naming the Question about one row read removed with no note."""
    return [line for line in _report_text(report) if line.startswith("asked:")]


def _question_fields(report: Path) -> dict:
    """
    The Questions the report names: the raised and replied ids, and each linked Question with the
    rows its line names. A field runs on over the lines after its label until the next label.
    """
    held: dict[str, list[str]] = {field: [] for field in _QUESTION_FIELDS}
    current = None
    for line in _report_text(report):
        label = _REPORT_LABEL_RE.match(line)
        if label:
            current = label.group(1) if label.group(1) in held else None
            line = line[label.end():].strip()
        if current and line:
            held[current].append(re.sub(r"^[-*]\s+", "", line))
    linked: dict[str, set[str]] = {}
    for line in held["questions linked"]:
        for question in _QUESTION_ID_RE.findall(line):
            linked.setdefault(question, set()).update(_SUBJECT_ID_RE.findall(line))
    return {
        "raised": sorted({q for line in held["questions raised ids"] for q in _QUESTION_ID_RE.findall(line)}),
        "replied": sorted({q for line in held["questions replied ids"] for q in _QUESTION_ID_RE.findall(line)}),
        "linked": linked,
    }


def _asked(report: Path, unit_id: str, unit: dict, seen: dict[str, dict], questions: dict) -> dict[str, dict]:
    """
    Each `asked:` line held to its row: exactly one on every row of a sheet read removed on the whole
    sheet, which says nothing on the new drawings shows the removal, and none on any other row.
    """
    subject_of = {row["key"]: row["row"]["subject"] for row in unit["rows"]}
    asked: dict[str, dict] = {}
    for line in asked_lines(report):
        found = _ASKED_RE.match(line)
        title = None
        if found:
            try:
                title, end = json.JSONDecoder().raw_decode(found.group(4))
            except json.JSONDecodeError:
                title, end = None, 0
            if not isinstance(title, str) or not title.strip() or found.group(4)[end:].strip():
                title = None
        if found is None or title is None:
            raise PlanError(
                f"{report}: `{line[:120]}` is no `asked: <row key> | <question id> | <raised, linked or closed> | "
                f"<the Question's title as a JSON string>` line"
            )
        key, question, how = found.group(1), found.group(2), found.group(3)
        where = f"{report}, row {key}"
        if key not in seen:
            raise PlanError(f"{where}: unit {unit_id} carries no such row to ask about")
        if key in asked:
            raise PlanError(f"{where}: the row has two `asked:` lines; one row's removal is asked about once")
        outcome = seen[key]
        if outcome["outcome"] != "removed":
            raise PlanError(
                f"{where}: an `asked:` line names the Question about a row read removed with no note, "
                f"and this row reads {outcome['outcome']}"
            )
        if "section" in outcome["place"] or outcome["shown"]["bboxPts"] is not None:
            raise PlanError(
                f"{where}: the row reads removed on a box or a manual page, which names what says the "
                f"work was removed, so it carries no `asked:` line"
            )
        subject = subject_of[key]
        if subject not in questions["linked"].get(question, set()):
            raise PlanError(f"{where}: Question {question} is not on the report's `questions linked:` line with {subject}")
        if how == "raised" and question not in questions["raised"]:
            raise PlanError(f"{where}: Question {question} reads raised and is not on the report's `questions raised ids:` line")
        if how == "closed" and question in questions["raised"]:
            raise PlanError(f"{where}: Question {question} reads closed, and this report raised it, so it is open")
        asked[key] = {"question": question, "how": how, "title": title}
    bare = [
        key for key, outcome in seen.items()
        if outcome["outcome"] == "removed" and "section" not in outcome["place"]
        and outcome["shown"]["bboxPts"] is None and key not in asked
    ]
    if bare:
        raise PlanError(
            f"{report}: row {_named(bare)} reads removed on the whole sheet, which says nothing on the new "
            f"drawings shows the removal, and carries no `asked:` line naming the Question to the design team"
        )
    return asked


def _claimed_writes(report: Path) -> list[str]:
    """The writes a report's count lines claim, each named, or a refusal where a line is missing,
    repeated, or out of shape: a second line could say what the first one hides."""
    lines = [line.strip() for line in report.read_text(encoding="utf-8").splitlines()]
    found = []
    for prefix, pattern in (("created:", _REPORT_COUNTS_RE), ("sent:", _REPORT_SENT_RE)):
        held = [line for line in lines if line.startswith(prefix)]
        if len(held) > 1:
            raise PlanError(f"{report} carries {len(held)} `{prefix}` lines; a report has one, so which it wrote is unknown")
        found.append(pattern.match(held[0]) if held else None)
    counts, sent = found
    if counts is None or sent is None:
        raise PlanError(
            f"{report} carries no `created: <n>   updated: <n>   questions raised: <n>   questions "
            f"replied: <n>` line or no `sent: <n>   landed: <n>   conflicts:` line to show it wrote nothing"
        )
    named = zip(("created", "updated", "questions raised", "questions replied", "sent", "landed"),
                (*counts.groups(), sent.group(1), sent.group(2)))
    return [f"{label} {value}" for label, value in named if value != "0"]


def check(report: Path) -> list[str]:
    found = unit_outcomes(report)
    counts: dict[str, int] = {}
    for outcome in found["outcomes"]:
        counts[outcome["outcome"]] = counts.get(outcome["outcome"], 0) + 1
    names = pass_summary.ROW_OUTCOMES if found["kind"] == "row" else pass_summary.ITEM_OUTCOMES
    lines = [f"unit {found['unit']}: {found['kind']}s {len(found['outcomes'])}, "
             + ", ".join(f"{name} {counts.get(name, 0)}" for name in names)
             + (f", asked of the design team {len(found['asked'])}" if found["kind"] == "row" else "")]
    if found["kind"] == "row":
        _claimed_writes(report)
        written = _report_counts(report)
        _hold_question_counts(report, found["file"], found["questions"], written)
        subject_of = {row["key"]: row["row"]["subject"] for row in found["file"]["rows"]}
        sheets: list[dict] = []
        pairs: list[str] = []
        manual: list[dict] = []
        for outcome in found["outcomes"]:
            if outcome["outcome"] not in ("recited", "updated"):
                continue
            place = outcome["place"]
            if "section" in place:
                claim = {"subject": subject_of[outcome["key"]], "specSection": place["section"],
                         "pageInPdf": place["pageInPdf"], "fileId": place["fileId"]}
                if claim not in manual:
                    manual.append(claim)
                continue
            if outcome["place"] not in sheets:
                sheets.append(outcome["place"])
            pair = f"find back: {subject_of[outcome['key']]} on {outcome['page']}"
            if pair not in pairs:
                pairs.append(pair)
        if sheets:
            lines.append(f"verify sheets ({len(sheets)}): {json.dumps(sheets)}")
        elif manual:
            lines.append("verify sheets (0): none; the manual claims below go in a verify_unit call of their own")
        else:
            claimed = _claimed_writes(report)
            questions = found["questions"]
            if questions["raised"] or questions["replied"] or questions["linked"]:
                # The unit's only writes are Questions and their citations on its rows, which a
                # verify_unit call with no sheet finds back by id.
                barred = [claim for claim in claimed if claim.split()[0] in ("created", "updated")]
                if barred:
                    raise PlanError(
                        f"{report}: every row reads removed or not found, which writes only Questions and "
                        f"their citations on rows, and the report reads {', '.join(barred)}; no verify_unit "
                        f"call could find those writes back"
                    )
                # Each Question's citation on a row is a write the report counts.
                cited = sum(len(subjects) for subjects in questions["linked"].values())
                if written["sent"] < cited or written["landed"] < cited or written["landed"] > written["sent"]:
                    raise PlanError(
                        f"{report} reads sent {written['sent']} and landed {written['landed']}, and its "
                        f"`questions linked:` line names {cited} citations of a Question on a row, each a write "
                        f"sent and landed"
                    )
                lines.append("verify sheets (0): none; the Question claims go in a verify_unit call of their own")
            elif claimed:
                raise PlanError(
                    f"{report}: every row reads removed or not found, which write nothing, and the report "
                    f"reads {', '.join(claimed)}; no verify_unit call could find those writes back"
                )
            else:
                lines.append("verify sheets (0): none; the unit wrote nothing, so no verify_unit call")
        if manual:
            lines.append(f"verify manual ({len(manual)}): {json.dumps(manual)}")
        lines.extend(pairs)
    else:
        label = found["file"]["delivery"]["label"]
        lines.extend(
            f"find back: {o['subject']} retired, versionScope {label}"
            for o in found["outcomes"] if o["outcome"] == "retired"
        )
    return lines


# --------------------------------------------------------------------------- #
# The retire step
# --------------------------------------------------------------------------- #

def _sheet_outcomes(folder: Path, sheet_units: list[dict]) -> dict[str, dict]:
    """
    Every sheet unit's row outcomes by row key. A skipped unit's report is never opened: each of
    its rows reads `unresolved`, with the reads its skip note names.
    """
    found: dict[str, dict] = {}
    _verified, skipped = _settled(folder)
    for unit in sheet_units:
        if unit["id"] in skipped:
            for row in unit["rows"]:
                found[row["key"]] = {"kind": "row", "key": row["key"], "outcome": UNRESOLVED, "page": "none",
                                     "name": None, "what": "", "reads": _reads_spent(skipped[unit["id"]])}
            continue
        result = unit_outcomes(folder / plan_inventory.REPORTS_FOLDER / f"{unit['id']}.md")
        for outcome in result["outcomes"]:
            found[outcome["key"]] = dict(outcome, asked=result["asked"].get(outcome["key"]), unit=unit["id"])
    return found


def retire_reason(label: str, olds: list[tuple[str, str | None, bool]]) -> str | None:
    """
    The reason a retire carries, under REASON_MAX: each old sheet on its own where that fits, else
    the sheets named together by the delivery they came in, else only their count, the sources
    naming where the removal shows. Each old sheet is its number, its delivery's label or None,
    and whether the new delivery still prints it. None where even the count runs past.
    """
    def gone(printed: bool, many: bool) -> str:
        return (f"no longer on {'them' if many else 'it'}" if printed else f"which {label} no longer prints")

    head = f"Removed by {label}: "
    each = head + "; ".join(
        f"on {sheet}" + (f" in {old}" if old else "") + (f", no longer on {sheet}" if printed else f", {gone(False, False)}")
        for sheet, old, printed in olds
    )
    if _length(each) <= REASON_MAX:
        return each
    groups: dict[tuple[str | None, bool], list[str]] = {}
    for sheet, old, printed in olds:
        groups.setdefault((old, printed), []).append(sheet)
    together = head + "; ".join(
        f"on {', '.join(sheets)}" + (f" in {old}" if old else "") + f", {gone(printed, len(sheets) > 1)}"
        for (old, printed), sheets in groups.items()
    )
    if _length(together) <= REASON_MAX:
        return together
    labels = list(dict.fromkeys(old for old, _printed in groups if old))
    counted = head + f"on {len(olds)} sheets" + (f" in {' and '.join(labels)}" if labels else "") + "; its sources are the sheets that show the removal"
    return counted if _length(counted) <= REASON_MAX else None


def _selection(folder: Path, run: dict, plan_doc: dict, sheet_units: list[dict]) -> dict:
    """Each item of the open rows, sorted into retired, his to settle, and kept."""
    outcomes = _sheet_outcomes(folder, sheet_units)
    after = read_rows(folder / FOLDER / ROWS_AFTER, run, plan_doc)
    current = {row["subject"] for row in after if not row["open"]}
    # An item cited on any page of the current set, other than by the citation index, whatever
    # each row's new page: the work moved to another sheet. A row with no such answer is unknown,
    # so for it only `open` counts.
    on_set = {row["subject"] for row in after if row.get("itemOnCurrentPage") is True}
    unanswered = sum(1 for row in after if "itemOnCurrentPage" not in row)
    items: dict[str, list[tuple[dict, dict, dict]]] = {}
    for unit in sheet_units:
        for row in unit["rows"]:
            items.setdefault(row["row"]["subject"], []).append((unit, row, outcomes[row["key"]]))
    retire: list[dict] = []
    his: dict[str, str] = {}
    kept: dict[str, str] = {}
    # Each item with a row read removed with no note, and the titles of the Questions about it.
    asked: dict[str, list[str]] = {}
    for subject, rows in items.items():
        read = [outcome["outcome"] for _unit, _row, outcome in rows]
        # A row on a sheet the recheck could not confirm holds the item back before anything else:
        # nothing that depends on that sheet is retired.
        if UNRESOLVED in read:
            his[subject] = "a row on a sheet the recheck could not confirm"
            continue
        # A row the new drawings drop with nothing on them saying so is asked of the design team,
        # and its item stays on his list until he retires it: the plan he approved retires only the
        # removals the new drawings show.
        titles = list(dict.fromkeys(o["asked"]["title"] for _unit, _row, o in rows if o.get("asked")))
        if titles:
            asked[subject] = titles
            continue
        if "not found" in read:
            his[subject] = "a row not found"
            continue
        if any(o != "removed" for o in read):
            continue
        if subject in current:
            kept[subject] = "cited on a current page"
            continue
        if subject in on_set:
            kept[subject] = "cited on another page of the current set"
            continue
        sources: list[dict] = []
        olds: list[tuple[str, str | None, bool]] = []
        for unit, row, outcome in rows:
            place, shown = outcome["place"], outcome["shown"]
            if "section" in place:
                source = {"kind": "spec-section", "specSection": place["section"], "fileId": place["fileId"],
                          "pageInPdf": place["pageInPdf"]}
            elif place["sheet"] is None:
                # A page with no sheet number, such as an addendum's: cited as that page of its file.
                source = {"kind": "document-page", "fileId": place["fileId"], "pageInPdf": place["pageInPdf"]}
            else:
                source = {"kind": "sheet-region" if shown["bboxPts"] else "sheet", **place}
            if shown["bboxPts"]:
                source.update({"bboxPts": shown["bboxPts"], "frame": "page-points"})
            if source not in sources:
                sources.append(source)
            old = (row["row"].get("sheetNumber") or unit["sheet"], row["oldLabel"], bool(row["row"].get("new")))
            if old not in olds:
                olds.append(old)
        if len(sources) > SOURCES_PER_RETIRE:
            his[subject] = f"its removal shows on {len(sources)} sheets, more than one retire carries"
            continue
        reason = retire_reason(plan_doc["label"], olds)
        if _length(plan_doc["approvedWords"]) > REASON_MAX or reason is None:
            his[subject] = f"its retire's basis or reason runs past the {REASON_MAX:,} characters a retire carries"
            continue
        retire.append({
            "subject": subject,
            "name": rows[0][2]["name"],
            "basis": plan_doc["approvedWords"],
            "reason": reason,
            "sources": sources,
            "rows": [row["key"] for _unit, row, _outcome in rows],
            "oldPages": [row["row"]["old"] for _unit, row, _outcome in rows if row["row"].get("old")],
        })
    return {"retire": retire, "his": his, "kept": kept, "asked": asked, "items": items, "outcomes": outcomes, "after": after,
            "keptOnSet": sum(1 for why in kept.values() if why == "cited on another page of the current set"),
            "unanswered": unanswered}


def _sheet_units_from_disk(folder: Path, state: dict) -> list[dict]:
    units = []
    for entry in state.get("units", []):
        unit = plan_inventory._read_json(folder / FOLDER / UNITS_FOLDER / f"{entry['id']}.json", "a unit's rows file")
        units.append({"id": entry["id"], "sheet": unit["sheet"], "letters": _letters(unit["sheet"]),
                      "old": unit["old"], "new": unit["new"], "rows": unit["rows"],
                      "manualFiles": unit.get("manualFiles", [])})
    return units


def retire(folder: Path, plan_path: Path) -> str:
    run = _run(folder)
    plan_doc = plan_inventory.approved_delivery_plan(plan_path, run)
    state = _state(folder)
    sheet_units = _sheet_units_from_disk(folder, state)
    if not sheet_units:
        return f"nothing to retire: the recheck of {run['deliveryId']} planned no sheet unit, since no row read open"
    verified, skipped = _settled(folder)
    waiting = [u["id"] for u in sheet_units if u["id"] not in verified and u["id"] not in skipped]
    if waiting:
        raise PlanError(
            f"sheet units {_named(waiting)} carry no `verified r` line reading ok and are not skipped; "
            f"the retire step reads what every sheet unit found"
        )
    chosen = _selection(folder, run, plan_doc, sheet_units)
    by_subject = {item["subject"]: item for item in chosen["retire"]}
    tag = run["unitTag"]
    units: list[dict] = []
    bound: set[str] = set()
    for entry in state.get("retire", []):
        subjects = [s for s in entry["subjects"] if s in by_subject]
        if subjects:
            units.append({"id": entry["id"], "subjects": subjects})
            bound.update(subjects)
    number = max((int(entry["id"].rpartition("-")[2]) for entry in state.get("retire", [])), default=0)
    left = [item["subject"] for item in chosen["retire"] if item["subject"] not in bound]
    for start in range(0, len(left), ITEMS_PER_RETIRE_UNIT):
        number += 1
        units.append({"id": f"{tag}-{RETIRE_PASS}-{number}", "subjects": left[start:start + ITEMS_PER_RETIRE_UNIT]})
    written = 0
    for unit in units:
        written += _write(folder / FOLDER / RETIRE_FOLDER / f"{unit['id']}.json", {
            "unit": unit["id"], "delivery": {"id": run["deliveryId"], "label": plan_doc["label"]},
            "items": [by_subject[s] for s in unit["subjects"]],
        })
    state["retire"] = units
    body, passes, _folds = _render(folder, sheet_units, units, tag)
    written += _write(folder / READ_PLAN, body) + _write(folder / FOLDER / PLAN_FILE, state)
    return (
        f"wrote {folder / READ_PLAN} and {folder / FOLDER / PLAN_FILE}: window r, items to retire "
        f"{len(chosen['retire'])} in {len(units)} units, items his to settle {len(chosen['his'])}, items "
        f"held on a Question to the design team {len(chosen['asked'])}, items "
        f"kept on a current page {len(chosen['kept'])}, of them cited on another page of the current set "
        f"{chosen['keptOnSet']}, passes {passes}"
        + (f"; rows-after rows with no itemOnCurrentPage answer {chosen['unanswered']}, each kept off "
           f"the retire only by `open: false`" if chosen["unanswered"] else "")
        + f"; {written:,} bytes"
    )


# --------------------------------------------------------------------------- #
# The report
# --------------------------------------------------------------------------- #

def _package_names(folder: Path) -> dict[str | None, str]:
    data = plan_inventory._read_json(folder / FOLDER / "packages.json", "the packages copy")
    packages = data.get("packages") if isinstance(data, dict) else None
    if not isinstance(packages, list):
        raise PlanError(f"{folder / FOLDER / 'packages.json'} carries no `packages` array")
    names: dict[str | None, list[str]] = {}
    for package in packages:
        if isinstance(package, dict) and package.get("tradeCode"):
            names.setdefault(package["tradeCode"], []).append(package.get("name") or package["tradeCode"])
    out: dict[str | None, str] = {code: " and ".join(n) for code, n in names.items()}
    out[None] = "No Package"
    return out


def carry_of(plan_doc: dict) -> dict:
    """
    Whether the carry ran, and what it wrote and found there on scope items with where that figure
    comes from, off the plan's `carried:` line. A line split by kind gives the last call's two
    figures; a line a sizer wrote before that split gives the boxes the carry wrote on scope items
    over every call where its last call found none already there, and no figure otherwise, so the
    rows alone count what was carried.
    """
    carried = plan_doc["carried"]
    if plan_doc.get("carry") == "left out" or carried is None or carried.startswith("none"):
        return {"ran": False, "figure": None, "from": None}
    last = _LAST_CALL_RE.search(carried)
    if last:
        return {"ran": True, "figure": int(last.group(1)) + int(last.group(2)), "from": "last call"}
    old = _OLD_CARRIED_RE.match(carried)
    if old is None:
        raise PlanError(
            f"{plan_doc['path']}: its `carried:` line is in neither shape the delivery sizer writes, "
            f"so what the carry wrote on scope items cannot be read off it"
        )
    if int(old.group(2)) == 0:
        return {"ran": True, "figure": int(old.group(1)), "from": "every call"}
    return {"ran": True, "figure": None, "from": "rows"}


CATEGORIES = (
    ("carried", "carried forward"),
    ("pass", "re-cited by the pass"),
    ("recited", "re-cited by the recheck"),
    ("updated", "rows changed"),
    ("removed", "rows removed"),
    ("left", "rows left for you"),
    ("unresolved", "rows on a sheet the recheck could not confirm"),
    ("asked", "rows read removed with no note, asked of the design team"),
    ("kept", "rows read removed, the item kept on a current page"),
    ("held", "rows read removed, the item on your list"),
    ("refused", "rows read removed, the retire refused"),
    ("unconfirmed", "rows read removed, the retire not confirmed"),
)


def report_lines(folder: Path, plan_path: Path) -> list[str]:
    run = _run(folder)
    plan_doc = plan_inventory.approved_delivery_plan(plan_path, run)
    state = _state(folder)
    before = read_rows(folder / FOLDER / ROWS_BEFORE, run, plan_doc)
    sheet_units = _sheet_units_from_disk(folder, state)
    names = _package_names(folder)
    chosen = _selection(folder, run, plan_doc, sheet_units) if sheet_units else {
        "items": {}, "outcomes": {}, "his": {}, "kept": {}, "asked": {}, "after": [], "retire": []}
    retired: dict[str, str] = {}
    refused: dict[str, str] = {}
    # A retire unit whose two reads both failed their check is skipped: its report is never read,
    # and none of its items counts as retired, since the record may or may not hold the retire.
    unconfirmed: set[str] = set()
    _verified, skipped = _settled(folder)
    for unit in state.get("retire", []):
        if unit["id"] in skipped:
            unconfirmed.update(unit["subjects"])
            continue
        result = unit_outcomes(folder / plan_inventory.REPORTS_FOLDER / f"{unit['id']}.md")
        for outcome in result["outcomes"]:
            {"retired": retired, "refused": refused, "kept": chosen["kept"]}[outcome["outcome"]][outcome["subject"]] = outcome["what"]
    unplanned = [item["subject"] for item in chosen["retire"]
                 if item["subject"] not in retired and item["subject"] not in refused and item["subject"] not in chosen["kept"]
                 and item["subject"] not in unconfirmed]
    if unplanned:
        raise PlanError(f"items {_named(unplanned)} were chosen to retire and no retire unit's report names them; run the retire passes first")

    carry = carry_of(plan_doc)

    def category(row: dict, outcome: dict | None) -> str:
        if not row["open"]:
            # A row that read the same is carried forward only where a carry ran; with none, the
            # pass cited the item on its new page.
            return "carried" if row["answer"] == "same" and carry["ran"] else "pass"
        found = outcome["outcome"]
        if found in ("recited", "updated"):
            return found
        if found == "not found":
            return "left"
        if found == UNRESOLVED:
            return "unresolved"
        if outcome.get("asked"):
            return "asked"
        subject = row["subject"]
        if subject in unconfirmed:
            return "unconfirmed"
        if subject in retired:
            return "removed"
        if subject in refused:
            return "refused"
        # A row read removed with a note whose item another row's Question holds on his list.
        if subject in chosen["his"] or subject in chosen["asked"]:
            return "held"
        return "kept"

    # The rows on disk in each unit file are copies of rows-before's open rows, matched by identity
    # and held to read the same.
    open_keys = {row_identity(k["row"]): (k, u) for u in sheet_units for k in u["rows"]}
    by_package: dict[str | None, dict[str, int]] = {}
    over: dict[str, int] = {key: 0 for key, _ in CATEGORIES}
    named: list[str] = []
    asked_named: list[str] = []
    # Each item's Questions about its removal, by id, with the unit that asked and the title.
    asked_by_item: dict[str, dict[str, tuple[str, str, str]]] = {}
    name_of: dict[str, str] = {}
    still_open: list[str] = []
    # A manual row's key adds its section; a sheet row's reads as it did before the manual rows.
    def open_key(r: dict) -> tuple:
        return (r["subject"], json.dumps(r.get("new")), json.dumps(r.get("box"))) + ((r["section"],) if r.get("section") else ())

    after_open = {open_key(r) for r in chosen["after"] if r["open"]}
    packages_of: dict[str, set] = {}
    for row in before:
        outcome = None
        keyed = None
        if row["open"]:
            match = open_keys.get(row_identity(row))
            if match is None or _contents(match[0]["row"]) != _contents(row):
                raise PlanError(
                    f"an open row of {row['subject']} in rows-before sits in no unit's rows file, or reads "
                    f"otherwise than its unit's copy; plan the recheck again"
                )
            keyed, unit = match
            outcome = chosen["outcomes"][keyed["key"]]
        cat = category(row, outcome)
        over[cat] += 1
        packages = row.get("packages") or [None]
        packages_of.setdefault(row["subject"], set()).update(packages)
        for package in packages:
            by_package.setdefault(package, {key: 0 for key, _ in CATEGORIES})[cat] += 1
        if outcome is None:
            continue
        where = f"on {row.get('sheetNumber') or unit['sheet']}" + (f" in {keyed['oldLabel']}" if keyed["oldLabel"] else "")
        name = json.dumps(outcome["name"])
        in_packages = ", ".join(names.get(p, p) for p in packages)
        on = row.get("sheetNumber") or unit["sheet"]
        if cat == "unresolved":
            # The skipped sheet's rows carry no name off a report: the item is named by its
            # subject, which the closing report turns into its name.
            times = "twice" if outcome["reads"] == 2 else f"{outcome['reads']} times"
            named.append(
                f"not confirmed: {row['subject']} {where}: I read {unit['sheet']} {times} and could not confirm "
                f"what I found, so I retired nothing on it; {in_packages}"
            )
        elif cat == "unconfirmed":
            named.append(
                f"retire not confirmed: {name} {where}: read removed; I could not confirm the retire, so "
                f"check whether it is retired; {in_packages}"
            )
        elif cat == "asked":
            ask = outcome["asked"]
            shows = f"the new {on} no longer shows it" if row.get("new") else f"{plan_doc['label']} no longer prints {on}"
            done = {
                "raised": f"I raised the Question {json.dumps(ask['title'])} to ask the design team to confirm the removal.",
                "linked": f"I put it on the Question {json.dumps(ask['title'])}, already on the project.",
                "closed": (f"I put it on the Question {json.dumps(ask['title'])}, already on the project and closed; "
                           f"check whether its answer settles the item."),
            }[ask["how"]]
            asked_named.append(
                f"asked: {name} {where}: {shows} and nothing on the new drawings says it was removed. {done} "
                f"The item stays on the list; retire it on the site or tell me to once the design team answers; {in_packages}"
            )
            asked_by_item.setdefault(row["subject"], {}).setdefault(ask["question"], (outcome["unit"], ask["title"], ask["how"]))
            name_of[row["subject"]] = name
        elif cat == "removed":
            gone = f"no longer on {on}" if row.get("new") else f"which {plan_doc['label']} no longer prints"
            named.append(f"removed: {name} {where}, {gone}, shown on {outcome['page']}; {in_packages}")
        elif cat == "left":
            carried_as = MANUAL_ANSWER_WORDS.get(row.get("answer"), "") if row.get("section") else ""
            named.append(f"left for you: {name} {where}: {outcome['what']}; " + (f"{carried_as}; " if carried_as else "") + in_packages)
        elif cat == "kept":
            named.append(f"read removed, kept on a current page: {name} {where}; {in_packages}")
        elif cat == "held":
            named.append(f"read removed, held with the item on your list: {name} {where}; {in_packages}")
        elif cat == "refused":
            named.append(f"read removed, not retired: {name} {where}: {refused[row['subject']]}; {in_packages}")
        elif (cat in ("recited", "updated") and row.get("new") and outcome["place"]["fileId"] == row["new"]["fileId"]
              and outcome["place"]["pageInPdf"] == row["new"]["page"]
              and open_key(row) in after_open):
            still_open.append(f"re-cited on its new page and still open: {name} {where}")
    open_count = sum(1 for r in before if r["open"])
    answered = sum(over[key] for key, _ in CATEGORIES if key not in ("carried", "pass"))
    if answered != open_count:
        raise PlanError(f"the recheck sorted {answered} rows of the {open_count} open in rows-before; the partition does not add up")
    left_lines = sum(1 for o in chosen["outcomes"].values() if o["outcome"] == "not found")
    if over["left"] != left_lines:
        raise PlanError(f"the report lists {over['left']} rows left for you and the units read {left_lines} rows not found")

    phase = "phase: recheck complete " + " ".join(f"{key} {over[key]}" for key, _ in CATEGORIES)
    lines = [phase, f"recheck of {plan_doc['label']}: rows on the replaced pages {len(before)}, open when the recheck began {open_count}, in {len(sheet_units)} sheets"]
    figure = carry["figure"]
    same = "" if figure is None else ("equal" if figure == over["carried"] else f"differ by {abs(figure - over['carried'])}")
    if not carry["ran"]:
        lines.append(f"carried forward {over['carried']}; the carry was left out of the plan or carried nothing")
    elif carry["from"] == "last call":
        lines.append(f"carried forward {over['carried']}, against {figure} the carry wrote and found there on scope items: {same}")
    elif carry["from"] == "every call":
        lines.append(
            f"carried forward {over['carried']}, against {figure} the carry wrote on scope items over every call, "
            f"off a carried line that splits no last call by kind, whose last call found none already there: {same}"
        )
    else:
        lines.append(
            f"carried forward {over['carried']}, counted off the rows alone: the plan's carried line splits "
            f"neither its last call nor what it found already there by kind"
        )
    for package, counts in by_package.items():
        lines.append(
            f"package {names.get(package, package)} ({package or 'none'}): "
            + ", ".join(f"{label} {counts[key]}" for key, label in CATEGORIES if counts[key] or key in dict(CATEGORIES[:6]))
        )
    shared = sum(1 for packages in packages_of.values() if len(packages) > 1)
    lines.append(
        f"an item on two or more packages counts in each package: {shared} "
        + ("item does" if shared == 1 else "items do")
    )
    lines.append("over the project, each row once: " + ", ".join(f"{label} {over[key]}" for key, label in CATEGORIES))
    lines.extend(named)
    lines.extend(asked_named)
    # The pass each unit last ran in. The units of one pass run one after another, so a later one's
    # read of the Questions just before it asks finds an earlier one's: two Questions on one item from
    # one pass are two changes. Passes run at the same time, so two units of two passes can each
    # raise a Question about one change before either sees the other's.
    pass_of: dict[str, str] = {}
    for line in plan_inventory.ledger_whole_lines(folder / plan_inventory.LEDGER_FILE):
        dispatched = _DISPATCH_R_RE.match(line.strip())
        if dispatched:
            pass_of[dispatched.group(2)] = dispatched.group(1)
    for subject, questions in asked_by_item.items():
        raised = [(unit, title) for unit, title, how in questions.values() if how == "raised"]
        if len({pass_of.get(unit, unit) for unit, _title in raised}) > 1:
            titles = " and ".join(json.dumps(title) for _unit, title in raised)
            lines.append(f"may be the same Question twice: {titles}, both on {name_of[subject]}")
    lines.extend(still_open)
    return lines


def _print_capped(lines: list[str], start: int, command: str) -> list[str]:
    out: list[str] = []
    size = 0
    for index in range(start, len(lines)):
        if size + len(lines[index]) + 1 > PRINT_CAP - 400 and out:
            out.append(f"not printed: from line {index + 1}; the rest: {command} --start {index}")
            return out
        out.append(lines[index])
        size += len(lines[index]) + 1
    out.append(f"every line printed, {len(out)} in this call")
    return out


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Plan, check, retire and report the recheck of a new delivery.")
    modes = parser.add_subparsers(dest="mode", required=True)
    p = modes.add_parser("plan", help="plan one unit per sheet over the open rows")
    p.add_argument("--run", type=Path, required=True, help="the run folder")
    p.add_argument("--delivery-plan", type=Path, required=True, help="the delivery's plan file he approved")
    p.add_argument("--deliveries", type=Path, required=True, help="the delivery list on disk, deliveries.json")
    r = modes.add_parser("retire", help="choose the items to retire once every sheet unit is verified")
    r.add_argument("--run", type=Path, required=True, help="the run folder")
    r.add_argument("--delivery-plan", type=Path, required=True, help="the delivery's plan file he approved")
    c = modes.add_parser("check", help="one unit's outcome lines against its rows or items")
    c.add_argument("--report", type=Path, required=True, help="the unit's report, <run folder>/reports/<unit id>.md")
    o = modes.add_parser("report", help="the recheck by package")
    o.add_argument("--run", type=Path, required=True, help="the run folder")
    o.add_argument("--delivery-plan", type=Path, required=True, help="the delivery's plan file he approved")
    o.add_argument("--start", type=int, default=0, help="how many lines an earlier call already printed")
    args = parser.parse_args(argv)
    try:
        if args.mode == "plan":
            lines = [plan(args.run, args.delivery_plan, args.deliveries)]
        elif args.mode == "retire":
            lines = [retire(args.run, args.delivery_plan)]
        elif args.mode == "check":
            lines = check(args.report)
        else:
            command = (
                f"sh '{(Path(__file__).resolve().parent / 'run.sh').as_posix()}' recheck.py report --run '{args.run}' "
                f"--delivery-plan '{args.delivery_plan}'"
            )
            lines = _print_capped(report_lines(args.run, args.delivery_plan), args.start, command)
    except PlanError as e:
        print(f"recheck: {e}", file=sys.stderr)
        return 1
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
