"""chain_check.py: one instruction takes a new set from project setup to the scope list.

Project setup asks once, in its first group of questions and under a few short lines on what the
estimator handed over, whether to build the scope list once the set is in. On yes the same session
goes on through the upload and the orientation into the scope run, to its closing report, and a
compaction anywhere along the way finds its place again off a journal and a pointer file named for
the session. These checks hold the text and the two helpers that make that work:

66. chain-top-section: the same short section opens project-setup, drawing-upload, learn-project
    and scope-run, right under the title and early enough to survive a compaction, carrying the
    arguments, the session's pointer file and `chain.md`; setup writes the pointer before its first
    Skill call.
67. chain-journal: `chain.md` carries every journal line, which skill writes it, every row of where
    to pick up, both wait bounds and the stop line, and each skill names the lines it writes.
68. scope-list-question: setup's question, yes first and recommended, several hours and the
    keep-awake sentence with no hour figure, the four summary lines, "You can leave now" after the
    starter file and the other files, and the scope run started in the same response as setup's
    report.
69. retired-session-wording: no skill of the chain and not the README says the scope run wants a
    session of its own.
70. no-shell-steps: no skill or agent tells an agent to run `date`, `sleep`, `sed -n`, `awk`, `ls`,
    `grep -h` or `sort`, or a "local command", "local filter" or "local comparison": each is a
    command no hook lets run without a question, and on the chain nobody is there to answer.
71. setup-cover-read: setup reads the cover through exactly one sheet checker unit of `local cover`
    lines in the pages file's seven fields with `Project: none`, and the sheet checker holds such a
    unit to no project read or write.
72. pdf-look: the shipped `pdf_look.py` measures invented PDFs as the worker's reader does, each
    page size equal to the worker's measurement stored beside the fixtures, and reads every damaged,
    locked, empty, looping, nested, packed past its bound or too large file as unknown with its
    reason, never a guess; and the pages it takes out into a file of their own measure as the same
    pages in place and show what they show in place, their content streams' bytes, the names under
    their resources and their turn, with every refusal in one line: a damaged page list, a source
    named as the copy or its unfinished file, and pages past 90 MB before they are read.
73. helpers-fenced: `pdf_look.py`, run through `_guard.py` as `run.sh` runs it, reads a PDF outside
    the runs folder and is refused a write outside it, its pages taken out included, and `files.py now` and `files.py lines`
    write nothing. `files.py rows`, with a home and a Claude Code folder of its own, prints the counts line
    for a saved answer and writes the fields named of the one list meant, and refuses in one line, exit 1
    and nothing written, two lists with no `--list`, a `--list` path the answer lacks, an answer outside
    both folders or linked there, one over 4 MB, one nested too deep, bytes not UTF-8, and a `<to>`
    already there, linked out or outside the runs folder.
74. scope-pass-running: the scope run's lead judges each runner it has out on `started.txt` by the
    session that started it, never by a unit's unmatched line or a timer, so a live runner is never
    started twice and a dead one is; no line reaches the ledger before `run.json`; a resume with no
    phase line runs stage 2 again; and a chain journals the scope run only once stage 2 is done.

Each check runs its own helper over the shipped text and over that text broken, so each refusal is
shown. Bound: the text and the helpers, on invented files. Whether a live session keeps to the text,
and whether Claude Code keeps the session id across a compaction or a resume, is the live run's.
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CHAIN_SKILLS = ("project-setup", "drawing-upload", "learn-project", "scope-run")
TOP_HEADING = "## On a chain from project setup"
TOP_NEEDS = ("Arguments: $ARGUMENTS", "session-${CLAUDE_SESSION_ID}.txt", "skills/project-setup/chain.md")
# A skill re-attached after a compaction keeps its first 5,000 tokens; the section ends well inside
# the first 4,000, taken here as 3.5 characters a token.
TOP_CHAR_BOUND = 14000

JOURNAL_LINES = (
    "folder:", "session:", "asked:", "client:", "look:", "project:", "left off:", "seeded:",
    "source:", "sources done:", "delivery:", "file:", "job:", "ended job:", "dispatch:", "issue:", "upload done:", "manual:",
    "orient dispatch:", "refused:", "oriented:", "bid:", "report given:", "scope run:", "stopped:",
    "ended:",
)
# The lines each skill of the chain names as its own to write.
WRITERS = {
    "project-setup": ("`project: <projectId> <time>`", "`left off:`", "`seeded: <time>`", "`bid: <yes",
                      "`report given: <time>`", "`folder:`, `session:`, `asked:`, `client:` and `look:`"),
    "drawing-upload": ("`upload done: <time>`", "`manual: read failed <file>`", "`manual: read`", "`manual: none`",
                       "`source: <local path> | <drawings, manual or left out> | <why>`", "then `sources done: <time>` last",
                       "append the whole selection in one append"),
    "learn-project": ("`orient dispatch: <summary path> <time>`", "`refused:`", "`oriented: <time>`"),
    "scope-run": ("`scope run: <run folder> <time>`", "`ended: <time>`"),
}
# The rows of where to pick up, in this order, each stage apart from every other, so one row matches.
PICK_UP_ROWS = (
    "| no `project:` |", "| `project:`, no `seeded:` |", "| `seeded:`, no `upload done:` |",
    "| `upload done:`, no `orient dispatch:` |",
    "| `orient dispatch:`, no `oriented:` and no `refused:` after it, the summary file there |",
    "| `orient dispatch:`, no `oriented:` and no `refused:` after it, no summary file |",
    "| `oriented:` or `refused:`, no `report given:` |", "| `report given:`, no `scope run:` |",
    "| `scope run:`, its ledger without `phase: closed out` |",
    "| `scope run:`, its ledger with `phase: closed out`, no `ended:` |", "| `stopped:` last |",
)
# The upload's checks under its row, in this order.
UPLOAD_CHECKS = (
    "1. No `sources done:` line", "2. No `delivery:` line",
    "3. A file the selection marks drawings or manual with no `file:` line",
    "4. A `job:` line with no `ended job:` line", "5. The jobs ended and no `issue:` line",
    "6. A `dispatch:` line with no report file", "7. Step 9's recording", "8. Otherwise",
)
CHAIN_NEEDS = (
    "Otherwise exactly one row's stage matches the journal: take\nthat row.",
    "A file marked left out is never uploaded.",
    "`source:` lines with no `sources done:` after them are passed over",
    "Read the summary and journal it as learn-project's point 5 says",
    "project-setup step 6: start `learn-project` with the Skill tool",
    "up to 30 minutes", "up to 3 hours", "lead_pass.py wait 280", "timeout of 300000",
    "`<runs root>/setup/session-<session id>.txt`", "files.py append '<journal>'",
    "\"Tell me to go on once that is settled, or start /project-setup in this folder again if this session\nhas closed.\"",
    "A journal whose last line starts `ended:` is no chain",
    "Never repeat a call before the row's check.",
)

QUESTION_NEEDS = (
    'Header: "Scope List". Question: "Build the scope list once the set is in?"',
    "Here is what you handed me:", "- Drawings:", "- Project manual:", "- The job:",
    "Project manual: none found here", "never fill it from the folder name",
    "never a paragraph",
)
YES_OPTION_RE = re.compile(r'- "Yes \(Recommended\)": "(.*?)"\n- "No": "(.*?)"', re.S)
YES_NEEDS = ("several hours", "Keep this computer on and awake until it finishes.")
LEAVE_ORDER = ("1. Write the starter file", "2. Read the other files", "3. Read `chain.md`", "You can leave now.")
SAME_RESPONSE = "then start `scope-run` with the Skill tool and the arguments"
SAME_RESPONSE_TAIL = "in the same response as the report"
POINTER_BEFORE = "then the pointer, as it\n   says."
FIRST_SKILL_CALL = "start it with the Skill tool"

RETIRED_SESSION = ("wants its own session", "do not start it from here", "session 2", "session two",
                   "session of its own", "session to itself")

SHELL_WORDS = re.compile(
    r"(?:^|[;&|(]\s*|\$\(\s*)(date\s+[-+'\"]|sleep\s+\d|sed\s+-n|awk\s|ls(?![\w.-])|grep\s+-h|sort(?=\s+-|\s*$|\s*\|))")
SHELL_PHRASES = re.compile(r"\blocal (command|filter|comparison)\b", re.I)

COVER_FIELDS = 7
COVER_REASON = "local cover"


# --------------------------------------------------------------------------- the text checks


def _top_section(text: str) -> str | None:
    """The chain section as it stands, from its heading to the next `## ` heading."""
    at = text.find("\n" + TOP_HEADING + "\n")
    if at < 0:
        return None
    end = text.find("\n## ", at + 1 + len(TOP_HEADING))
    return text[at + 1:end if end >= 0 else len(text)].rstrip()


def top_errors(texts: dict[str, str]) -> list[str]:
    errors: list[str] = []
    sections = {}
    for skill in CHAIN_SKILLS:
        text = texts[skill]
        section = _top_section(text)
        if section is None:
            errors.append(f"{skill} carries no `{TOP_HEADING}` section")
            continue
        sections[skill] = section
        headings = [l for l in text.split("\n") if l.startswith("## ")]
        if not headings or headings[0] != TOP_HEADING:
            errors.append(f"{skill}: the chain section is not the file's first section")
        first_step = re.search(r"^## 1\. ", text, re.M)
        if first_step and text.find(TOP_HEADING) > first_step.start():
            errors.append(f"{skill}: the chain section comes after the first numbered step")
        if text.find(TOP_HEADING) + len(section) > TOP_CHAR_BOUND:
            errors.append(f"{skill}: the chain section ends past the first {TOP_CHAR_BOUND} characters")
        for need in TOP_NEEDS:
            if need not in section:
                errors.append(f"{skill}: the chain section does not carry {need!r}")
    if len(set(sections.values())) > 1:
        errors.append("the chain section is not the same in " + ", ".join(sorted(sections)))
    setup = texts["project-setup"]
    flat = " ".join(setup.split())
    pointer = flat.find(" ".join(POINTER_BEFORE.split()))
    skill_call = flat.find(FIRST_SKILL_CALL)
    existing = setup.find("**The project may already exist.**")
    if pointer < 0:
        errors.append("project-setup does not write the pointer with the journal")
    elif skill_call < 0 or pointer > skill_call:
        errors.append("project-setup writes the pointer after its first Skill call")
    if existing < 0 or setup.find(TOP_HEADING) > existing:
        errors.append("project-setup's chain section does not come before the existing-project check")
    if "A chain an earlier session left." not in setup or setup.find("A chain an earlier session left.") > existing:
        errors.append("project-setup does not look for a chain an earlier session left before the existing-project check")
    takeover = flat.find("**A chain an earlier session left.**")
    guard = flat.find("Only where the pointer path in the section at the top of this file names a session id")
    look = flat.find("the Grep tool, path `<runs root>/setup`")
    if not (0 <= takeover < guard < look) or "skip this item and take no journal over" not in flat:
        errors.append("project-setup takes a journal over where the app gives the session no id")
    return errors


def journal_errors(texts: dict[str, str], chain: str | None) -> list[str]:
    if chain is None:
        return ["skills/project-setup/chain.md is not there"]
    errors: list[str] = []
    block = re.search(r"```text\n(.*?)```", chain, re.S)
    declared = []
    if block:
        declared = [line.split(":", 1)[0] + ":" for line in block.group(1).splitlines() if line.strip()]
    for kind in JOURNAL_LINES:
        if kind not in declared:
            errors.append(f"chain.md's journal does not declare the `{kind}` line")
    for kind in declared:
        if kind not in JOURNAL_LINES:
            errors.append(f"chain.md's journal declares a `{kind}` line the check does not know")
    if block:
        for line in block.group(1).splitlines():
            if line.strip() and not re.search(r"(project-setup|drawing-upload|learn-project|scope-run|any skill of the chain)", line):
                errors.append(f"chain.md's journal line {line.split(':', 1)[0]!r} names no skill that writes it")
    at = 0
    for row in PICK_UP_ROWS:
        found = chain.find(row)
        if found < 0:
            errors.append(f"chain.md has no row {row!r}")
        elif found < at:
            errors.append(f"chain.md's row {row!r} is out of order")
        else:
            at = found
    rows = [line.split("|")[1].strip() for line in chain.split("\n") if line.startswith("| ") and not line.startswith("| The")]
    if len(rows) != len(PICK_UP_ROWS):
        errors.append(f"chain.md's table has {len(rows)} rows, not the {len(PICK_UP_ROWS)} the check knows")
    at = 0
    for step in UPLOAD_CHECKS:
        found = chain.find(step, at)
        if found < 0:
            errors.append(f"chain.md's upload checks do not carry {step!r} in order")
        else:
            at = found
    for need in CHAIN_NEEDS:
        if need not in chain:
            errors.append(f"chain.md does not carry {need!r}")
    for skill, needs in WRITERS.items():
        flat = " ".join(texts[skill].split())
        for need in needs:
            if " ".join(need.split()) not in flat:
                errors.append(f"{skill} does not write {need!r} on the journal")
    return errors


def question_errors(setup: str) -> list[str]:
    errors: list[str] = []
    for need in QUESTION_NEEDS:
        if need not in setup:
            errors.append(f"project-setup does not carry {need!r}")
    options = YES_OPTION_RE.search(setup)
    if not options:
        errors.append("project-setup does not give the yes option, recommended, before the no option")
    else:
        yes, no = (" ".join(o.split()) for o in options.groups())
        for need in YES_NEEDS:
            if need not in yes:
                errors.append(f"the yes option does not say {need!r}")
        for option, words in (("yes", yes), ("no", no)):
            if re.search(r"\d\s*(?:to\s*\d+\s*)?hours?\b", words) or re.search(
                    r"\b(one|two|three|four|five|six|seven|eight|nine|ten|twelve)\s+hours?\b", words, re.I):
                errors.append(f"the {option} option gives a number of hours")
        if "/scope-run" not in no:
            errors.append("the no option does not name /scope-run for later")
    at = 0
    for step in LEAVE_ORDER:
        found = setup.find(step, at)
        if found < 0:
            errors.append(f"project-setup does not carry {step!r} after the step before it")
            break
        at = found
    flat = " ".join(setup.split())
    if SAME_RESPONSE not in flat or SAME_RESPONSE_TAIL not in flat or flat.find(SAME_RESPONSE_TAIL) < flat.find(SAME_RESPONSE):
        errors.append("project-setup does not start the scope run in the same response as its report")
    return errors


def retired_errors(texts: dict[str, str]) -> list[str]:
    errors = []
    for label, text in texts.items():
        flat = " ".join(text.split()).lower()
        for phrase in RETIRED_SESSION:
            if phrase in flat:
                errors.append(f"{label} still says {phrase!r}")
    return errors


def _code_spans(text: str) -> list[tuple[int, str]]:
    """Every inline code span and every line of a fenced block, with the line it sits on."""
    out: list[tuple[int, str]] = []
    fence = False
    for number, line in enumerate(text.split("\n"), 1):
        if line.strip().startswith("```"):
            fence = not fence
            continue
        if fence:
            out.append((number, line))
            continue
        for span in re.findall(r"`([^`\n]+)`", line):
            out.append((number, span))
    return out


def shell_errors(label: str, text: str) -> list[str]:
    errors = []
    for number, span in _code_spans(text):
        found = SHELL_WORDS.search(span.strip())
        if found:
            errors.append(f"{label}:{number} tells an agent to run `{found.group(1)}`")
    flat_lines = text.split("\n")
    joined = " ".join(text.split())
    for found in SHELL_PHRASES.finditer(joined):
        errors.append(f"{label} tells an agent to use a {found.group(0).lower()}")
    del flat_lines
    return errors


def cover_errors(setup: str, checker: str) -> list[str]:
    errors = []
    blocks = re.findall(r"```text\n(.*?)```", setup, re.S)
    dispatches = [b for b in blocks if re.search(r"^\s*subagent_type\s*:\s*plumlayer:sheet-checker\s*$", b, re.M)]
    if len(dispatches) != 1:
        errors.append(f"project-setup carries {len(dispatches)} sheet checker dispatches, not one")
    else:
        body = dispatches[0]
        for need in ("Project: none. Mode: pages.", "Jobs: none", "run_in_background: false", "cover-pages.txt lines 1-2"):
            if need not in body:
                errors.append(f"project-setup's sheet checker dispatch does not carry {need!r}")
    pages = [line.strip() for b in blocks for line in b.splitlines() if line.strip().startswith("local |")]
    if not pages:
        errors.append("project-setup gives no pages line for the cover")
    for line in pages:
        fields = [f.strip() for f in line.split(" | ")]
        if len(fields) != COVER_FIELDS or fields[5] != COVER_REASON:
            errors.append(f"project-setup's pages line {line!r} is not seven fields with the reason `{COVER_REASON}`")
    flat = " ".join(checker.split())
    for need in ("`Project: none` comes only on a pages unit whose every line reads `local cover` or `local file`",
                 "no `record_batch`, since an empty one is refused", "`sent: 0 landed: 0`",
                 "- `local cover`: the cover or index page of a local drawing file",
                 "at most two pages a unit", "in at most 20 words", "`no index on these pages`",
                 "A `local file` or `local cover` line takes no render and no text"):
        if " ".join(need.split()) not in flat:
            errors.append(f"agents/sheet-checker.md does not carry {need!r}")
    return errors


# --------------------------------------------------------------------------- the helpers


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _main(module, argv: list[str]) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = module.main(argv)
    return code, out.getvalue()


UNKNOWN_REASONS = {
    "unknown-locked": "it is locked",
    "unknown-damaged": "its table of parts is damaged",
    "unknown-empty": "it is empty",
    "unknown-not-a-pdf": "it is not a PDF",
    "unknown-prev-cycle": "its table of parts points back at itself",
    "unknown-deep-tree": "its page list is nested more than 32 deep",
    "unknown-bomb": "a part of it unpacks past 16 MB",
    "unknown-many-parts": "it has more than 40 parts to read",
    "unknown-count-differs": "its page count does not match its page list",
    "unknown-bad-parms": "a part of it is packed a way this read does not open",
}


def _shown_pages(look, path: Path) -> list[dict]:
    """What each page of a file shows, in the fixtures' shape: each content stream's bytes as the
    file writes them, the names under its resources that lead to a part, and its turn."""
    pdf = look.Pdf(str(path), time.monotonic() + 20)
    try:
        _root, pages = pdf.page_list()
        shown = []
        for node, above in pages:
            contents = node.get("Contents")
            refs = contents if isinstance(contents, list) else [contents] if contents is not None else []
            streams = []
            packing = []
            for ref in refs:
                entry = pdf.entries.get(ref[0]) if isinstance(ref, look.Ref) else None
                if entry is None or entry[0] != "o":
                    streams.append(None)
                    packing.append(None)
                    continue
                _value, info, data_at = pdf.object_at(entry[1], ref[0])
                length = pdf.resolve(info.get("Length")) if info is not None else None
                streams.append(pdf.read(data_at, length) if isinstance(length, int) else None)
                # How the stream says it is packed: the same bytes under another filter, or none,
                # are another drawing.
                packing.append(None if info is None else repr(
                    (pdf.resolve(info.get("Filter")), pdf.resolve(info.get("DecodeParms")))))
            resources = pdf.resolve(node["Resources"] if "Resources" in node else above.get("Resources"))
            names = []
            if isinstance(resources, dict):
                for kind, group in resources.items():
                    group = pdf.resolve(group)
                    if isinstance(group, dict):
                        names += [f"{kind}/{name}" for name, value in group.items()
                                  if isinstance(pdf.resolve(value), dict)]
            turn = pdf.resolve(node["Rotate"] if "Rotate" in node else above.get("Rotate"))
            shown.append({"contents": streams, "resources": sorted(names), "rotate": turn,
                          "packing": packing})
        return shown
    finally:
        pdf.close()


def _shown_errors(look, name: str, source: Path, out: Path, built: dict[int, dict], count: int) -> list[str]:
    """Each page taken out shows what the same page shows in its file, and the file's pages show
    what the fixture built them to."""
    errors = []
    try:
        in_place = _shown_pages(look, source)
        taken = _shown_pages(look, out)
    except Exception as error:  # noqa: BLE001 - a copy this broken is the finding
        return [f"the pages taken out of {name} could not be read back: {error!r}"]
    if len(taken) != count:
        return [f"the file taken out of {name} holds {len(taken)} pages, not {count}"]
    for at in range(1, count + 1):
        # The fixtures say what a page shows, not how each stream is packed; the packing is held
        # only between a page taken out and the same page in place.
        here = {key: value for key, value in in_place[at - 1].items() if key != "packing"}
        if here != built[at]:
            errors.append(f"page {at} of {name} reads in place as {here!r}, not as built {built[at]!r}")
        if taken[at - 1] != in_place[at - 1]:
            errors.append(f"page {at} taken out of {name} shows {taken[at - 1]!r}, the same page in place "
                          f"{in_place[at - 1]!r}")
    return errors


def look_errors(plugin_path: Path, harness: Path) -> tuple[list[str], int]:
    errors: list[str] = []
    script = plugin_path / "scripts" / "pdf_look.py"
    if not script.is_file():
        return ["scripts/pdf_look.py is not there"], 0
    sys.path.insert(0, str(harness))
    try:
        import pdf_fixtures
    finally:
        sys.path.pop(0)
    expected = json.loads((harness / "fixtures" / "pdf-look-expected.json").read_text(encoding="utf-8"))["sizes"]
    look = _load(script, "pdf_look_under_check")
    cases = pdf_fixtures.cases()
    arms = 0
    with tempfile.TemporaryDirectory() as tmp:
        paths = {}
        for name, data in cases.items():
            path = Path(tmp) / f"{name}.pdf"
            path.write_bytes(data)
            paths[name] = path
        for name, path in paths.items():
            arms += 1
            saved = look.MAX_OBJECTS
            if name == "unknown-many-parts":
                look.MAX_OBJECTS = 40
            try:
                _size, sizes, why = look.measure(str(path), time.monotonic() + 20)
            finally:
                look.MAX_OBJECTS = saved
            if name.startswith("unknown-"):
                if sizes is not None or why != UNKNOWN_REASONS[name]:
                    errors.append(f"pdf_look read {name} as {sizes or why!r}, not unknown with {UNKNOWN_REASONS[name]!r}")
                continue
            want = expected.get(name)
            got = None if sizes is None else [[round(w, 3), round(h, 3)] for w, h in sizes]
            if want is None:
                errors.append(f"no stored measurement for the fixture {name}")
            elif got != want:
                errors.append(f"pdf_look measured {name} as {got or why!r}, the worker's reader as {want}")
        for name in expected:
            if name not in cases:
                errors.append(f"the stored measurement {name} has no fixture")
        # The worker's own reader, where this computer has it, measures the fixtures again.
        try:
            import fitz  # noqa: F401
            for name, want in expected.items():
                doc = fitz.open(str(paths[name]))
                again = [[round(doc.page_cropbox(i).width, 3), round(doc.page_cropbox(i).height, 3)]
                         for i in range(doc.page_count)]
                doc.close()
                if again != want:
                    errors.append(f"the worker's reader now measures {name} as {again}, not the stored {want}")
        except ImportError:
            pass
        # The printed lines, their sort and the total, over one drawing, one document, a tie and an empty file.
        out = Path(tmp) / "look.txt"
        chosen = [paths["classic-mixed"], paths["tie"], paths["edge-1100-1101"], paths["unknown-empty"]]
        code, printed = _main(look, ["look", *map(str, chosen), "--out", str(out)])
        arms += 1
        lines = printed.strip().split("\n")
        wanted = [
            f"file '{chosen[0]}' | bytes {chosen[0].stat().st_size} | pages 3 | large 2 | small 1 | sorts as drawing",
            f"file '{chosen[1]}' | bytes {chosen[1].stat().st_size} | pages 2 | large 1 | small 1 | sorts as document",
            f"file '{chosen[2]}' | bytes {chosen[2].stat().st_size} | pages 3 | large 2 | small 1 | sorts as drawing",
            f"file '{chosen[3]}' | bytes 0 | pages unknown | large unknown | small unknown | sorts as unknown | it is empty",
            "drawings 6 pages in 2 files, documents 2 pages in 1 files, unknown 1 files",
        ]
        if code != 0 or lines != wanted:
            errors.append(f"pdf_look printed {lines!r} (exit {code}), not {wanted!r}")
        if not out.is_file() or out.read_text(encoding="utf-8").strip().split("\n") != wanted:
            errors.append("pdf_look's --out file does not hold the lines it printed")
        for argv, what in ((["look"], "no file"), (["see", "x.pdf"], "another mode"), (["look", "x.pdf", "--out"], "--out with no file")):
            arms += 1
            code, printed = _main(look, argv)
            if code != 1 or len(printed.strip().split("\n")) != 1:
                errors.append(f"pdf_look did not refuse {what} in one line")
        # A file that raises anything else is that file's unknown, and the batch goes on to its total.
        arms += 1
        saved_sizes = look.Pdf.page_sizes

        def broken(self):
            raise TypeError("'int' object is not subscriptable")

        look.Pdf.page_sizes = broken
        try:
            _size, sizes, why = look.measure(str(paths["tie"]), time.monotonic() + 20)
        finally:
            look.Pdf.page_sizes = saved_sizes
        if sizes is not None or why != "its table of parts is damaged":
            errors.append(f"pdf_look let a file's own error through: {sizes or why!r}")
        arms += 1
        code, printed = _main(look, ["look", str(paths["unknown-bad-parms"]), str(paths["tie"])])
        if code != 0 or "unknown 1 files" not in printed or "sorts as document" not in printed:
            errors.append(f"pdf_look did not go on past a file with a malformed stream: {printed!r}")
        # Past the overall bound, the files left are named and not read.
        arms += 1
        saved = look.ALL_SECONDS
        look.ALL_SECONDS = 0
        try:
            code, printed = _main(look, ["look", str(paths["tie"])])
        finally:
            look.ALL_SECONDS = saved
        if "sorts as unknown | the look ran past 0 seconds before reaching it" not in printed:
            errors.append(f"pdf_look past its overall bound printed {printed!r}")
        # Pages taken out into a file of their own measure as the same pages measured in place, and
        # each shows what the same page of its file shows: its content streams' bytes, the names
        # under its resources and its turn, each page's own. The fixtures for this give every page
        # content no other page has, so a copy of the wrong page, or of a page with its content or
        # resources left behind, differs.
        shapes = pdf_fixtures.content_cases()
        shown_paths = {}
        for name, (data, _pages) in shapes.items():
            shown_paths[name] = Path(tmp) / f"{name}-shown.pdf"
            shown_paths[name].write_bytes(data)
        for name in expected:
            arms += 1
            path = shown_paths[name]
            out = Path(tmp) / f"{name}-pages.pdf"
            code, printed = _main(look, ["pages", str(path), "1", "2", "--out", str(out)])
            want = expected[name][:2]
            taken = ", ".join(str(n) for n in range(1, len(want) + 1))
            line = f"took out pages {taken} of {len(expected[name])} from '{path}' into '{out}' | bytes "
            if code != 0 or not printed.startswith(line) or not out.is_file():
                errors.append(f"pdf_look took no pages out of {name}: {printed!r}")
                continue
            if printed.strip() != line + str(out.stat().st_size):
                errors.append(f"pdf_look named a size other than the file it wrote for {name}: {printed!r}")
            _size, sizes, why = look.measure(str(out), time.monotonic() + 20)
            got = None if sizes is None else [[round(w, 3), round(h, 3)] for w, h in sizes]
            if got != want:
                errors.append(f"the pages taken out of {name} measure {got or why!r}, not {want}")
            errors += _shown_errors(look, name, path, out, shapes[name][1], len(want))
            if Path(str(out) + ".part").exists():
                errors.append(f"pdf_look left its unfinished file beside the pages of {name}")
        # A content stream whose `\r\n` after the word `stream` is split by the reader's window.
        arms += 1
        path = shown_paths["stream-at-edge"]
        out = Path(tmp) / "stream-at-edge-pages.pdf"
        code, printed = _main(look, ["pages", str(path), "1", "2", "--out", str(out)])
        if code != 0 or not printed.startswith(f"took out pages 1, 2 of 2 from '{path}' into '{out}' | bytes "):
            errors.append(f"pdf_look took no pages out of stream-at-edge: {printed!r}")
        else:
            errors += _shown_errors(look, "stream-at-edge", path, out, shapes["stream-at-edge"][1], 2)
        # A source named as the copy's unfinished file is refused before anything is written, and
        # is still there whole.
        arms += 1
        source = Path(tmp) / "same.pdf.part"
        source.write_bytes(shapes["tie"][0])
        code, printed = _main(look, ["pages", str(source), "1", "--out", str(Path(tmp) / "same.pdf")])
        if (code != 1 or printed.strip() != "Plumlayer was asked to write the pages over the file they come from."
                or not source.is_file() or source.read_bytes() != shapes["tie"][0]
                or (Path(tmp) / "same.pdf").exists()):
            errors.append(f"pdf_look did not refuse a source named as its unfinished file, leaving it whole: {printed!r}")
        # The source reached by a second name is the same file.
        arms += 1
        alias = Path(tmp) / "alias.pdf"
        try:
            os.link(shown_paths["tie"], alias)
        except OSError:
            alias = None
        if alias is not None:
            code, printed = _main(look, ["pages", str(shown_paths["tie"]), "1", "--out", str(alias)])
            if (code != 1 or printed.strip() != "Plumlayer was asked to write the pages over the file they come from."
                    or shown_paths["tie"].read_bytes() != shapes["tie"][0]):
                errors.append(f"pdf_look did not refuse to write over its source by a second name: {printed!r}")
        # An unfinished file this run did not make is left as it was by a refusal.
        arms += 1
        stale = Path(tmp) / "stale.pdf.part"
        stale.write_bytes(b"left by someone else")
        code, printed = _main(look, ["pages", str(paths["unknown-locked"]), "1", "--out", str(Path(tmp) / "stale.pdf")])
        if code != 0 or "| it is locked" not in printed or not stale.is_file() or stale.read_bytes() != b"left by someone else":
            errors.append(f"pdf_look's refusal took away or changed a file it did not make: {printed!r}")
        # Pages past the limit are refused before their parts are read in.
        arms += 1
        saved_limit = look.MAX_TAKEN_BYTES
        saved_read = look.Pdf.read
        stream_lengths = {len(d) for page in shapes["tie"][1].values() for d in page["contents"]}
        asked: list[int] = []

        def read(self, offset, length):
            asked.append(length)
            return saved_read(self, offset, length)

        look.MAX_TAKEN_BYTES = 1
        look.Pdf.read = read
        try:
            out = Path(tmp) / "limit-pages.pdf"
            code, printed = _main(look, ["pages", str(shown_paths["tie"]), "1", "2", "--out", str(out)])
        finally:
            look.MAX_TAKEN_BYTES = saved_limit
            look.Pdf.read = saved_read
        too_large = "the pages hold more than 90 MB"
        if (code != 0 or printed.strip() != f"took out no pages from '{shown_paths['tie']}' | {too_large}"
                or out.exists() or Path(str(out) + ".part").exists() or stream_lengths & set(asked)):
            errors.append(f"pdf_look did not refuse pages past its limit before reading them: {printed!r}")
        if look.MAX_TAKEN_BYTES != 90 * 1024 * 1024:
            errors.append(f"pdf_look's limit on the pages is {look.MAX_TAKEN_BYTES} bytes, not 90 MB")
        refusing = dict(paths, **{"group-without-pages": shown_paths["group-without-pages"]})
        for name, argv, reason in (
                ("unknown-locked", ["1"], "it is locked"),
                ("unknown-empty", ["1"], "it is empty"),
                ("unknown-not-a-pdf", ["1"], "it is not a PDF"),
                ("tie", ["3"], "it has only 2 pages"),
                # A damaged page list is never copied as pages.
                ("unknown-count-differs", ["1"], "its page count does not match its page list"),
                ("group-without-pages", ["2"], "its page list is damaged")):
            arms += 1
            out = Path(tmp) / f"{name}-refused.pdf"
            code, printed = _main(look, ["pages", str(refusing[name]), *argv, "--out", str(out)])
            if (code != 0 or printed.strip() != f"took out no pages from '{refusing[name]}' | {reason}" or out.exists()
                    or Path(str(out) + ".part").exists()):
                errors.append(f"pdf_look did not refuse the pages of {name} with {reason!r}: {printed!r}")
        for argv, what in ((["pages", str(paths["tie"]), "1"], "pages with no --out"),
                           (["pages", str(paths["tie"]), "--out", str(Path(tmp) / "x.pdf")], "no page numbers"),
                           (["pages", str(paths["tie"]), "0", "--out", str(Path(tmp) / "x.pdf")], "page 0"),
                           (["pages", str(paths["tie"]), "1", "2", "1", "2", "1", "--out", str(Path(tmp) / "x.pdf")],
                            "more than four pages"),
                           (["pages", str(paths["tie"]), "1", "--out", str(paths["tie"])], "the pages over their own file")):
            arms += 1
            before = paths["tie"].read_bytes()
            code, printed = _main(look, argv)
            if code != 1 or len(printed.strip().split("\n")) != 1 or paths["tie"].read_bytes() != before:
                errors.append(f"pdf_look did not refuse {what} in one line")
    return errors, arms


def fence_errors(plugin_path: Path, harness: Path) -> list[str]:
    """pdf_look and the two new files.py modes, run through _guard.py as run.sh runs them."""
    errors: list[str] = []
    scripts = plugin_path.resolve() / "scripts"
    if not (scripts / "pdf_look.py").is_file():
        return ["scripts/pdf_look.py is not there"]
    sys.path.insert(0, str(harness))
    try:
        import pdf_fixtures
    finally:
        sys.path.pop(0)
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp) / "home"
        runs = home / ".plumlayer" / "runs" / "setup" / "20260101-000000"
        runs.mkdir(parents=True)
        outside = Path(tmp) / "Jobs" / "Invented job"
        outside.mkdir(parents=True)
        drawing = outside / "Set.pdf"
        drawing.write_bytes(pdf_fixtures.cases()["classic-mixed"])
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))

        def run(*args: str) -> subprocess.CompletedProcess:
            return subprocess.run([sys.executable, "-E", "-s", "-B", "-X", "utf8", str(scripts / "_guard.py"), *args],
                                  capture_output=True, env=env, timeout=120)

        before = sorted(p.name for p in outside.iterdir())
        r = run("pdf_look.py", "look", str(drawing), "--out", str(runs / "look.txt"))
        if r.returncode != 0 or b"sorts as drawing" not in r.stdout or not (runs / "look.txt").is_file():
            errors.append(f"pdf_look through the guard did not read a PDF outside the runs folder: {r.stdout[-200:]!r} {r.stderr[-200:]!r}")
        r = run("pdf_look.py", "look", str(drawing), "--out", str(outside / "look.txt"))
        if r.returncode == 0 or (outside / "look.txt").exists():
            errors.append("pdf_look through the guard wrote its --out outside the runs folder")
        r = run("pdf_look.py", "pages", str(drawing), "1", "2", "--out", str(runs / "cover.pdf"))
        if r.returncode != 0 or not r.stdout.startswith(b"took out pages 1, 2 of 3 ") or not (runs / "cover.pdf").is_file():
            errors.append(f"pdf_look through the guard did not take pages out into the runs folder: {r.stdout[-200:]!r} {r.stderr[-200:]!r}")
        r = run("pdf_look.py", "pages", str(drawing), "1", "2", "--out", str(outside / "cover.pdf"))
        if r.returncode == 0 or (outside / "cover.pdf").exists() or (outside / "cover.pdf.part").exists():
            errors.append("pdf_look through the guard wrote pages outside the runs folder")
        (runs / "cover.pdf").unlink(missing_ok=True)
        listing = (sorted(p.name for p in outside.iterdir()), sorted(p.name for p in runs.iterdir()))
        r = run("files.py", "now")
        if r.returncode != 0 or not re.fullmatch(rb"now \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ \d{8}-\d{6}\r?\n", r.stdout):
            errors.append(f"files.py now printed {r.stdout!r}")
        (outside / "pages.txt").write_bytes(b"one\ntwo\nthree")
        r = run("files.py", "lines", str(outside / "pages.txt"))
        if r.returncode != 0 or not r.stdout.startswith(b"lines 3 "):
            errors.append(f"files.py lines counted {r.stdout!r} for three lines, the last with no line break")
        r = run("files.py", "lines", str(outside / "absent.txt"))
        if r.returncode != 1:
            errors.append("files.py lines did not refuse a file that is not there")
        if (sorted(p.name for p in outside.iterdir()), sorted(p.name for p in runs.iterdir())) != (
                listing[0] + ["pages.txt"], listing[1]):
            errors.append("files.py now or lines wrote a file")
        # A runner's own file: made once, holding what it was given, and never made a second time.
        mark = runs / "runners" / "none" / "A1.20260101-000000-0.txt"

        def make(target: Path, text: bytes) -> subprocess.CompletedProcess:
            return subprocess.run([sys.executable, "-E", "-s", "-B", "-X", "utf8", str(scripts / "_guard.py"),
                                   "files.py", "new", str(target)], input=text, capture_output=True, env=env,
                                  timeout=120)

        r = make(mark, b"begun\n")
        if r.returncode != 0 or not r.stdout.startswith(b"new ") or not mark.is_file() \
                or mark.read_bytes() != b"begun\n":
            errors.append(f"files.py new did not make a runner file holding `begun`: {r.stdout!r} {r.stderr[-200:]!r}")
        if mark.is_file():
            mark.write_bytes(b"begun\nended\npass: A1\n")
        r = make(mark, b"begun\n")
        if r.returncode != 1 or b"already there" not in r.stdout or not mark.is_file() \
                or mark.read_bytes() != b"begun\nended\npass: A1\n":
            errors.append(f"files.py new did not refuse a runner file already there, leaving it whole: {r.stdout!r}")
        r = make(outside / "mark.txt", b"begun\n")
        if r.returncode == 0 or (outside / "mark.txt").exists():
            errors.append("files.py new through the guard made a file outside the runs folder")
        if before != ["Set.pdf"]:
            errors.append("the fence fixture did not start as one PDF")
    return errors


def _tree(*folders: Path) -> dict[str, bytes]:
    """Every file under the folders, by path, with its bytes; a link by where it points."""
    found: dict[str, bytes] = {}
    for folder in folders:
        for path in sorted(folder.rglob("*")):
            if path.is_symlink():
                found[str(path)] = b"link " + os.fsencode(os.readlink(path))
            elif path.is_file():
                found[str(path)] = path.read_bytes()
    return found


def rows_errors(plugin_path: Path) -> tuple[list[str], int, bool]:
    """`files.py rows` run through _guard.py as run.sh runs it, with a home and a Claude Code folder of
    its own: (what went wrong, the cases run, whether the system let the check make a link)."""
    errors: list[str] = []
    scripts = plugin_path.resolve() / "scripts"
    cases = 0
    links = True
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp) / "home"
        runs = home / ".plumlayer" / "runs" / "scope" / "p1"
        runs.mkdir(parents=True)
        saved = home / ".claude" / "projects" / "p" / "tool-results"
        saved.mkdir(parents=True)
        outside = Path(tmp) / "Jobs"
        outside.mkdir()
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), CLAUDE_CONFIG_DIR=str(home / ".claude"))

        def run(*args: str) -> tuple[int, str]:
            r = subprocess.run([sys.executable, "-E", "-s", "-B", "-X", "utf8", str(scripts / "_guard.py"),
                                "files.py", "rows", *args], capture_output=True, env=env, timeout=120)
            return r.returncode, r.stdout.decode("utf-8", "replace").strip()

        rows = [{"subject": f"scopeItem:u1-{i}", "name": f"Invented item {i}", "trade": "09", "extra": i}
                for i in range(1, 4)]
        answer = {"rows": rows, "matched": 3, "truncated": True, "nextOffset": 3}
        blocks = saved / "toolu_01.txt"
        blocks.write_text(json.dumps([{"type": "text", "text": json.dumps(answer)}]), encoding="utf-8")
        grid = runs / "grid" / "page-000.json"
        grid.parent.mkdir()
        grid.write_text(json.dumps({"count": 2, "sheets": [{"sheetNumber": "A-1"}, {"sheetNumber": "A-2"}]}),
                        encoding="utf-8")
        top = runs / "list.json"
        top.write_text(json.dumps([{"id": "a"}, {"id": "b"}]), encoding="utf-8")
        two = runs / "recheck" / "page-000.json"
        two.parent.mkdir()
        two.write_text(json.dumps({"referenceRows": {"total": 1, "rows": [{"subject": "x"}]},
                                   "manualRows": {"total": 2, "rows": [{"subject": "y"}, {"subject": "z"}]}}),
                       encoding="utf-8")

        # A text block beside a block of another type: the rows are the text block's, never the blocks.
        mixed = saved / "toolu_02.txt"
        mixed.write_text(json.dumps([{"type": "image", "source": {"type": "base64", "data": ""}},
                                     {"type": "text", "text": json.dumps(answer)}]), encoding="utf-8")
        # Rows that carry a `type` of their own, one of them `text`, are rows and no content blocks.
        typed = runs / "typed.json"
        typed.write_text(json.dumps([{"type": "text", "text": "an invented description"}, {"type": "item", "id": "b"}]),
                         encoding="utf-8")
        # A row holding half of a character pair parses and cannot be written as UTF-8.
        lone = runs / "lone.json"
        lone.write_text('{"rows": [{"name": "good"}, {"name": "\\ud800"}]}', encoding="utf-8")

        # What it reads and writes when all is in order.
        ok = [
            ((str(blocks),), f"rows rows 3 bytes {blocks.stat().st_size} {blocks} matched 3 truncated true nextOffset 3"),
            ((str(mixed),), f"rows rows 3 bytes {mixed.stat().st_size} {mixed} matched 3 truncated true nextOffset 3"),
            ((str(typed),), f"rows - 2 bytes {typed.stat().st_size} {typed}"),
            ((str(grid),), f"rows sheets 2 bytes {grid.stat().st_size} {grid}"),
            ((str(top),), f"rows - 2 bytes {top.stat().st_size} {top}"),
            ((str(two),), f"rows referenceRows.rows 1; manualRows.rows 2 bytes {two.stat().st_size} {two}"),
        ]
        for args, wanted in ok:
            cases += 1
            code, out = run(*args)
            if code != 0 or out != wanted:
                errors.append(f"files.py rows printed {out!r} with exit {code}, where {wanted!r} is meant")
        written = runs / "rows" / "items.jsonl"
        cases += 1
        code, out = run(str(blocks), str(written), "subject", "name")
        lines = written.read_text(encoding="utf-8").splitlines() if written.is_file() else []
        if code != 0 or out != f"rows rows 3 {written} matched 3 truncated true nextOffset 3" or \
                [json.loads(line) for line in lines] != [{"subject": r["subject"], "name": r["name"]} for r in rows] or \
                any(list(json.loads(line)) != ["subject", "name"] for line in lines):
            errors.append(f"files.py rows with two fields wrote {lines!r} and printed {out!r}")
        chosen = runs / "rows" / "manual.jsonl"
        cases += 1
        code, out = run(str(two), str(chosen), "--list", "manualRows.rows")
        if code != 0 or out != f"rows manualRows.rows 2 {chosen}" or not chosen.is_file() or \
                chosen.read_text(encoding="utf-8").splitlines() != ['{"subject": "y"}', '{"subject": "z"}']:
            errors.append(f"files.py rows with --list manualRows.rows printed {out!r}")

        # Each refusal: exit 1, one line, nothing written anywhere.
        (outside / "answer.json").write_text(json.dumps(answer), encoding="utf-8")
        (outside / "kept.txt").write_bytes(b"the estimator's own file\n")
        big = runs / "big.json"
        big.write_bytes(b"[" + b" " * (4 * 1024 * 1024 - 1) + b"]")
        deep = runs / "deep.json"
        deep.write_bytes(b"[" * 100_000)
        latin = runs / "latin.json"
        latin.write_bytes(b'{"rows": [{"name": "caf\xe9"}]}')
        there = runs / "rows" / "there.jsonl"
        there.write_bytes(b"kept as it was\n")
        refusals = [
            ("two lists and no --list", (str(two), str(runs / "rows" / "a.jsonl")),
             "holds more than one list of rows (referenceRows.rows, manualRows.rows)"),
            ("a --list path the answer lacks", (str(two), str(runs / "rows" / "b.jsonl"), "--list", "sheets"),
             "holds no list of rows at sheets"),
            ("an answer outside both folders", (str(outside / "answer.json"),), "it reads only a file in the Plumlayer folder"),
            ("a file of 4 MB and one byte", (str(big),), "it is larger than 4 MB"),
            ("100,000 nested lists", (str(deep),), "as a Plumlayer answer"),
            ("bytes that are not UTF-8", (str(latin),), "as a Plumlayer answer"),
            ("a row that cannot be written as UTF-8", (str(lone), str(runs / "rows" / "lone.jsonl")), "as a Plumlayer answer"),
            ("a <to> already there", (str(top), str(there)), "it is already there"),
            ("a <to> outside the runs folder", (str(top), str(outside / "rows.jsonl")), ""),
        ]
        try:
            (runs / "source-link.json").symlink_to(outside / "answer.json")
            (runs / "rows" / "dest-link.jsonl").symlink_to(outside / "kept.txt")
        except (OSError, NotImplementedError):
            links = False
        if links:
            refusals += [
                ("a link in the runs folder to an answer outside it", (str(runs / "source-link.json"),),
                 "it reads only a file in the Plumlayer folder"),
                ("a <to> that is a link to a file outside the runs folder",
                 (str(top), str(runs / "rows" / "dest-link.jsonl")), "it is already there"),
            ]
        for what, args, wanted in refusals:
            cases += 1
            before = _tree(home, outside)
            code, out = run(*args)
            if code != 1 or len(out.splitlines()) != 1 or wanted not in out:
                errors.append(f"files.py rows did not refuse {what} in one line: exit {code}, {out!r}")
            if _tree(home, outside) != before:
                errors.append(f"files.py rows wrote a file on refusing {what}")
    return errors, cases, links


# --------------------------------------------------------------------------- the checks


def _texts(plugin_path: Path, marketplace_root: Path) -> tuple[dict[str, str], str | None, str, str]:
    skills = plugin_path / "skills"
    texts = {s: (skills / s / "SKILL.md").read_text(encoding="utf-8") for s in CHAIN_SKILLS}
    chain_path = skills / "project-setup" / "chain.md"
    chain = chain_path.read_text(encoding="utf-8") if chain_path.is_file() else None
    readme = (marketplace_root / "README.md").read_text(encoding="utf-8")
    checker = (plugin_path / "agents" / "sheet-checker.md").read_text(encoding="utf-8")
    return texts, chain, readme, checker


def _shown(name: str, errors: list[str], mutations: list[tuple[str, list[str]]], detail: str, result_cls):
    """A check's result: its own errors, plus one for each mutation its helper did not refuse."""
    missed = [label for label, got in mutations if not got]
    all_errors = errors + [f"the break {label!r} was not refused" for label in missed]
    text = f"{detail}; {len(mutations) - len(missed)} of {len(mutations)} breaks refused"
    if all_errors:
        text += " | " + "; ".join(all_errors)
    return result_cls(name, not all_errors, detail=text)


