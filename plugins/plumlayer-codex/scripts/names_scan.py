"""
names_scan.py: check that a scope run's lists of new item names are whole, then find the names two
units wrote alike.

Each pass runner writes, for every unit it verifies, one line per subject the unit's `verify_unit`
answer lists under the unit's prefix, into the pass's names file, `<run folder>/names/<pass id>.txt`:

    <unit id>\t<subject>\t<name>

and, for a unit whose prefix holds no subject on the record, one line `<unit id>\tnone`. The
names come from the record's answer, never from a reader's report. A line may be written twice; a
subject counts once, its last line's name standing.

The scan reads the names off every file in the names folder, whichever pass wrote them, since a
replan can move a unit to another pass after it was verified.

Usage:

    sh run.sh names_scan.py pass <ledger> <window> <pass id> --plan <read-plan> --names-dir <dir>
    sh run.sh names_scan.py boundary <ledger> <window> --names-dir <dir>
    sh run.sh names_scan.py headings --run '<run folder>' --review '<unit id>' <<'EOF'
    heading: <each heading of the rows the review harvested>
    EOF

pass: every unit of the pass's plan block whose latest `verified` line in the window reads
`result ok` must have at least as many distinct subjects on the names files as that line's
`items`. Where one has fewer, the scan refuses (exit 2) and names each unit and its two counts.
Otherwise it prints, ready to append, one `deviation` line for each unit of the pass whose names
outnumber its `items`, since another read numbered a row under its prefix (see below), and a
`note` line for each unit of the pass holding a name alike with another unit of the pass that no
overlap note on the ledger joins it to yet:

    note <window> <pass> - overlap <name> in <unit> and <unit>

boundary: the same check over every unit of the window verified ok, and every unit of the window
dispatched whose latest read did not verify ok (a mismatch, or no `verified` line) must have at
least one line, its names off the record or its `none` line, since its rows stay on the record
whatever its check found. A unit verified ok whose names are fewer than its `items` after the
boundary wrote them off the record (its `names of <unit> written from the record at the
boundary` note is on the ledger) is not short: the record holds what it holds, and writing the
names again changes nothing. That note stands only while no later `dispatch` or `verified` line
reads the unit: a later read is held to its names again. Where any is short, the scan refuses (exit 2) and names each unit
with its pass, grouped by pass. Otherwise it prints one `deviation` line for each unit verified ok
whose names on the record do not add up to its `items`, then a `note` line for each unit of the
window holding a name alike with another unit that no overlap note on the ledger joins it to yet,
whichever pass each unit ran or was verified in, so a unit a replan moved is compared with every
other:

    note <window> boundary - overlap <name> in <unit> and <unit>

and last, always:

    note <window> boundary - overlap scan read <n> new item names, every unit of <u> in <p> passes

A unit whose names do not add up to its `items` is never left out of the scan: every name on the
names files under its prefix is compared. Its `deviation` line goes under the unit's own pass and
id, so the closing report names the unit by its sheet or package in its detail part, never as
work not read, and only once a run, whichever scan finds it first:

    note <window> <pass> <unit> deviation <n> names on file under its numbering, where it counted <m> items; all <n> were compared in the check for the same work written twice

with `1 name` and `it was compared`, or `no names` and `there was none to compare`, where the
names number one or none, and `1 item` or `no items` where the `items` do.

Two names are alike when they read the same in lower case with every run of characters other
than letters and digits taken as one space, once each trailing place phrase is taken off: a level,
floor or story with its number or letter ("Level 2", "second floor", "Levels 3 to 5", "basement"),
or a wing or side by its direction ("east wing", "north side"). A reader names work for how it
reads across the job, so two rows apart by their level or side alone are named to the estimator
as the same work twice. A name that is only a place keeps its words.

headings: for a package review, the rows named for a heading of the package, for the package or
for a section on it. It reads the review's package off `plan/window-3.json` (a second review
reads its first review's), its name and the sections it lists off `plan/packages.json`, each
section's title off `plan/spec-sections.json`, and every row's name off the names files. A row is
a candidate where its name, in lower case with a final s taken off each word, reads as a heading
given on stdin, as the package's name or as a section title on the package. A name that only ends
with a heading ("Prefabricated balconies" under "Balconies") is a kind under it and no
candidate. The name is
compared as written and once its trailing place is taken off as two names alike are compared,
and then a trailing ` at`, ` in` or ` on` and the words after it ("Floor tile at corridors" reads
as "floor tile"). It prints, and writes to `<run folder>/reports/<unit id>-heading-rows.txt`:

    headings given: <n>
    candidate <k>: <subject> | <name> | heading <h>      or `| package name`, `| section <code> title`

or `none` after the first line where no row is a candidate. A match makes a candidate and is
never evidence that the row is too wide. Names are the names rows were created with: a row
renamed since, or one not on the names files, is no candidate.

Exit codes: 0 the check passed and the lines are printed; 1 a named failure (a file missing or a
line in no shape); 2 the names are not whole, the refusal on stderr naming the units.

Grounding role: reads files and compares strings, and `headings` writes its list in the run
folder. It reads no record; the counts it holds the names to are the ones the runner verified
against the record.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Units one refusal names, so a run with many lists missing names a batch the runner can write.
NAMED_AT_MOST = 20
# An overlap note's clause, as this scan writes it: the name, then the two units.
_NOTED_RE = re.compile(r"^overlap (.+) in (\S+) and (\S+)$")
# The boundary runner's note that it wrote a unit's names off the record.
_FETCHED_RE = re.compile(r"^deviation names of (\S+) written from the record at the boundary$")
# This scan's note on a unit whose names do not add up to its `items`, after `deviation`.
_UNCOUNTED_RE = re.compile(
    r"^deviation (?:[0-9]+|no) names? on file under its numbering, where it counted (?:[0-9]+|no) items?; "
    r"(?:all [0-9]+ were compared|it was compared|there was none to compare) in the check for the same work written twice$"
)


class ScanError(Exception):
    pass


class NotWhole(Exception):
    pass


def normal(name: str) -> str:
    return re.sub(r"[^0-9a-z]+", " ", name.lower()).strip()


# A place phrase at the end of a name, read on its normal form: an optional `at`, `on`, `in` or
# `the`, then a level, floor or story with what names it and an optional second one it runs to, an
# ordinal floor, a level word alone, or a wing or side by its direction.
_ORDINAL = r"(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|ground|top|[0-9]+(?:st|nd|rd|th))"
# What names a level: a number, a letter and a number either way round, one letter, or a word a
# set uses for one ("Level P1", "Level B", "Level ground"), never an ordinary word such as "drains".
_LEVEL_NAME = r"(?:[0-9]+[a-z]?|[a-z][0-9]+|[a-z]|ground|basement|lobby|main|upper|lower|roof)"
_LEVEL_WORD = r"(?:levels?|floors?|stor(?:y|ey|ies|eys))"
_LEVEL = _LEVEL_WORD + r" " + _LEVEL_NAME + r"(?: (?:to|through|thru|and) (?:" + _LEVEL_WORD + r" )?" + _LEVEL_NAME + r")?"
_DIRECTION = r"(?:north|south|east|west|northeast|northwest|southeast|southwest)"
_TRAILING_PLACE_RE = re.compile(
    r"(?:^| )(?:(?:at|on|in) )?(?:the )?(?:"
    + _LEVEL
    + r"|" + _ORDINAL + r" (?:floor|level|story|storey)"
    + r"|basement|cellar"
    + r"|" + _DIRECTION + r" (?:wing|side)"
    + r")$"
)


def alike_key(name: str) -> str:
    """
    What two names are compared on: the normal form with each trailing place phrase taken off, so
    "Domestic water piping, Level 2" and "Domestic water piping - east wing" read alike. A name
    the phrases would leave empty keeps its normal form.
    """
    key = normal(name)
    while True:
        stripped = _TRAILING_PLACE_RE.sub("", key).strip()
        if not stripped or stripped == key:
            return key
        key = stripped


# A place phrase `headings` also takes off a row's name: ` at`, ` in` or ` on` and the words after it,
# so "Floor tile at corridors" reads as "floor tile". It never opens the name.
_TRAILING_PREPOSITION_RE = re.compile(r" (?:at|in|on) .+$")


def heading_key(text: str) -> str:
    """A name or a heading in its normal form with a final s taken off each word, so a heading in
    the plural and a row's name in the singular read alike."""
    return " ".join(word[:-1] if len(word) > 1 and word.endswith("s") else word for word in normal(text).split())