def _swap(texts: dict[str, str], skill: str, old: str, new: str) -> dict[str, str]:
    changed = dict(texts)
    if old not in changed[skill]:
        return {**changed, skill: changed[skill] + "\n<!-- the mutation found nothing to change -->"}
    changed[skill] = changed[skill].replace(old, new, 1)
    return changed


def check_chain_top(plugin_path: Path, marketplace_root: Path, result_cls):
    texts, _chain, _readme, _checker = _texts(plugin_path, marketplace_root)
    errors = top_errors(texts)
    moved = texts["scope-run"]
    section = _top_section(moved) or ""
    moved = moved.replace(section + "\n", "", 1)
    first = moved.find("\n## 1. ")
    moved = moved[:first] + "\n" + section + "\n" + moved[first:] if first >= 0 else moved
    mutations = [
        ("no arguments in learn-project", top_errors(_swap(texts, "learn-project", "Arguments: $ARGUMENTS\n", ""))),
        ("no session id in scope-run", top_errors(_swap(texts, "scope-run", "${CLAUDE_SESSION_ID}", "<id>"))),
        ("one word changed in drawing-upload", top_errors(_swap(texts, "drawing-upload", "pick up as its table", "pick up as the table"))),
        ("the section below the first step", top_errors({**texts, "scope-run": moved})),
        ("the pointer written after the Skill call", top_errors(_swap(
            texts, "project-setup", POINTER_BEFORE, "and the pointer once step 5's\n   Skill call returns."))),
        ("a journal taken over in any client", top_errors(_swap(
            texts, "project-setup", "Only where the pointer path", "Where the pointer path"))),
    ]
    return _shown("chain-top-section", errors, mutations,
                  "the chain section opens project-setup, drawing-upload, learn-project and scope-run alike, as "
                  "the first section and inside the first 14,000 characters, with the arguments, the session's pointer and "
                  "chain.md; setup writes the pointer before its first Skill call, and takes a journal over only where "
                  "the app gives the session an id", result_cls)


def check_chain_journal(plugin_path: Path, marketplace_root: Path, result_cls):
    texts, chain, _readme, _checker = _texts(plugin_path, marketplace_root)
    errors = journal_errors(texts, chain)
    base = chain or ""
    mutations = [
        ("no chain.md", journal_errors(texts, None)),
        ("the `ended:` line dropped", journal_errors(texts, base.replace("ended: <time>  ", "", 1))),
        ("the orientation wait bound dropped", journal_errors(texts, base.replace("up to 3 hours", "until it comes", 1))),
        ("a pick-up row dropped", journal_errors(texts, base.replace("| `stopped:` last |", "| stopped |", 1))),
        ("learn-project writes no `oriented:`", journal_errors(_swap(texts, "learn-project", "`oriented: <time>`", "a line"), chain)),
        ("scope-run writes no `ended:`", journal_errors(_swap(texts, "scope-run", "`ended: <time>`", "a line"), chain)),
        ("no row after the upload", journal_errors(texts, base.replace(
            "| `upload done:`, no `orient dispatch:` |", "| `orient dispatch:` written |", 1))),
        ("no row for a summary on disk", journal_errors(texts, base.replace(
            "| `orient dispatch:`, no `oriented:` and no `refused:` after it, the summary file there |", "| x |", 1))),
        ("the closed out row after the general one", journal_errors(texts, _swap_rows(base))),
        ("the first row that matches", journal_errors(texts, base.replace(
            "Otherwise exactly one row's stage matches the journal: take\nthat row.", "Take the first row that matches.", 1))),
        ("no `source:` line", journal_errors(texts, base.replace("source: <local path>", "sources: <local path>", 1))),
        ("drawing-upload writes no `source:`", journal_errors(_swap(
            texts, "drawing-upload", "`source: <local path> | <drawings, manual or left out> | <why>`", "the files"), chain)),
        ("a left-out file uploaded", journal_errors(texts, base.replace("A file marked left out is never uploaded.", "", 1))),
        ("a partial selection taken as whole", journal_errors(texts, base.replace(
            "1. No `sources done:` line", "1. No `source:` line", 1).replace("`source:` lines with no `sources done:` after them are passed over", "", 1))),
        ("the selection one line an append", journal_errors(_swap(
            texts, "drawing-upload", "append the whole selection in one append", "append one line per file"), chain)),
    ]
    return _shown("chain-journal", errors, mutations,
                  f"chain.md declares the {len(JOURNAL_LINES)} journal lines, each with the skill that writes it, "
                  f"{len(PICK_UP_ROWS)} rows of where to pick up, the 30 minute and 3 hour waits and the stop line, "
                  "and each skill names its own lines", result_cls)