def name_keys(name: str) -> list[str]:
    """
    What `headings` compares a row's name on: its heading key, and the same once each trailing
    place phrase is taken off as `alike_key` takes it, and then a trailing ` at`, ` in` or ` on`
    and the words after it.
    """
    keys = [heading_key(name)]
    placeless = _TRAILING_PREPOSITION_RE.sub("", alike_key(name)).strip()
    if placeless:
        keys.append(heading_key(placeless))
    return list(dict.fromkeys(key for key in keys if key))


def _subject_order(subject: str) -> tuple:
    """A subject sorted by its unit, then by each number in it as a number."""
    return tuple((0, int(part)) if part.isdigit() else (1, part) for part in re.split(r"([0-9]+)", subject))


def package_names(run: Path, review: str) -> tuple[str | None, list[tuple[str, str]]]:
    """
    The review's package name and each section it lists with its title, off `plan/window-3.json`,
    `plan/packages.json` and `plan/spec-sections.json`, as `manual_notes.py` reads them. A second
    review reads its first review's package.
    """
    import json

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import manual_parts  # noqa: E402
    import plan_inventory  # noqa: E402

    if review.endswith(plan_inventory.SECOND_REVIEW_SUFFIX):
        review = review[: -len(plan_inventory.SECOND_REVIEW_SUFFIX)]
    plan_path = run / "plan" / "window-3.json"
    try:
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ScanError(f"no window 3 plan file to read at {plan_path}: {e}") from e
    chains = plan.get("chains") if isinstance(plan, dict) else None
    if not isinstance(chains, list):
        raise ScanError(f"the window 3 plan at {plan_path} holds no list of chains")
    chain = next((c for c in chains if isinstance(c, dict) and c.get("review") == review), None)
    if chain is None:
        raise ScanError(f"the window 3 plan carries no chain for {review}")
    name = chain.get("name") if isinstance(chain.get("name"), str) else None
    codes: list[str] = []
    try:
        packages = json.loads((run / "plan" / "packages.json").read_text(encoding="utf-8"))
        rows = packages.get("packages", []) if isinstance(packages, dict) else packages
        package = next((row for row in rows if isinstance(row, dict) and row.get("id") == chain.get("packageId")), None)
        if package is not None:
            name = package.get("name") if isinstance(package.get("name"), str) else name
            codes = manual_parts.section_codes(package)
    except (OSError, ValueError, AttributeError, TypeError, manual_parts.SectionError):
        pass
    try:
        listed = json.loads((run / "plan" / "spec-sections.json").read_text(encoding="utf-8"))
        titles = {row["csi"]: row.get("title") for row in listed.get("sections", []) if isinstance(row, dict)}
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        titles = {}
    sections = [(code, titles[code]) for code in codes if isinstance(titles.get(code), str) and titles[code].strip()]
    return name, sections