def _swap_options(setup: str) -> str:
    found = YES_OPTION_RE.search(setup)
    if not found:
        return setup
    yes, no = found.group(0).split('\n- "No": ', 1)
    return setup.replace(found.group(0), '- "No": ' + no + "\n" + yes, 1)


def _swap_rows(chain: str) -> str:
    lines = chain.split("\n")
    general = next((i for i, l in enumerate(lines) if l.startswith("| `scope run:`, its ledger without")), None)
    closed = next((i for i, l in enumerate(lines) if l.startswith("| `scope run:`, its ledger with `phase")), None)
    if general is None or closed is None:
        return chain
    lines[general], lines[closed] = lines[closed], lines[general]
    return "\n".join(lines)


def check_scope_list_question(plugin_path: Path, marketplace_root: Path, result_cls):
    texts, _chain, _readme, _checker = _texts(plugin_path, marketplace_root)
    setup = texts["project-setup"]
    errors = question_errors(setup)
    mutations = [
        ("no first before yes", question_errors(_swap_options(setup))),
        ("an hour figure in yes", question_errors(setup.replace("It takes several hours.", "It takes about 6 hours.", 1))),
        ("an hour figure in words", question_errors(setup.replace("It takes several hours.", "It takes about six hours.", 1))),
        ("the keep-awake sentence dropped", question_errors(setup.replace(" Keep this computer on and awake until it\n  finishes.", "", 1))),
        ("the job line dropped", question_errors(setup.replace("- The job:", "- Job:", 1))),
        ("leave before the other files", question_errors(setup.replace("2. Read the other files", "2. Skip the other files", 1))),
        ("the scope run started in a later response", question_errors(setup.replace(SAME_RESPONSE_TAIL, "once the user answers", 1))),
    ]
    return _shown("scope-list-question", errors, mutations,
                  "setup asks whether to build the scope list, yes first and recommended, several hours and the "
                  "keep-awake sentence with no hour figure, four summary lines, the user told to leave after the "
                  "starter file and the other files, and the scope run started in the same response as setup's report",
                  result_cls)