def heading_candidates(names: dict[str, dict], headings: list[str], package: str | None,
                       sections: list[tuple[str, str]]) -> list[tuple[str, str, str]]:
    """
    Each row on the names files whose name reads as one of `headings`, as the package's name or as
    a section title on the package, as `(subject, name, why)`, `why` being `heading <h>`, `package
    name` or `section <code> title`. A name that only ends with a heading is no candidate.
    """
    wanted = [(heading_key(h), h) for h in headings if heading_key(h)]
    package_key = heading_key(package) if package else ""
    section_keys = [(heading_key(title), code) for code, title in sections if heading_key(title)]
    rows: dict[str, str] = {}
    for entry in names.values():
        rows.update(entry["subjects"])
    out: list[tuple[str, str, str]] = []
    for subject in sorted(rows, key=_subject_order):
        name = rows[subject]
        keys = name_keys(name)
        why = next((f"heading {h}" for key in keys for folded, h in wanted if key == folded), None)
        if why is None and package_key and package_key in keys:
            why = "package name"
        if why is None:
            why = next((f"section {code} title" for folded, code in section_keys if folded in keys), None)
        if why is not None:
            out.append((subject, name, why))
    return out


def heading_rows_path(run: Path, unit: str) -> Path:
    return run / "reports" / f"{unit}-heading-rows.txt"


def headings_given(text: str) -> list[str]:
    """The `heading: <h>` lines on stdin, each heading once, in order."""
    out: list[str] = []
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if not line.lower().startswith("heading:"):
            raise ScanError(f"stdin line {number} is not `heading: <a heading of the rows you harvested>`")
        heading = line[len("heading:"):].strip()
        if heading and heading not in out:
            out.append(heading)
    return out


def read_ledger(path: Path, window: str) -> dict:
    """Each unit of the window: its pass, its latest verified line's items and result, its reads."""
    if not path.is_file():
        raise ScanError(f"no ledger at {path}")
    units: dict[str, dict] = {}
    # Each overlap already on the ledger, as its name read alike and the two units it names.
    noted: set[tuple[str, frozenset[str]]] = set()
    # The units whose names the boundary wrote off the record with no read of the unit after, and
    # those this scan already named as not adding up.
    fetched: set[str] = set()
    uncounted: set[str] = set()
    # Only whole lines, each ending in a newline, as the summary script reads them, so a line still
    # being appended is not read until it is whole.
    data = path.read_bytes()
    whole = data[: data.rfind(b"\n") + 1].decode("utf-8")
    for number, raw in enumerate(whole.splitlines(), 1):
        parts = raw.split()
        if len(parts) < 4 or parts[0] not in ("dispatch", "verified", "note") or parts[1] != window:
            continue
        if parts[0] == "note":
            clause = " ".join(parts[4:])
            overlap = _NOTED_RE.match(clause)
            if overlap:
                noted.add((alike_key(overlap.group(1)), frozenset((overlap.group(2), overlap.group(3)))))
            fetch = _FETCHED_RE.match(clause) if parts[2] == "boundary" else None
            if fetch:
                fetched.add(fetch.group(1))
            if parts[3] != "-" and _UNCOUNTED_RE.match(clause):
                uncounted.add(parts[3])
            continue
        unit = units.setdefault(parts[3], {"pass": parts[2], "verified": None, "since": False})
        # A read of the unit after its names were written off the record ends that note's excuse:
        # the read's names are held to its `items` again.
        fetched.discard(parts[3])
        if parts[0] == "dispatch":
            unit["since"] = True
            if unit["verified"] is None:
                unit["pass"] = parts[2]
            continue
        rest = parts[4:]
        try:
            items = int(rest[rest.index("items") + 1])
            result = rest[rest.index("result") + 1]
        except (ValueError, IndexError):
            raise ScanError(f"{path} line {number}: a verified line with no whole `items` or no `result`") from None
        unit.update({"pass": parts[2], "verified": {"items": items, "result": result}, "since": False})
    return {"units": units, "noted": noted, "fetched": fetched, "uncounted": uncounted}


def read_names(folder: Path) -> dict[str, dict]:
    """
    Every unit's subjects and names off every names file, and the units with a `none` line. A line
    with no tab is a name alone, the shape an earlier plugin wrote, which names no unit and so
    counts for none: the scan then refuses and the runner writes the unit's lines off the record.
    """
    if not folder.is_dir():
        return {}
    found: dict[str, dict] = {}
    for path in sorted(folder.glob("*.txt")):
        for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not raw.strip() or "\t" not in raw:
                continue
            fields = raw.split("\t")
            unit = fields[0].strip()
            entry = found.setdefault(unit, {"subjects": {}, "none": False, "files": set()})
            entry["files"].add(path.name)
            if len(fields) == 2 and fields[1].strip() == "none":
                entry["none"] = True
                continue
            if len(fields) != 3:
                raise ScanError(
                    f"{path} line {number}: not `<unit id>\\t<subject>\\t<name>` or `<unit id>\\tnone`"
                )
            subject = fields[1].strip()
            if not subject.startswith(f"scopeItem:{unit}-"):
                raise ScanError(f"{path} line {number}: {subject} is not under unit {unit}'s prefix scopeItem:{unit}-")
            entry["subjects"][subject] = fields[2].strip()
    return found