def check_retired_session(plugin_path: Path, marketplace_root: Path, result_cls):
    texts, _chain, readme, _checker = _texts(plugin_path, marketplace_root)
    labelled = {**{f"skills/{k}/SKILL.md": v for k, v in texts.items()}, "README.md": readme}
    errors = retired_errors(labelled)
    mutations = [(f"{phrase!r} put back", retired_errors({"README.md": readme + f"\nIt {phrase}.\n"}))
                 for phrase in RETIRED_SESSION]
    return _shown("retired-session-wording", errors, mutations,
                  "no skill of the chain and not the README says the scope run wants a session of its own", result_cls)


def check_no_shell_steps(plugin_path: Path, marketplace_root: Path, result_cls):
    files = sorted([*(plugin_path / "skills").rglob("*.md"), *(plugin_path / "agents").glob("*.md")])
    errors: list[str] = []
    for f in files:
        errors += shell_errors(f.relative_to(plugin_path).as_posix(), f.read_text(encoding="utf-8"))
    broken = {
        "a date in a code span": "Note the time with `date -u +%Y-%m-%dT%H:%M:%SZ`.",
        "a sleep in a code span": "Wait with `sleep 10` between polls.",
        "sed in a code span": "Read your lines with `sed -n '1,12p' <path>`.",
        "awk in a code block": "```sh\nawk 'END{print NR}' pages.txt\n```",
        "ls in a code span": "Look with `ls reports/`.",
        "grep -h in a code span": "Take them with `grep -h '^closed |' reports/*.md`.",
        "sort after a pipe": "Take the union with `cat kinds/*.txt | sort -u`.",
        "a local command": "Read the lines with a local command.",
        "a local filter": "Read it with a local\nfilter on the prefix.",
    }
    mutations = [(label, shell_errors("fixture", text)) for label, text in broken.items()]
    clean = shell_errors("fixture", "Run `sh '<plugin root>/scripts/run.sh' files.py now` and `claude --version`, "
                                    "then `sorts as drawing` and the `date` field.")
    if clean:
        errors.append(f"a clean fixture was refused: {clean}")
    return _shown("no-shell-steps", errors, mutations,
                  f"{len(files)} skill and agent files tell no agent to run date, sleep, sed -n, awk, ls, grep -h or "
                  "sort, or a local command, filter or comparison", result_cls)


def check_setup_cover_read(plugin_path: Path, marketplace_root: Path, result_cls):
    texts, _chain, _readme, checker = _texts(plugin_path, marketplace_root)
    setup = texts["project-setup"]
    errors = cover_errors(setup, checker)
    mutations = [
        ("a second dispatch", cover_errors(setup + "\n```text\nsubagent_type: plumlayer:sheet-checker\n```\n", checker)),
        ("the project named", cover_errors(setup.replace("Project: none. Mode: pages.", "Project: <projectId>. Mode: pages.", 1), checker)),
        ("another reason", cover_errors(setup.replace("| local cover | none", "| local file | none", 1), checker)),
        ("a field lost", cover_errors(setup.replace("| 1 | none | none | local cover", "| 1 | none | local cover", 1), checker)),
        ("the checker writes", cover_errors(setup, checker.replace("since an empty one is refused", "after its one write", 1))),
    ]
    return _shown("setup-cover-read", errors, mutations,
                  "setup reads the cover through one sheet checker unit of two `local cover` lines with `Project: "
                  "none`, and the sheet checker holds it to no project read or write", result_cls)


def check_pdf_look(plugin_path: Path, marketplace_root: Path, result_cls):
    errors, arms = look_errors(plugin_path, marketplace_root / "harness")
    detail = (f"{arms} arms: 11 invented PDFs measured as the worker's reader measured them (a plain table, a "
              "packed table with packed pages, both styles at once, an update, crop boxes smaller and inherited, "
              "media boxes inherited and indirect, pages of 1100 and 1101 points, a tie, a crop box with no area) "
              "and 10 read as unknown with their reason (locked, damaged, empty, not a PDF, a stream with malformed decode parameters, a table pointing back "
              "at itself, a page list 40 deep, a part unpacking past 16 MB, more parts than the bound, a page count "
              "that does not match), a file raising any other error read as unknown with the batch going on, the printed lines and --out, three refusals and the overall bound; "
              "pages 1 and 2 taken out of each of the 11, built again with content of its own on every page, into a "
              "file of their own measuring as in place and showing the same content streams, resource names and "
              "turn as in place, and in place as built, a content stream whose line ending after `stream` is split "
              "by the read window taken out whole, six files refused their pages with the reason (a page count "
              "that does not match and a page group with no pages among them), a source named as the copy's "
              "unfinished file and one reached by a second name refused and left whole, a refusal leaving an "
              "unfinished file it did not make as it was, pages past the limit refused before their parts are "
              "read, the limit 90 MB, five commands refused in one line; bound: "
              "invented files, measured against the private corpus by hand")
    if errors:
        detail += " | " + "; ".join(errors)
    return result_cls("pdf-look", not errors, detail=detail)