def plan_units(plan: Path, window: str, pass_id: str) -> list[str]:
    """The unit ids of the pass's block in the read plan, read as pass_summary reads them."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import pass_summary  # noqa: E402

    try:
        block = pass_summary.read_plan(plan, pass_summary.parse_window(window), pass_id)
    except pass_summary.SummaryError as e:
        raise ScanError(str(e)) from e
    return list(block["units"])


def short_units(
    units: dict[str, dict], names: dict[str, dict], wanted: list[str], whole_only: bool, fetched: set[str],
) -> tuple[list[str], list[tuple[str, int, int]]]:
    """
    Each unit of `wanted` whose names are not whole, as one clause naming its counts; and each unit
    verified ok whose names are whole as far as the record goes and still do not add up to its
    `items`, as its id, its count of names and its `items`. Names that outnumber the `items` are
    whole: another read numbered a row under the unit's prefix. Names fewer than the `items` are
    whole once the boundary wrote them off the record (a unit in `fetched`, which holds it only
    while no read of the unit follows that note), since writing them again reads the same record.
    """
    short: list[str] = []
    uncounted: list[tuple[str, int, int]] = []
    for unit_id in wanted:
        unit = units.get(unit_id)
        if unit is None:
            continue
        held = names.get(unit_id, {"subjects": {}, "none": False})
        count = len(held["subjects"])
        verified = unit["verified"]
        if verified is not None and verified["result"] == "ok" and not unit["since"]:
            if count == verified["items"]:
                continue
            if count > verified["items"] or unit_id in fetched:
                uncounted.append((unit_id, count, verified["items"]))
            else:
                short.append(f"{unit_id} (pass {unit['pass']}): {count} names of {verified['items']} items")
        elif not whole_only and count == 0 and not held["none"]:
            why = "its latest check read mismatch" if verified is not None else "it has no verified line"
            short.append(f"{unit_id} (pass {unit['pass']}): no names, {why}")
    return short, uncounted


def uncounted_notes(uncounted: list[tuple[str, int, int]], units: dict[str, dict], named: set[str], window: str) -> list[str]:
    """
    One `deviation` line under its own pass for each unit whose names do not add up to its `items`
    and that no such line on the ledger names yet, in words the closing report shows after the
    unit's sheet or package.
    """
    lines: list[str] = []
    for unit_id, count, items in uncounted:
        if unit_id in named:
            continue
        counted = "no items" if items == 0 else "1 item" if items == 1 else f"{items} items"
        if count == 0:
            held, compared = "no names", "there was none to compare"
        elif count == 1:
            held, compared = "1 name", "it was compared"
        else:
            held, compared = f"{count} names", f"all {count} were compared"
        lines.append(
            f"note {window} {units[unit_id]['pass']} {unit_id} deviation {held} on file under its numbering, "
            f"where it counted {counted}; {compared} in the check for the same work written twice"
        )
    return lines


def overlaps(scope: list[str], names: dict[str, dict], noted: set[tuple[str, frozenset[str]]], window: str, where: str) -> list[str]:
    """
    Notes enough that every unit in scope holding a name alike is named beside another holder,
    through the ledger's overlap notes or these. Holders already joined by notes, whichever scan
    wrote them, are one group; each other group gets one note joining it to the first.
    """
    holders: dict[str, list[tuple[str, str]]] = {}
    for unit_id in sorted(set(scope)):
        seen: set[str] = set()
        for name in names.get(unit_id, {"subjects": {}})["subjects"].values():
            key = alike_key(name)
            if key and key not in seen:
                seen.add(key)
                holders.setdefault(key, []).append((unit_id, name))
    lines: list[str] = []
    for key in sorted(holders):
        held = holders[key]
        if len(held) < 2:
            continue
        # Every unit the ledger's notes join on this name, in scope or not, so two holders joined
        # through a unit outside the scope count as joined.
        group = {unit: unit for unit, _ in held}
        for noted_key, pair in noted:
            if noted_key == key:
                for unit in pair:
                    group.setdefault(unit, unit)

        def root(unit: str) -> str:
            while group[unit] != unit:
                unit = group[unit]
            return unit

        for noted_key, pair in noted:
            if noted_key == key and len(pair) == 2:
                a, b = sorted(pair)
                group[root(b)] = root(a)
        first_unit, first_name = held[0]
        joined = {root(first_unit)}
        for unit, _ in held[1:]:
            if root(unit) in joined:
                continue
            joined.add(root(unit))
            lines.append(f"note {window} {where} - overlap {first_name} in {first_unit} and {unit}")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check a scope run's new item names are whole, then find names alike.")
    sub = parser.add_subparsers(dest="mode", required=True)
    one = sub.add_parser("pass")
    one.add_argument("ledger", type=Path)
    one.add_argument("window")
    one.add_argument("pass_id")
    one.add_argument("--plan", type=Path, required=True)
    one.add_argument("--names-dir", type=Path, required=True)
    edge = sub.add_parser("boundary")
    edge.add_argument("ledger", type=Path)
    edge.add_argument("window")
    edge.add_argument("--names-dir", type=Path, required=True)
    rows = sub.add_parser("headings")
    rows.add_argument("--run", type=Path, required=True)
    rows.add_argument("--review", required=True)
    args = parser.parse_args(argv)

    if args.mode == "headings":
        return _headings(args.run, args.review)
    try:
        if args.window not in ("1", "2", "3"):
            raise ScanError(f"window {args.window!r}: the names scan runs in windows 1, 2 and 3")
        ledger = read_ledger(args.ledger, args.window)
        names = read_names(args.names_dir)
        units = ledger["units"]
        if args.mode == "pass":
            wanted = plan_units(args.plan, args.window, args.pass_id)
            # A pass writes nothing from the record on its own, so only names that outnumber the
            # `items` pass here; fewer are written again off the record first.
            short, uncounted = short_units(units, names, wanted, whole_only=True, fetched=set())
            if short:
                raise NotWhole(
                    f"pass {args.pass_id}: the names of {len(short)} unit(s) are not whole; write each unit's "
                    f"lines off its verify_unit answer and run this again: " + "; ".join(short)
                )
            for line in uncounted_notes(uncounted, units, ledger["uncounted"], args.window):
                print(line)
            for line in overlaps([u for u in wanted if u in units], names, ledger["noted"], args.window, args.pass_id):
                print(line)
            return 0

        wanted = sorted(units)
        short, uncounted = short_units(units, names, wanted, whole_only=False, fetched=ledger["fetched"])
        if short:
            by_pass: dict[str, list[str]] = {}
            for clause in short:
                pass_id = clause.split("(pass ", 1)[1].split(")", 1)[0]
                by_pass.setdefault(pass_id, []).append(clause)
            named = short[:NAMED_AT_MOST]
            more = f"; and {len(short) - len(named)} more, named once these are written" if len(short) > len(named) else ""
            raise NotWhole(
                f"window {args.window}: the names of {len(short)} unit(s) in {len(by_pass)} pass(es) are not whole: "
                + "; ".join(named) + more
            )
        for line in uncounted_notes(uncounted, units, ledger["uncounted"], args.window):
            print(line)
        for line in overlaps(wanted, names, ledger["noted"], args.window, "boundary"):
            print(line)
        total = sum(len(names.get(u, {"subjects": {}})["subjects"]) for u in wanted)
        passes = len({units[u]["pass"] for u in wanted})
        print(
            f"note {args.window} boundary - overlap scan read {total} new item names, every unit of "
            f"{len(wanted)} in {passes} passes"
        )
        return 0
    except NotWhole as e:
        print(f"names_scan: {e}", file=sys.stderr)
        return 2
    except ScanError as e:
        print(f"names_scan: {e}", file=sys.stderr)
        return 1


def _headings(run: Path, review: str) -> int:
    """`headings`: print the rows named for a heading, the package or a section, and save the list."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from _stdin import NothingPiped, piped  # noqa: E402

    try:
        if not run.is_dir():
            raise ScanError(f"no run folder at {run}")
        package, sections = package_names(run, review)
        try:
            data = piped()
        except NothingPiped:
            raise ScanError("nothing came on stdin; give one `heading: <h>` line for each heading of the rows you "
                            "harvested, in a quoted heredoc") from None
        try:
            headings = headings_given(data.decode("utf-8"))
        except UnicodeDecodeError:
            raise ScanError("the lines on stdin are not UTF-8 text") from None
        found = heading_candidates(read_names(run / "names"), headings, package, sections)
        lines = [f"headings given: {len(headings)}"]
        lines += [f"candidate {k}: {subject} | {name} | {why}" for k, (subject, name, why) in enumerate(found, 1)]
        if not found:
            lines.append("none")
        path = heading_rows_path(run, review)
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_name(path.name + ".tmp")
        temp.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")
        temp.replace(path)
    except (ScanError, OSError) as e:
        print(f"names_scan: {e}", file=sys.stderr)
        return 1
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