def check_helpers_fenced(plugin_path: Path, marketplace_root: Path, result_cls):
    errors = fence_errors(plugin_path, marketplace_root / "harness")
    rows_found, rows_cases, links = rows_errors(plugin_path)
    errors += rows_found
    detail = ("pdf_look.py through _guard.py read a PDF outside the runs folder and was refused its --out there, "
              "and took its pages out into the runs folder and was refused them outside it; "
              "files.py now and lines printed their one line and wrote nothing; files.py new made a runner file "
              "holding `begun`, refused one already there leaving it whole, and refused a file outside the runs folder; "
              f"files.py rows in {rows_cases} cases with a home and a Claude Code folder of its own: the counts line "
              "for an answer Claude Code saved as content blocks, a grid page, a list at the top and two lists, two "
              "fields written in their order, one of two lists written by --list, and each refusal in one line with "
              "exit 1 and nothing written (two lists with no --list, a --list path the answer lacks, an answer outside "
              "both folders, 4 MB and one byte, 100,000 nested lists, bytes not UTF-8, a <to> already there, a <to> "
              "outside the runs folder"
              + (", a link in the runs folder to an answer outside it and a <to> linked to a file outside it)"
                 if links else "); the two link cases skipped, since this computer let the check make no link"))
    if errors:
        detail += " | " + "; ".join(errors)
    return result_cls("helpers-fenced", not errors, detail=detail)


RUNNING_NEEDS = (
    "- `started.txt`: the runners the lead has out",
    "`out <pass id> <session> <stamp>` appended in the same response as each runner dispatch",
    "`<session>` is this session's id, `${CLAUDE_SESSION_ID}`, or `none` where the client gives the session no id",
    "`<stamp>` is the second value `files.py now` prints, a dash, and the count `files.py lines` prints for this "
    "file just before the append, 0 where the file is not there yet, such as `20260131-140509-14`, so no two "
    "dispatches share one",
    "Then send, in one response, two tool calls together: the append of `out <pass id> <session> <stamp>`",
    "Send them in the same message, never one in a response of its own, so no compaction can fall "
    "between the line and the runner it names",
    "Where the dispatch comes back refused or failed, append that runner's `back` line at once",
    "files.py lines '<run folder>/started.txt'`, 0 where it says the file is not there",
    "A runner whose final message says its file was already there started nothing: append its `back` line and "
    "start it again with a new stamp",
    "append `back <pass id> <session> <stamp>` to `started.txt`",
    "- `runners/<session>/<pass id>.<stamp>.txt`: one runner's own file",
    "the runner starts nothing where the file is already there",
    "Mark: <run folder>/runners/<session>/<pass id>.<stamp>.txt, off the `out` line sent with this dispatch.",
    "find every runner file this session started with the Glob tool on `<run folder>/runners/<session>/`",
    "Judge each runner by the session that started it and by its runner file",
    "never by the ledger's unit lines and never by how long a runner that made its file has run",
    "counts as out all the same: append the `out` line it lacks, built off its name, and judge it as below. "
    "So a failed append never leads to a second dispatch.",
    "- Out under another session's id, or under `none` on a start of this skill with no memory in this "
    "conversation of having dispatched it: it is dead. Append its `back` line under this session's id",
    "- Out under this session's id, or under `none` after a compaction: read its runner file",
    "- `ended`: the runner has ended, and the lines after `ended` are its hand-back.",
    "the hand-back was acted on before the compaction: append the `back` line. Otherwise act on that "
    "hand-back now",
    "- `begun` and no `ended`: the runner is live until its hand-back arrives. Never dispatch its pass "
    "or its boundary again",
    "making that file is its first act and comes before any slow work",
    "give it ten minutes from the time its stamp names",
    "Until then, name the pass after `--running`, a boundary excepted, start nothing in its place, and "
    "decide nothing, whatever wakes you.",
    "Only where the file is still not there ten minutes after its stamp's time did the runner never start: "
    "append its `back` line",
    "with `--running` naming each pass whose runner that paragraph finds live",
    "lead_pass.py passes --plan '<run folder>/read-plan.md' --running '<pass id>,<pass id>'",
    "names the pass's summary file and, on its first line, the stamp of the dispatch it answers",
    "Act on the hand-back only where its stamp is the stamp of the pass's latest `out` line and no `back` line "
    "follows that `out` line. Skip any other: record nothing, say nothing, dispatch nothing",
    "neither starts a pass again nor stands in for the hand-back of the runner out now",
    "Recording a hand-back twice is never right.",
    "When its hand-back arrives, act on it only where its stamp is the stamp of the boundary's latest `out` line "
    "with no `back` line after it, and skip any other",
    "window: <n>   pass: <pass id>   stamp: <stamp>\nunits: <n>, verified <k>",
    "window: <n>   pass: boundary   stamp: <stamp>",
    "A boundary runner is never named after `--running`, which takes only the read plan's passes",
    "finished once the ledger carries the phase line its boundary appends",
    "run preconditions 4 to 7 and stage 2 again",
    "the `scope run:` line waits for the end of stage 2",
    "No line goes on the ledger before `run.json` is there",
    "written whole with the Write tool each time stage 2 runs, so a stage 2 run again replaces it and never "
    "holds a line twice",
    "each of its lines the ledger does not already carry",
    "write one `unplaced: <section code> <what stopped its placing>` line into `plan/before-run.txt`",
    "- `plan/before-run.txt`:",
)
RUNNING_RETIRED = (
    "a pass whose ledger carries a unit's `dispatch` line with no `verified` line for that unit",
    "`standing` 90 minutes", "'out <pass id>'", "has a runner that finished and wrote its summary",
    "append one `unplaced: <section code> <what stopped its placing>` line",
    "with no `--running`, since a resume has no", "a resume has no pass out",
    "appended before each runner dispatch",
    "Before each runner dispatch, in every window and the boundary runner's too, append",
    "- Out under `none`: it is live after a compaction",
    "wait once with `sh '<plugin root>/scripts/run.sh' lead_pass.py wait 60`", "never by how long it has run", "Where the file is still not there, the runner never started",
    "look again when the next hand-back wakes you", "runners/<pass id>-<stamp>.txt",
    "or that runner file holds `begun` and no `ended`, so the hand-back is an earlier dispatch's",
    "skip it where a `back` line already follows its `out` line",
)
RUNNER_FILE_NEEDS = (
    "### Your runner file",
    "Your first act, in every mode, before the ledger heal and before anything else, makes it holding `begun`:",
    "sh '<scripts path>/run.sh' files.py new '<mark>' <<'EOF'\nbegun\nEOF",
    "Where it prints that the file is already there, another start of this dispatch's file came first: start "
    "nothing, write nothing to that file, and make your final message the line it printed, and end.",
    "Your last act, in every ending, whatever your final message is (the hand-back the summary script "
    "printed, a refusal as printed, a `blocked:` line, or a stop), appends `ended` and then that final "
    "message whole to the same file",
    "Where your dispatch carries no `Mark:` line, write neither.",
    "Append it to your runner file after `ended`, as the section Your runner file says",
    "append it to your runner file after `ended`, as the section Your runner file says, return it, and end.",
    "Every final message of yours carries it, so the lead takes it from this dispatch alone",
    "the summary script prints it on the hand-back's first line when you pass it `--stamp`",
    "the boundary summary names it on its first line",
    "starts with the line `stamp: <stamp>`",
    "--out '<run folder>/reports/<pass-id>.md' --stamp '<stamp>'`",
    "window: <n>   pass: boundary   stamp: <stamp>",
    "window: <n>   pass: <pass id>   stamp: <stamp>\nunits: <n>, verified <k>",
)
RECHECK_NEEDS = (
    "Mark: <run folder>/runners/<session>/<pass id>.<stamp>.txt, off the `out` line sent with this dispatch.",
    "The `out` line and the dispatch go in one response, as stage 4 step 1 says.",
)


def _flat(text: str) -> str:
    return " ".join(text.split())


def _flat_swap(text: str, old: str, new: str) -> str:
    """The text with whitespace folded and its first `old` put as `new`, so a break holds across a line wrap."""
    flat = _flat(text)
    if _flat(old) not in flat:
        return flat + " <!-- the mutation found nothing to change -->"
    return flat.replace(_flat(old), _flat(new), 1)


def runner_file_errors(runner: str, recheck: str) -> list[str]:
    """The runner makes its own file first and appends `ended` with its final message last; the recheck names it."""
    flat_runner = _flat(runner)
    flat_recheck = _flat(recheck)
    errors = [f"scope-round-runner does not carry {need!r}" for need in RUNNER_FILE_NEEDS
              if _flat(need) not in flat_runner]
    errors += [f"recheck.md does not carry {need!r}" for need in RECHECK_NEEDS if _flat(need) not in flat_recheck]
    errors += [f"recheck.md still reads {old!r}" for old in RUNNING_RETIRED if _flat(old) in flat_recheck]
    section = flat_runner.find("### Your runner file")
    if section < 0 or flat_runner.find("## Pass mode") < section:
        errors.append("scope-round-runner does not keep its runner file section before pass mode")
    if "files.py append '<mark>'" in flat_runner:
        errors.append("scope-round-runner still makes its runner file with append, which never refuses a file already there")
    return errors


def stamp_errors(plugin_path: Path) -> list[str]:
    """The summary script prints the dispatch's stamp on the hand-back's first line, and nothing without one."""
    source = plugin_path / "scripts" / "pass_summary.py"
    spec = importlib.util.spec_from_file_location("pass_summary_stamp", source)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as e:
        return [f"cannot import pass_summary.py: {e}"]
    if "args.stamp)" not in source.read_text(encoding="utf-8") or '"--stamp"' not in source.read_text(encoding="utf-8"):
        return ["pass_summary.py takes no --stamp onto its hand-back"]
    data = {"verified": [], "skipped": {}, "dispatchCount": {}, "stopped": {}, "notes": [],
            "notesByKind": {"anomaly": 0, "overlap": 0, "deviation": 0, "kinds": 0}}
    errors = []
    try:
        stamped = module.hand_back_lines(data, {"units": []}, 1, "A1", Path("reports/A1.md"), None, "20260131-140509-3")
        plain = module.hand_back_lines(data, {"units": []}, 1, "A1", Path("reports/A1.md"), None)
    except TypeError as e:
        return [f"pass_summary.py's hand-back takes no stamp: {e}"]
    if stamped[0] != "window: 1   pass: A1   stamp: 20260131-140509-3":
        errors.append(f"the stamped hand-back's first line reads {stamped[0]!r}")
    if plain[0] != "window: 1   pass: A1" or stamped[1:] != plain[1:]:
        errors.append(f"the hand-back with no stamp changed: {plain[:2]!r}")
    return errors


def running_errors(scope_run: str) -> list[str]:
    flat = _flat(scope_run)
    errors = [f"scope-run does not carry {need!r}" for need in RUNNING_NEEDS if _flat(need) not in flat]
    errors += [f"scope-run still reads {old!r}" for old in RUNNING_RETIRED if _flat(old) in flat]
    stage2 = flat.find("## 2. Orientation")
    stage3 = flat.find("## 3. The read plan")
    append = flat.find("append `scope run: <run folder> <time>` to the journal")
    if not (0 <= stage2 < append < stage3):
        errors.append("scope-run does not journal `scope run:` at the end of stage 2")
    return errors


def check_scope_pass_running(plugin_path: Path, marketplace_root: Path, result_cls):
    texts, _chain, _readme, _checker = _texts(plugin_path, marketplace_root)
    run = texts["scope-run"]
    runner = (plugin_path / "agents" / "scope-round-runner.md").read_text(encoding="utf-8")
    recheck = (plugin_path / "skills" / "scope-run" / "recheck.md").read_text(encoding="utf-8")
    errors = running_errors(run) + runner_file_errors(runner, recheck) + stamp_errors(plugin_path)

    def broken(old: str, new: str) -> list[str]:
        return running_errors(_flat_swap(run, old, new))

    def runner_broken(old: str, new: str) -> list[str]:
        return runner_file_errors(_flat_swap(runner, old, new), recheck)

    mutations = [
        ("no record of runners out", broken("- `started.txt`: the runners the lead has out", "- `started.txt`:")),
        ("no session on the record", broken("Judge each runner by the session that started it",
                                            "Judge each runner by its unit lines")),
        ("a live runner dispatched again", broken(
            "the runner is live until its hand-back arrives. Never dispatch its pass or its boundary again",
            "the runner may be stuck")),
        ("another session's runner waited on", broken(
            "conversation of having dispatched it: it is dead.", "conversation of having dispatched it: wait for it.")),
        ("a timer put back", broken("never by how long a runner that made its file has run",
                                    "never by how long a runner that made its file has run; at `standing` 90 minutes it is dead")),
        ("a boundary after --running", broken("A boundary runner is never named after `--running`",
                                              "A boundary runner is named after `--running`")),
        ("stage 2 skipped on a resume", broken("run preconditions 4 to 7 and stage 2 again", "go on")),
        ("`scope run:` at precondition 3", broken(
            "On a chain, once that copy's line has come back, append `scope run: <run folder> <time>` to the journal",
            "On a chain, once that copy's line has come back, say so")),
        ("`unplaced:` on the ledger before run.json", broken(
            "write one `unplaced: <section code> <what stopped its placing>` line into `plan/before-run.txt`",
            "append one `unplaced: <section code> <what stopped its placing>` line")),
        ("held lines appended twice", broken("each of its lines the ledger does not already carry", "each of its lines")),
        ("the `out` line in a response of its own", broken(
            "Send them in the same message, never one in a response of its own,",
            "Send the append first and the dispatch in the next response,")),
        ("the dispatch without its runner file", broken("Mark: <run folder>/runners/<session>/<pass id>.<stamp>.txt, off the `out` line sent with this dispatch.", "")),
        ("a hand-back on disk left unread", broken(
            "- `ended`: the runner has ended, and the lines after `ended` are its hand-back.",
            "- `ended`: the runner has ended; wait for its hand-back.")),
        ("a never-started runner waited on forever", broken(
            "did the runner never start: append its `back` line", "wait again")),
        ("a starting runner's pass offered again", broken(
            "name the pass after `--running`, a boundary excepted, start nothing in its place,", "")),
        ("the resume listing with no --running", broken(
            "with `--running` naming each pass whose runner that paragraph finds live",
            "with no `--running`, since a resume has no pass out")),
        ("stage 4's listing with no --running", broken(
            "lead_pass.py passes --plan '<run folder>/read-plan.md' --running '<pass id>,<pass id>'",
            "lead_pass.py passes --plan '<run folder>/read-plan.md'")),
        ("the no-file wait cut to a minute", broken("give it ten minutes from the time its stamp names",
                                                     "give it one minute")),
        ("a decision on a hand-back wake", broken("and decide nothing, whatever wakes you.", "")),
        ("a runner file with no `out` line passed over", broken(
            "counts as out all the same: append the `out` line it lacks, built off its name, and judge it as below.",
            "is left alone.")),
        ("runner files not looked for", broken(
            "find every runner file this session started with the Glob tool on `<run folder>/runners/<session>/`",
            "read the runner files the `out` lines name")),
        ("two dispatches sharing one file", broken(
            "a dash, and the count `files.py lines` prints for this file just before the append, 0 where the file is "
            "not there yet, such as `20260131-140509-14`, so no two dispatches share one",
            "such as `20260131-140509`")),
        ("a hand-back taken without its stamp", broken(
            "Act on the hand-back only where its stamp is the stamp of the pass's latest `out` line and no `back` "
            "line follows that `out` line.", "Act on the hand-back of the pass.")),
        ("a hand-back judged by the latest runner file", broken(
            "Act on the hand-back only where its stamp is the stamp of the pass's latest `out` line and no `back` "
            "line follows that `out` line.",
            "Act on the hand-back only where no `back` line follows the pass's latest `out` line and its runner file "
            "holds `ended`.")),
        ("an earlier dispatch's hand-back acted on", broken("Skip any other: record nothing, say nothing, dispatch nothing,",
                                                            "")),
        ("a boundary hand-back taken twice", broken(
            "act on it only where its stamp is the stamp of the boundary's latest `out` line with no `back` line "
            "after it, and skip any other, as step 3 says.", "")),
        ("the hand-back shape without its stamp", broken(
            "window: <n>   pass: <pass id>   stamp: <stamp>\nunits: <n>, verified <k>",
            "window: <n>   pass: <pass id>\nunits: <n>, verified <k>")),
        ("the runner sums with no stamp", runner_broken(" --stamp '<stamp>'`", "`")),
        ("a refusal sent with no stamp", runner_broken("starts with the line `stamp: <stamp>`", "is sent as it is")),
        ("the boundary summary with no stamp", runner_broken(
            "window: <n>   pass: boundary   stamp: <stamp>", "window: <n>   pass: boundary")),
        ("a refused start not started again", broken(
            "A runner whose final message says its file was already there started nothing: append its `back` line and "
            "start it again with a new stamp.", "")),
        ("the runner writes `begun` late", runner_broken(
            "before the ledger heal and before anything else, makes it holding `begun`:",
            "after its pass brief, makes it holding `begun`:")),
        ("the runner ends with nothing on disk", runner_broken(
            "Your last act, in every ending,", "Your last act, where the summary script printed a hand-back,")),
        ("the runner file made with append", runner_broken(
            "files.py new '<mark>'", "files.py append '<mark>'")),
        ("the runner goes on over a file already there", runner_broken(
            "start nothing, write nothing to that file, and make your final message the line it printed, and end.",
            "append to it and go on.")),
        ("the recheck dispatch without its runner file", runner_file_errors(runner, _flat_swap(recheck, "Mark: <run folder>/runners/<session>/<pass id>.<stamp>.txt, off the `out` line sent with this dispatch.", ""))),
    ]
    return _shown("scope-pass-running", errors, mutations,
                  "the lead stamps each runner by the time and the count of `started.txt`, sends its `out` line and "
                  "its dispatch in one response, and on a resume judges each runner by `started.txt` and every "
                  "runner file of the session: another session's is dead, a file with no `out` line is out, an "
                  "`ended` file is a hand-back on disk, a `begun` file is live, and no file is a runner that never "
                  "started only ten minutes after its stamp, decided on no wake; a hand-back is acted on only where "
                  "its stamp is the pass's latest `out` with no `back` after it, the summary script printing the "
                  "stamp on its first line; the runner makes its own file once and refuses a file already there; a resume lists "
                  "with `--running` naming the live ones, with no boundary after `--running`; nothing reaches the "
                  "ledger before `run.json`, held lines go on once each, a resume with no phase line runs stage 2 "
                  "again, and a chain journals the scope run only once stage 2 is done",
                  result_cls)


CHECKS = (check_chain_top, check_chain_journal, check_scope_list_question, check_retired_session,
          check_no_shell_steps, check_setup_cover_read, check_pdf_look, check_helpers_fenced,
          check_scope_pass_running)
