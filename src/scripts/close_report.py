"""
close_report.py: write a scope run's closing report off its run folder.

A scope run goes from its read plan to its end on its own, so everything the estimator hears about
it comes at the end, in one file, `<run folder>/closing-report.md` (Audience: user), with a short
version the lead says in the session. The lead never holds a whole run's notes: this script decides
which notes appear, in what order and with what dedupe, and every id it would print becomes a name
by copy, never by a model's retelling.

Two modes:

    sh run.sh close_report.py ids '<run folder>' --project <projectId>

        Reads the ledger and the run folder and writes `<run folder>/reports/close-ids.txt`
        (Audience: agent), the calls one fresh copy agent makes, one per line:

            <file name> <verb> <arguments as one JSON object>

        Each response goes byte for byte to `<run folder>/plan/close/<file name>`. The calls: the
        project's Question counts (`list_questions` with `limit: 0`), a fresh package list, the
        project's kinds of code with their trades (`list_definition_kinds`), the general
        requirements package where `plan/packages.json` names one, the index's
        `codeNoLocation` and `codeOnlyOnReplacedPages` rows where the last `phase: index built`
        line counts any, the exclusion rows' names and removals (EXCLUSION_CALLS: the name entries
        holding ` - by ` and ` - Not in Contract`, and two full pages of `scopeItemRetraction`
        entries), the Questions a note names, or a report of a read of a recheck sheet the
        run skipped says it raised, in batches of 20 (`questionIds`), and one
        `search(subject:, predicate: "name")` per row subject a note names, or a row on a sheet
        the recheck skipped carries, that the `names/` files cannot name, the recheck's first. At
        most MAX_IDS ids are looked up in all, and a Question is never looked up one by one. It
        prints one line counting the calls.

    sh run.sh close_report.py write '<run folder>' [--delivery-plan '<plan file>'] [--stopped '<why>']

        Writes `<run folder>/closing-report.md` whole and prints the short version, under
        SHORT_CAP characters, ending with the file's path. `--stopped` heads the file as a run
        that stopped early and why; the run is not closed. A report written again keeps the time
        a finished report first named, so a run closed out and then reopened to read again what
        the estimator asked for keeps its finish, and the report says under its first paragraph
        `Read again at your request: <names>.`, naming each unit whose latest asked-for read
        settled (`plan_inventory.served_reads`). It carries no date, since no ledger line does.
        It never refuses for want of an input: each section says what is not available and why,
        a file in the wrong shape included, and a section that fails says which and why while
        every other section is written.

What the run could not do is one collection, `gaps`, and the report's `What I could not read` and
the short version's two counts of it, `Read and not confirmed` (the units skipped or asked for)
and `Could not read` (everything else), are printed from it, so the two never disagree. It holds
every skipped unit with the reason off its last read and what that read may have left off the
scope list, every sheet the recheck skipped with its
rows named under the recheck, every unit the estimator asked to read again that was not read again
before the report, a schedule sheet skipped in window 1 with the
sentence that later sheets may be less complete for it, every `unread` note of every window
whatever its clause, every scanned sheet or part not read from its picture, every sheet its
latest report says was read from its text alone, every kind of index
leftover, the sheets left out at the start or by the delivery's plan, every manual section no
review could read, every entry of a verified review's or manual part's `sections not checked:` and
`families not checked:` lines, every standard line whose condition a review found after the line
was written or left, every word a review could not search, every window 3 unit whose pages read are
not known (its report written from the record, or no report of its last read on file), every read
whose trades are not known, every deviation note of a window boundary, and every other deviation
note with no `, read <k>` ending except the runner's three that report no failure (a check split
over several calls, a read again granted or taken back, a go on given) and a boundary's names taken off the record
so its scan could run, which the detail part names. It holds too, once for the run, each way the
general notes that state only a standard reached no row, off `general_notes.findings`: the sheets
whose reading was not confirmed, the notes written down in no usable form, the sheets read by a version
before the readers named them, the notes on pages with no sheet number and the notes that match
no package's trade, each by sheet number and standard. To look at names each note a standard lines
unit left off rows and each one a manual part did not reach, off the unit's own verified report,
by its package, sheet and standard. Each entry is told apart by what it is about,
its unit, read, file, section and pages, never by the sentence it prints, except that a manual
section's sentence, which names its pages, is printed once however many entries read it. Where the
list names a skipped sheet or package part of windows 1 to 3, it ends with one line, no entry of
the collection, saying what to type to have one read again (`read_again_line`).

A note is classified only by the whole shape its producer writes, the patterns beside each
producer's name below the imports, never by a few words inside it. A note of a kind the report
reads that matches no shape is printed under To look at in its own words.

Where each figure and sentence comes from (each unit counted once, off its latest `verified` line):

    | In the report                       | Its durable source                                              |
    |-------------------------------------|-----------------------------------------------------------------|
    | set label                           | `run.json` `label`                                              |
    | started                             | `phase: reading started <UTC>`; an older ledger's plan line has |
    |                                     | no time, so how long it took is said as not known               |
    | finished                            | the time the first finished report was written, kept after      |
    | sheets read of the total            | windows 1 and 2 units verified ok (not a repeated lines unit),  |
    |                                     | over `inventory.json` `sheets`                                  |
    | manual pages read                   | the `spans read:` lines of the reader-written report of a       |
    |                                     | window 3 unit's latest read verified ok, where the report check |
    |                                     | holds it whole, each span held to the unit's planned spans off  |
    |                                     | the window 3 `read-plan.md`, so a section the reader left       |
    |                                     | unread adds no page; a restored report, or none on file, is     |
    |                                     | said as pages not known. A part of a package deleted since,     |
    |                                     | which `read-plan.md` no longer carries, is held to the spans    |
    |                                     | `plan/window-3.json` kept for it, and its pages are said for    |
    |                                     | the package by the name that file kept, as no longer on the job |
    | planned, finished, not started      | `plan/window-1.json`, `plan/window-2.json` and the window 3     |
    |                                     | `read-plan.md`, each unit reconciled against the ledger         |
    | every sheet and page read and       | said only where every window is planned, every planned unit     |
    | checked                             | verified ok, `phase: window 3 complete` is on the ledger and    |
    |                                     | the collection of what could not be done is empty               |
    | items added, by trade               | `trades/<pass>.txt` `trade` lines of each unit, the pass its    |
    |                                     | latest `verified` line names, whatever its result, the set      |
    |                                     | whole; never the `names/` files or a `pass:` line's `created`   |
    | items updated, Questions, replies   | each unit's latest `verified` line: `updated` (windows 1 to 3), |
    |                                     | `questions`, `replied` (windows 1 to 3 and r)                   |
    | items combined                      | window 3 `anomaly` notes in SAME_WORK_RE's shape, `combined`    |
    | skipped units and their reason      | the `unread ... not read again` note, and the notes of the      |
    |                                     | unit's latest read ending `, read <k>`, by the REASONS check    |
    |                                     | named right after the sheet (after `report`, the report check's |
    |                                     | part it names), otherwise in the note's own words; what may be  |
    |                                     | missing by MISSING, or NOT_CONFIRMED where none is named; each  |
    |                                     | named as `lead_pass.py skipped` names it alone (`unit_name`,    |
    |                                     | `manual_name`); the line to type to have one read again         |
    | units read and not confirmed, and   | the collection's entries for skipped units and units asked for, |
    | everything else, in the short       | counted apart, by kind (UNIT_KINDS); What went wrong counts the |
    | version and What went wrong         | skipped units, whatever their last read ended in                |
    | read again at his request           | each unit whose latest `read again granted for read <n>` note's |
    |                                     | read settled, with no date; one asked for and neither verified  |
    |                                     | ok nor skipped since is in the collection, and a skipped unit   |
    |                                     | whose ask was taken back says so                                |
    | scanned parts not read              | `anomaly` notes carrying `not read from the picture:`           |
    |                                     | at its place, the whole note in PICTURE_RE's shape; and each    |
    |                                     | sheet whose latest whole report gives a scanned page and does   |
    |                                     | not say it was read from the picture (`text_only_sheets`). A    |
    |                                     | sheet is named once: a part's note is said inside its sheet's   |
    |                                     | text-alone entry, and a skipped sheet says both inside its own  |
    |                                     | entry and gets no second line                                   |
    | other unread pages, files, sections | `unread` notes of any clause                                    |
    | left out of the read plan           | `plan/window-1.json` `excluded` keys and `exclude` reasons      |
    | left by the delivery's plan         | `plan/window-1.json` `leftByPlan` keys                          |
    | manual sections and pages not read  | window 3 `read-plan.md` `## Manual sections not read`, window 3 |
    |                                     | `anomaly` notes in SECTION_NOT_READ_RE's shape, window 3        |
    |                                     | `unread section` notes; a manual part's section off the report  |
    |                                     | of its latest read verified ok where that report is on file and |
    |                                     | whole, and otherwise off the part's latest anomaly for it, with |
    |                                     | the plan's pages; one sentence for one section printed once     |
    | words not searched                  | window 3 `anomaly` notes in UNSEARCHED_RE's shape               |
    | a review's bounds reached           | window 3 `anomaly` notes in BOUND_REACHED_RE's shape            |
    | standard lines not written,         | a skipped window 3 unit, by its read plan line: a standard      |
    | headings and order not settled      | lines unit, or a review                                         |
    | standard lines found later, in the  | window 3 `anomaly` notes in FOUND_LATER_RE's shape              |
    | collection                          |                                                                 |
    | sections and families a review or a | the `sections not checked:` and `families not checked:` lines   |
    | manual part did not check, in the   | of the reader-written report of each window 3 review's and      |
    | collection                          | manual part's latest read verified ok, where the report check   |
    |                                     | holds it whole, each entry by the shapes beside the reviewer's  |
    |                                     | and the manual reader's names, an entry in none in its own words|
    |                                     | and two reasons for one section both; a review's `not read` or  |
    |                                     | `not known` entry for a section of its package already named as |
    |                                     | a part's gap, a part's anomaly or a plan omission is that gap,  |
    |                                     | named once, there; the owner's work once a package's section    |
    | packages that took an item after    | window 3 `anomaly` notes in OTHER_PACKAGE_RE's shape, the item's|
    | their own review                    | trade through `plan/packages.json`, the note's own place on the |
    |                                     | ledger after that package's review's latest `verified` line     |
    |                                     | reading ok, however the writing review ended                    |
    | pages not known, trades not known   | `deviation` notes in RESTORED_RE's shape, the report check over |
    |                                     | each verified window 3 unit's report, and `anomaly` notes in    |
    |                                     | TRADES_NOT_KNOWN_RE's shape, by unit and read                   |
    | what the index left uncited         | every kind on the last `phase: index built` line                |
    | Questions by trade                  | `plan/close/questions.json` (`list_questions`, `status: "all"`, |
    |                                     | `limit: 0`): the open counts (`openTradeCounts` and the two     |
    |                                     | beside it), or every Question where the copy has none           |
    | trade names                         | `plan/close/packages.json`, else `plan/packages.json`           |
    | to look at                          | `anomaly` notes that landed on no Question or reply, `grain`,   |
    |                                     | `door` and `overlap` notes, `created subjects` deviations,      |
    |                                     | `not written:` and `not needed:` notes, each `not written:`     |
    |                                     | entry while it is outstanding (below), and every note of these  |
    |                                     | kinds in no shape here, in its own words                        |
    | exclusions that name someone with   | `plan/close/exclusion-names-by.json` and                        |
    | no package on this job              | `exclusion-names-nic.json` (each row's newest name entry, one   |
    |                                     | no entry there supersedes), less the rows whose newest entry of |
    |                                     | `exclusion-retractions-000.json` and `-001.json` reads          |
    |                                     | `retracted: true`; listed where the name's party, as            |
    |                                     | `unit_report.exclusion_party` reads it, is neither fixed nor a  |
    |                                     | package's name on `plan/close/packages.json`; said as possibly  |
    |                                     | incomplete where an answer counts more entries than its pages   |
    |                                     | hold, a name is cut, or a file is missing; with no              |
    |                                     | `plan/close/packages.json` nothing is listed. A row renamed     |
    |                                     | out of both name forms keeps its last name in them here         |
    | general notes left or not compared  | each standard lines unit's and manual part's report of its      |
    |                                     | latest read verified ok, and that read's `anomaly` notes in     |
    |                                     | GENERAL_NOTE_NOT_REACHED_RE's shape                             |
    | names for ids                       | `names/*.txt`, `plan/close/name-*.json`,                        |
    |                                     | `plan/close/questions-named-*.json`                             |
    | package changes                     | `reports/fold.md` through `fold_report.read_report`, the        |
    |                                     | `amended:` lines as made and each `amending:` line no `amended:`|
    |                                     | line of its text follows as started and not confirmed, the      |
    |                                     | `unplaced:` lines, `plan/close/general-requirements.json`,      |
    |                                     | `onNoPackage` of `plan/close/packages.json`                     |
    | the recheck                         | `recheck.report_lines` over `--delivery-plan`, where the ledger |
    |                                     | carries `phase: recheck complete`                               |
    | still open                          | `plan/close/leftover-*.json`                                    |
    | what went wrong                     | `short:` lines, `repaired:` lines, blocked and interrupted      |
    |                                     | reads, `verified` lines reading mismatch                        |
    | packages an addendum did not review | window 3 `read-plan.md` `## Nothing read for`                   |
    | the items the manual parts left,    | each package's saved list `reports/<review>-items.txt` and the  |
    | under to look at                    | `left by the parts:` outcomes of its first review's latest read |
    |                                     | verified ok, replaced item by item by its second review's       |
    |                                     | (`item_looks`); a part's `not written:` note the list pairs     |
    |                                     | with an item that took an outcome other than gone is left out   |
    | items the manual parts left in a    | window 3 `deviation` notes `wording left reasons: <item>`       |
    | shape their rules do not give, in   | (LEFT_REASON_NOTE_RE), by package, each item once in the note's |
    | the detail part                     | own words                                                       |
    | newly defined                       | `kinds` notes and boundary `kinds declared` notes               |
    | schedules and legends on no trade,  | `plan/close/kinds.json` (`list_definition_kinds`): each kind    |
    | under what could not be read        | with no `belongsToTrade` and a `codeCount` above 0; the list    |
    |                                     | said as not read where the copy is missing or in no shape       |

A `not written:` entry is outstanding until a later read of its unit verified ok says it was written
or not needed: the entries kept are those of the unit's latest read that verified ok, which noted
again each one it still did not write, and of every read after it; a unit with no read verified ok,
a skipped unit among them, keeps every entry any read of it named.

Exit codes:
  0  written (ids: the calls file; write: the report file), one or more lines on stdout.
  1  write mode: the report file could not be written; one line on stdout says why, and the lead
     says no short version.
  2  argparse rejected the invocation.

Grounding role: reads files and copies byte values. It reads no record; the copy agent does.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import app  # noqa: E402
import fold_report  # noqa: E402
import general_notes  # noqa: E402
import ledger as ledger_script  # noqa: E402
import pass_summary  # noqa: E402
import plan_inventory  # noqa: E402
import unit_report  # noqa: E402

REPORT_NAME = "closing-report.md"
CALLS_NAME = "close-ids.txt"
CLOSE_FOLDER = ("plan", "close")
# The close's copy of the project's kinds of code, each with its trade and its count of codes.
KINDS_NAME = "kinds.json"
MAX_IDS = 50
QUESTIONS_PER_CALL = 20
SHORT_CAP = 3000
SHORT_NAMED = 5
# How a drawing file is told from another that prints the same first and last sheet.
FILE_PLACES = ("first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth")
GENERAL_REQUIREMENTS_CODE = "01 11 13"
QUESTIONS_TITLE = "Every Question on the project, open and closed, by trade"
OPEN_QUESTIONS_TITLE = "Open Questions, by trade"
FINISHED_MARK_RE = re.compile(r"^<!-- finished (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ) -->$")
STARTED_RE = re.compile(r"^phase: reading started (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)$")

_UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
QUESTION_ID_RE = re.compile(rf"question:proj-{_UUID}:{_UUID}")
REPLY_ID_RE = re.compile(rf"clm-{_UUID}")
SUBJECT_RE = re.compile(r"scopeItem:[^\s,;|()\"']+")
# Where an anomaly landed, as its last words: on a Question or a reply it is on a trade's page and is
# counted, never printed.
LANDED_RE = re.compile(rf", (?:Question {QUESTION_ID_RE.pattern}|reply (?:{QUESTION_ID_RE.pattern}|{REPLY_ID_RE.pattern}))$")
ENDING_RE = re.compile(r", (?:sheet reading|run only)$")
# A retire unit of the recheck, which checks items for retiring rather than reading a sheet.
RETIRE_UNIT_RE = re.compile(r"-rt-[1-9][0-9]*$")


def _shape_of(producer) -> re.Pattern:
    """A producer's clause, whole, as a pattern: its unit as group 2 and its read as group 1."""
    text = re.escape(producer("\x01", "\x02"))
    return re.compile("^" + text.replace("\x02", "([1-9][0-9]*)", 1).replace("\x01", r"(\S+)", 1) + "$")


# Each note shape this script classifies, whole, as its producer writes it. A note is classified only
# where it matches a shape whole; a note of a kind the report reads that matches none is printed
# under To look at in its own words. The producer of each is named beside it.
#   unit_report.py `touched`, its note that a read's trades are not known:
TRADES_NOT_KNOWN_RE = _shape_of(unit_report.unknown_touched_note)
#   scope-reader and scope-vocabulary-reader, their `pages unread:` words copied onto `anomalies:`:
PICTURE_RE = re.compile(r"^(\S+) p([1-9][0-9]*) not read from the picture: (.+), run only$")
#   scope-reviewer and scope-manual-reader, a section on the dispatch they did not read:
SECTION_NOT_READ_RE = re.compile(r"^section (\S+) not read: (.+), run only$")
#   scope-reviewer, a search the rate limit refused on its fifth send:
UNSEARCHED_RE = re.compile(r"^unsearched (.+), refused by the rate limit five times, run only$")
#   scope-reviewer, two rows carrying the same work, one retired (`combined`) or neither:
SAME_WORK_RE = re.compile(
    r"^\S+ p[1-9][0-9]* same work: (.+ and .+, .+, (?:combined|left for the estimator(?:\W.*)?)), run only$"
)
#   the runner, each entry of a review's or a manual part's `not written:` line, copied whole:
NOT_WRITTEN_RE = re.compile(r"^not written: ([^|]+?) \| ([^|]+?) \| ([^|]+?) \| ([^|]+)$")
#   the runner, an `owed:` answer saying a failed claim of an earlier read is not needed, copied whole:
#   (a `- ` or `* ` the reader's report listed the answer under comes along in the copy)
NOT_NEEDED_RE = re.compile(r"^not needed: (?:[-*] )?check read [1-9][0-9]* failed: (.+), read [1-9][0-9]* \| not needed, (.+)$")
#   the runner, a general note a standard lines unit or a manual part named nowhere after it was
#   sent back once, as the report check printed it (unit_report.GENERAL_NOTE_NOT_REACHED):
GENERAL_NOTE_NOT_REACHED_RE = re.compile(r"^general note not reached: ([^|]+?) p([1-9][0-9]*) \| standard: (.+)$")
#   names_scan.py, the two overlap shapes it writes:
OVERLAP_PAIR_RE = re.compile(r"^(.+) in (\S+) and (\S+)$")
OVERLAP_SCAN_RE = re.compile(r"^scan read [0-9]+ new item names, every unit of [0-9]+ in [0-9]+ passes$")
#   the boundary runner, its two kinds notes:
KINDS_NOT_WRITTEN_RE = re.compile(r"^named not written \S+$")
KINDS_DECLARED_RE = re.compile(r"^declared \S+ [0-9]+$")
#   the boundary runner, names taken off the record so the scan could run, and a scan that could not:
NAMES_FETCHED_RE = re.compile(r"^names of (\S+) written from the record at the boundary$")
SCAN_NOT_RUN_RE = re.compile(r"^overlap scan not run, names missing for ([0-9]+) units$")
#   plan_inventory.py, a manual section no pass can take:
UNREAD_SECTION_RE = re.compile(r"^section (\S+) pages ([1-9][0-9]*) to ([1-9][0-9]*) left, (.+)$")
#   the runner, a file's repeated lines not read, and blocks of them not listed:
UNREAD_FILE_RE = re.compile(r"^file (\S+) repeated lines not read, (.+)$")
UNREAD_BLOCKS_RE = re.compile(r"^file (\S+) ([0-9]+) blocks ([0-9]+) lines not listed, (.+)$")
#   unit_report.py `restore`, a review's or a manual part's report written from the record:
RESTORED_RE = re.compile(
    rf"^.+ report written from the record to {unit_report.REPORTS_FOLDER}/(\S+)\.read-([1-9][0-9]*)\.restored\.md, "
    r"read ([1-9][0-9]*)$"
)
#   the runner, each entry of a review's `bounds reached:` line, copied whole:
BOUND_REACHED_RE = re.compile(r"^bound reached: (.+?) ([0-9]+): (.+)$")
#   the runner, each entry of a review's `standard lines found later:` line, copied whole:
FOUND_LATER_RE = re.compile(r"^standard line found later: ([^|]+?) \| ([^|]+?) \| (.+)$")
#   the runner, each entry of a review's `rows on other packages:` line, copied whole:
OTHER_PACKAGE_RE = re.compile(r"^row on another package: (scopeItem:\S+) \| ([0-9]{2}(?: [0-9]{2}){2}(?:\.[0-9]+)?)$")
#   scope-reviewer, each entry of its `sections not checked:` line, by the reasons its report shape
#   names: a section the notes script named not read or not known, with the reason it printed; its
#   searches spent; the notes not read; the owner's work; no section on the package; no manual:
REVIEW_UNREAD_RE = re.compile(r"^(\S+) (not read|not known)[,:]? (.+)$")
REVIEW_SPENT_RE = re.compile(r"^(\S+) searches spent$")
REVIEW_NOTES_UNREAD_RE = re.compile(r"^(\S+) notes not read$")
OWNERS_WORK_RE = re.compile(r"^(\S+) the owner['’]s work$")
NO_SECTIONS_RE = re.compile(r"^no manual sections on this package$")
NO_MANUAL_RE = re.compile(r"^(?:the )?manual was not read in$")
#   scope-reviewer, its `families not checked:` entry for a referral its two pages did not settle:
FAMILY_REFERRAL_RE = re.compile(r"^(.+?),? see Section (\S+), two pages read$")
#   scope-manual-reader, each entry of its `sections not checked:` line, by the reasons its report
#   shape names (the owner's work is OWNERS_WORK_RE, above):
PART_UNREAD_RE = re.compile(r"^(\S+) (manual removed|manual changed|not on the package)$")
PART_UNREAD_SAID = {
    "manual removed": "its manual file is no longer on the project",
    "manual changed": "its file or pages on the record changed after the manual reading was planned",
    "not on the package": "the package no longer lists it",
}
#   the runner, a read verified off the reader's returned message:
CHECKED_OFF_RE = re.compile(r"^.+ report file .+, checked off the returned report, read [1-9][0-9]*$")
#   the runner, a review that opened no page and a sheet unit that cited no sheet:
NO_SHEET_CITED_RE = re.compile(r"^verified with no sheet, no sheet cited$")
SPAN_RE = re.compile(r"^(\S+) p([1-9][0-9]*)-p([1-9][0-9]*) of \S+(?: \(section p[1-9][0-9]*-p[1-9][0-9]*\))?$")
REVIEW_LINE_RE = re.compile(
    r"^[1-9][0-9]*\. (\S+): (.+?), trade (.+?)(?:, reads (.+?))?, package (\S+)( verified| skipped)?$"
)
PART_LINE_RE = re.compile(
    r"^[1-9][0-9]*\. (\S+): (.+?), trade (.+?), package (\S+), manual part after (\S+), reads (.+?)( verified| skipped)?$"
)
STANDARD_LINE_RE = re.compile(
    r"^[1-9][0-9]*\. (\S+): (.+?), trade (.+?), package (\S+), standard lines after (\S+)( verified| skipped)?$"
)
#   plan_inventory.py, a section or a run of its pages no unit of the window 3 plan reads, under
#   the read plan's `## Manual sections not read`, with its reason:
NOT_READ_LINE_RE = re.compile(r"^[1-9][0-9]*\. (\S+)(?: pages ([1-9][0-9]*) to ([1-9][0-9]*))? on (\S+), package \S+: (.+)$")

# What a failed check means, in plain words, longest name first so `created subjects` is never read
# as `created`. A read of the recheck is a sheet's rows; a read of window 3 a package or its manual.
REASONS = (
    ("created subjects", "it named items it created that were not under its own numbering on the record"),
    ("questions replied", "a reply it said it wrote is not on the Question"),
    ("questions raised", "a Question it said it raised is not on the project"),
    ("questions linked", "a Question it said it put on an item is not on that item"),
    ("questions alone", "a Question it raised is on no item, and it gave no reason"),
    ("recheck report refused", "its report left out an item or named one twice"),
    ("reader stopped answering", "the reading stopped answering partway"),
    ("page citations", "a page it said it cited is not on the item"),
    ("manual updates", "a manual page it said it cited is not on the item"),
    ("field updates", "a change it said it made to an item is not on the record"),
    ("rows ordered", "the order of the items under a heading did not save as it said"),
    ("no report", "it ended without a report I could check"),
    ("headings written by a first review", "it gave items headings after it stopped at the searches or drawing pages "
     "its package's size allows, which the package's second review sets"),
    ("headings", "a heading it said it gave an item is not on that item"),
    ("created", "the count of items it said it created did not match the record"),
    ("updated", "an item it said it updated does not show the update on the record"),
    ("trades", "an item it created carries no trade"),
    ("spans", "it did not read exactly the manual pages it was given"),
    ("section lines", "its report did not say, for each run of manual pages it read, what those pages put on the package"),
    ("general notes compared", "its report did not compare each general note it was given with the manual once"),
    ("general notes", "its report did not name each general note it was given once"),
    ("report", "its report's counts did not match its own lists"),
    ("owed", "it did not answer what the read before it left unwritten"),
    ("code lists", "it did not list the page's lists of codes the way the check needs, so they could not be compared "
     "with the record"),
    ("codes", "it left codes of a schedule or legend off the record"),
    ("scan", "it did not read a scanned plan, diagram, schedule or legend from its picture, or say it could not"),
    # A package review's check, ahead of the readers' `exclusions`, which its name opens with.
    ("exclusions naming this package", "its count of exclusion rows on other packages naming its package did not add "
     "up, or it stopped where nothing stopped it"),
    ("exclusions", "an exclusion item it wrote was not named in its report with the item that carries the work"),
    # A package review's own checks (unit_report.review_mismatches), each named right after the
    # package or after `report`, never found further into a note, since their names are common words.
    ("role", "its report did not say rightly whether it was the package's first review or its second"),
    ("allowance", "its report did not give the limits the package's size sets on its drawing searches, its drawing "
     "pages, the items it reads whole and the requirements the manual parts left that it takes"),
    ("terms", "its list of words to search the drawings for did not match the searches it ran"),
    ("bounds", "it did not say rightly which limit it reached on its drawing searches, its drawing pages, the items "
     "it reads whole or the requirements the manual parts left that it takes"),
    ("searches", "it ran more searches than the package's size allows, or did not count them the way the check needs"),
    ("pages", "it opened more drawing pages than the package's size allows"),
    ("items", "it took more of the requirements the manual parts left than the package's size allows"),
    ("left by the parts", "it did not account for every item the manual parts handed on, by its number and in its order"),
    ("harvested", "the rows it read did not add up to the rows on its package"),
    ("fields", "it named a row it created or changed under no heading it read whole"),
    ("rows named for their heading", "it did not answer every row the heading list printed"),
    ("left", "it did not say rightly which steps of the review it left for the package's second review"),
)
REVIEW_CHECKS = ("headings written by a first review", "role", "allowance", "terms", "bounds", "searches", "pages",
                 "items", "left by the parts", "harvested", "fields", "rows named for their heading",
                 "exclusions naming this package", "left")
REASON_FALLBACK = "the check of what it wrote did not pass, and its notes do not say which part"
# The words of a read that failed the picture check, which a skipped sheet's entry already carries.
SCAN_FAILURE = dict(REASONS)["scan"]
# The report check's own lines, which a runner may copy after the word `report`: the failure is the
# part named after it, never the count check `report` names alone.
REPORT_PARTS = ("code lists", "codes", "scan", "spans", "section lines", "general notes compared", "general notes", "owed",
                *REVIEW_CHECKS, "exclusions")
# What a skipped unit's last read may have left off the scope list, by the check that failed, in the
# estimator's words. None where the check found nothing missing from the list, only a report or a
# link out of its shape; the entry then says so, unless another of the read's checks names
# something that may be missing.
MISSING = {
    "created subjects": None,
    "questions replied": "A reply it said it wrote may be missing from its Question.",
    "questions raised": "A Question it said it raised may be missing from the project.",
    "questions linked": "A Question it said it put on an item may be missing from that item.",
    "questions alone": None,
    "recheck report refused": "What it found for the item its report left out or named twice is not known.",
    "reader stopped answering": "Whatever it had not reached when it stopped may be missing from the scope list.",
    "page citations": "A page it said it cited may be missing from the item's sheets.",
    "manual updates": "A manual page it said it cited may be missing from the item.",
    "field updates": "A change it said it made may be missing from the item.",
    "rows ordered": "The items under one of its headings may be out of order.",
    "no report": "What it may have missed is not known, since it left no report.",
    "headings": "A heading it said it gave an item may be missing from that item.",
    "created": "An item it said it added may be missing from the scope list.",
    "updated": "An update it said it made may be missing from the item.",
    "trades": "An item it added may show on no trade's page.",
    "spans": "Some of the manual pages it was given may not have been read, so what those pages require may be "
             "missing from the scope list.",
    "section lines": "What some of its manual pages require may be missing from the scope list.",
    "general notes compared": "A general note may not have been compared with the manual section for its work.",
    "general notes": "A standard that a general note names may be missing from the items it governs.",
    "report": None,
    "owed": "What the read before it left unwritten may still be missing from the scope list.",
    "code lists": None,
    "codes": "Some codes of a schedule or legend on it may be missing from the scope list.",
    "scan": "What is drawn on its scanned page, such as a plan's linework or a schedule's columns, may be missing "
            "from the scope list.",
    "exclusions": "An item for the work an exclusion leaves out may be missing from the package the exclusion names.",
    "headings written by a first review": None,
    "role": None,
    "allowance": None,
    "terms": "Some of the package's words may not have been searched for in the drawings, so work they name may be "
             "missing from the scope list.",
    "bounds": "What it did not reach after its limit may be missing from the scope list.",
    "searches": None,
    "pages": None,
    "items": None,
    "left by the parts": "An item a manual part left may have been neither written nor named for you.",
    "harvested": "Some of the package's items may not have been reviewed.",
    "fields": None,
    "rows named for their heading": "An item named only for its heading may still stand beside the items for its pieces.",
    "exclusions naming this package": "An item for work another package's exclusion leaves to this package may be "
                                      "missing from the scope list.",
    "left": "Steps of the review it did not reach may not have been done by a second review.",
}
MISSING_STOPPED = "Whatever it had not reached when it stopped may be missing from the scope list."
MISSING_UNKNOWN = "What may be missing is not known."
# A skipped unit whose failed checks name nothing that may be missing: a failed check shows the
# report disagrees with itself, never that the read was whole, so the entry says only what is known.
NOT_CONFIRMED = "What it wrote is on the scope list, and the read was not confirmed."
_READ_END_RE = re.compile(r", read ([1-9][0-9]*)$")
# The runner's deviation notes with no read ending that report no failure, each whole with the sheet
# or package it names before it: the detail part names them, and the collection of what could not
# be done does not.
BOOKKEEPING = (
    (re.compile(r"(?:^| )verify split over ([0-9]+) calls$"), "its check took {0} calls, since it named more than twenty sheets"),
    (re.compile(r"(?:^| )verified with no sheet, no page opened$"), "its review opened no drawing page, so its check named no sheet"),
    (re.compile(r"(?:^| )read again granted for read ([0-9]+)$"), "you asked for it to be read again, and read {0} was its read"),
    (re.compile(r"(?:^| )read again withdrawn for read ([0-9]+)$"), "the ask to read it again was taken back, since read {0} could not be made in this run"),
    (re.compile(rf"(?:^| ){re.escape(pass_summary.GO_ON_NOTE)}$"), "you said to go on after three of its reads were cut off or could not be made"),
    # The names scan's own line is the whole clause, so a clause that says more before it is not taken.
    (re.compile(r"^([0-9]+) (names?) on file under its numbering, where it counted ([0-9]+|no) (items?); "
                r"(?:all [0-9]+ were compared|it was compared) in the check for the same work written twice$"),
     "its read counted {2} {3} and the run's list of its rows held {0} {1}; I checked each name on that list for the "
     "same work written twice"),
    (re.compile(r"^no names on file under its numbering, where it counted ([0-9]+) (items?); "
                r"there was none to compare in the check for the same work written twice$"),
     "its read counted {0} {1} and the run's list of its rows held no names, so I had none of its names to check for "
     "the same work written twice"),
    (re.compile(r"(?:^| )wording ([a-z]+(?: [a-z]+)*): \S"), "a line of its report was not in the form asked for, and I could still read it"),
)

# What the index of every page each item appears on leaves uncited, kind by kind, in plain words.
INDEX_KINDS = (
    ("unmatchedTag", "{n} tag{s} I could not match to any item: marks nobody placed on the sheet they sit on, which this run did not go back for.", "tag{s} not matched"),
    ("codeNoLocation", "{n} code{s} found on no page, named under Still open.", "code{s} found on no page"),
    ("codeOnlyOnReplacedPages", "{n} code{s} printed only on pages a later drawing issue replaced, named under Still open.", "code{s} on replaced pages only"),
    ("codeTooShort", "{n} code{s} of two characters or fewer, left uncited, since a match that short could be anything.", "short code{s} left uncited"),
    ("codeIsAWord", "{n} code{s} printed as ordinary words, left uncited.", "code{s} printed as words"),
    ("fragmentUnresolvable", "{n} mark{s} printed only in part, which could not be matched to an item.", "part mark{s} not matched"),
    ("pageNotASheet", "{n} match{es} on pages that are not drawing sheets, left uncited.", "match{es} off the sheets"),
    ("hitNotDrawable", "{n} match{es} that could not be placed on their sheet, left uncited.", "match{es} not placed"),
    ("overRunCap", "{n} match{es} past the most one index run cites, left uncited.", "match{es} past the index's limit"),
)
INDEX_OTHER = ("{n} match{es} the index left uncited for a reason it names otherwise.", "match{es} left uncited")

# The fold's acts, as the closing report says each label.
FOLD_SAID = {
    "folded": "Folded", "split": "Split", "moved": "Moved", "supplier": "Supplier with its installer",
    "sealant kept": "Sealant package kept", "default": "Default used", "deleted": "Deleted as the owner's work",
    "owner's work still covered": "Owner's work a kept package still covers", "kept": "Kept",
    "changed": "Changed while the fold was stopped", "re-homed": "Item moved to another trade",
    "question": "Question raised", "fold touched": "Package touched",
}
WINDOW_SAID = {
    "1": "The schedules, legends and notes", "2": "Every sheet once", "3": "The package reviews and their manual pages",
}


def _text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8") if path.is_file() else None
    except (OSError, UnicodeDecodeError):
        return None


def _json(path: Path):
    text = _text(path)
    if text is None:
        return None
    try:
        return json.loads(text)
    except (json.JSONDecodeError, RecursionError):
        return None


def _plural(n: int, one: str, many: str | None = None) -> str:
    return f"{n} {one if n == 1 else (many or one + 's')}"


def _counted(template: str, n: int) -> str:
    return template.format(n=n, s="" if n == 1 else "s", es="" if n == 1 else "es")


def _cap(text: str) -> str:
    return text[:1].upper() + text[1:]


# --------------------------------------------------------------------------- #
# Reading the run folder
# --------------------------------------------------------------------------- #

def read_ledger(folder: Path) -> dict:
    """Every whole line of the ledger, sorted into what the report reads. A missing ledger is empty."""
    data = b""
    try:
        path = folder / pass_summary.LEDGER_NAME
        data = path.read_bytes() if path.is_file() else b""
    except OSError:
        pass
    text = data[: data.rfind(b"\n") + 1].decode("utf-8", "replace")
    lines = ledger_script.lines_of(text)
    led: dict = {
        "present": bool(data), "lines": lines, "phases": [], "repaired": [], "short": [],
        "amended": [], "unplaced": [], "notes": [], "dispatch": {}, "latest": {}, "results": {},
        "sheets_of": {}, "purpose_of": {}, "verified_lines": [],
    }
    for position, raw in enumerate(lines):
        line = raw.strip()
        parts = line.split()
        if not parts:
            continue
        key = parts[0]
        if key == "phase:":
            led["phases"].append(line)
        elif key == ledger_script.REPAIRED_KEYWORD:
            led["repaired"].append(line)
        elif key in ("short:", "unplaced:"):
            led[key[:-1]].append(line[len(key):].strip())
        elif key in ("amending:", "amended:"):
            led["amended"].append((key[:-1], line[len(key):].strip()))
        elif key in ("dispatch", "verified", "note") and len(parts) >= 4:
            window, unit = parts[1], parts[3]
            if key == "dispatch":
                led["dispatch"][(window, unit)] = led["dispatch"].get((window, unit), 0) + 1
                rest = parts[5:] if len(parts) > 4 and parts[4] == "sheets" else []
                if "purpose" in rest:
                    led["purpose_of"][(window, unit)] = " ".join(rest[rest.index("purpose") + 1:])
                    rest = rest[: rest.index("purpose")]
                sheets = [s.strip() for s in " ".join(rest).split(",") if s.strip() and s.strip() != "none"]
                if sheets:
                    led["sheets_of"][(window, unit)] = sheets
            elif key == "verified":
                fields = {}
                for field in pass_summary.VERIFIED_FIELDS:
                    if field in parts[4:-1]:
                        at = parts.index(field, 4)
                        fields[field] = int(parts[at + 1]) if parts[at + 1].isdigit() else 0
                result = parts[parts.index("result") + 1] if "result" in parts[:-1] else ""
                attempt = led["dispatch"].get((window, unit), 0)
                led["latest"][(window, unit)] = {"pass": parts[2], "fields": fields, "result": result, "attempt": attempt}
                led["verified_lines"].append((position, {"window": window, "unit": unit, "result": result}))
                led["results"].setdefault((window, unit), {})[attempt] = result
            elif len(parts) >= 5:
                note = {
                    "window": window, "pass": parts[2], "unit": unit, "kind": parts[4],
                    "clause": " ".join(parts[5:]), "attempt": led["dispatch"].get((window, unit), 0),
                    "at": position,
                }
                led["notes"].append(note)
    return led


def read_plan_3(folder: Path) -> dict:
    """The window 3 read plan's units, spans, omissions and packages left out, where it is window 3's."""
    out = {"present": False, "units": {}, "omissions": [], "left_out": [], "unnamed": False}
    text = _text(folder / "read-plan.md")
    if text is None:
        return out
    lines = text.splitlines()
    if next((line.strip() for line in lines if line.strip()), "") != "# Read plan: window 3":
        return out
    out["present"] = True
    section = None
    for raw in lines:
        line = raw.strip()
        if line.startswith("## "):
            section = line[3:]
            continue
        if section == "Manual sections not read":
            m = NOT_READ_LINE_RE.match(line)
            if m:
                out["omissions"].append({
                    "code": m.group(1), "unit": m.group(4), "reason": m.group(5),
                    "pages": (int(m.group(2)), int(m.group(3))) if m.group(2) else None,
                })
            continue
        if section == "Nothing read for":
            m = re.match(r"^[1-9][0-9]*\. (.+), trade (.+)$", line)
            if m:
                out["left_out"].append(m.group(1))
            if line.startswith("Nothing. A pass on an addendum reviews only"):
                out["unnamed"] = True
            continue
        part = PART_LINE_RE.match(line)
        if part:
            out["units"][part.group(1)] = {
                "kind": "manual", "package": part.group(2), "trade": part.group(3),
                "spans": _spans(part.group(6)),
            }
            continue
        standard = STANDARD_LINE_RE.match(line)
        if standard:
            out["units"][standard.group(1)] = {
                "kind": "standard", "package": standard.group(2), "trade": standard.group(3), "spans": [],
            }
            continue
        review = REVIEW_LINE_RE.match(line)
        if review:
            out["units"][review.group(1)] = {
                "kind": "review", "package": review.group(2), "trade": review.group(3),
                "spans": _spans(review.group(4) or ""),
            }
    return out


GONE_PACKAGE = "a package no longer on the job"
# Each kind of unit a run reads and can skip, counted as the estimator reads it, in the order the
# short version and What went wrong name them.
UNIT_KINDS = (
    ("sheet", "sheet", "sheets"),
    ("repeated", "drawing file's repeated notes", "drawing files' repeated notes"),
    ("review", "package review", "package reviews"),
    ("manual", "manual part", "manual parts"),
    ("standard", "package's standard lines", "packages' standard lines"),
    ("recheck", "sheet of the new drawings", "sheets of the new drawings"),
    ("retire", "set of items checked for retiring", "sets of items checked for retiring"),
)


def kinds_said(kinds: list[str]) -> str:
    """A list of unit kinds counted in words: `14 sheets, 18 manual parts and 3 package reviews`."""
    pieces = [_plural(kinds.count(kind), one, many) for kind, one, many in UNIT_KINDS if kind in kinds]
    if len(pieces) <= 1:
        return "".join(pieces)
    return ", ".join(pieces[:-1]) + f" and {pieces[-1]}"


def gone_units(folder: Path, planned: dict) -> tuple[dict[str, dict], dict[str, str | None]]:
    """
    The window 3 units of each package the plan file lists as retired that the read plan no longer
    carries, in the read plan's unit shape with the package's name as the plan file last held it,
    None where it held none, and each such package's review id with that name. A deleted package's
    parts were planned and may have been read before it left the list, so their pages count as
    read where a verified report says so. Two deleted packages of one name, or two with none, are
    told apart by the first manual section each reads: `Invented doors (section 081000)`, or `the
    package with section 081000`.
    """
    data = _json(folder / "plan" / "window-3.json")
    if not isinstance(data, dict):
        return {}, {}
    retired = {entry.get("id") for entry in data.get("retired") or [] if isinstance(entry, dict)}
    chains = [
        chain for chain in data.get("chains") or []
        if isinstance(chain, dict) and chain.get("review") in retired
    ]
    names = [chain.get("name") if isinstance(chain.get("name"), str) and chain["name"].strip() else None
             for chain in chains]

    def first_section(chain: dict) -> str | None:
        return next((span.get("code") for unit in chain.get("units") or [] if isinstance(unit, dict)
                     for span in unit.get("sections") or [] if isinstance(span, dict)
                     and isinstance(span.get("code"), str)), None)

    units: dict[str, dict] = {}
    reviews: dict[str, str | None] = {}
    for chain, name in zip(chains, names):
        code = first_section(chain)
        if names.count(name) > 1 and code:
            name = f"{name} (section {code})" if name else f"the package with section {code}"
        reviews[chain["review"]] = name
        for unit in chain.get("units") or []:
            if not isinstance(unit, dict) or not isinstance(unit.get("id"), str) or unit["id"] in planned:
                continue
            spans = [
                (span["code"], span["fromPage"], span["toPage"]) for span in unit.get("sections") or []
                if isinstance(span, dict) and isinstance(span.get("code"), str)
                and type(span.get("fromPage")) is int and type(span.get("toPage")) is int
            ]
            units[unit["id"]] = {
                "kind": "manual" if unit.get("kind") == plan_inventory.MANUAL_KIND else "standard",
                "package": name, "trade": None, "spans": spans,
            }
    return units, reviews


def _gone_said(name: str | None) -> str:
    """A deleted package as the report names it."""
    return name or GONE_PACKAGE


def _gone_pages_said(gone: list[tuple[str | None, int]]) -> str:
    """
    The clause after the manual pages read that says how many were read for packages deleted
    since: `, 50 of them for Invented doors, a package no longer on the job`, or for several
    `, 50 of them for Invented doors and 12 for Invented signage, packages no longer on the job`.
    """
    if len(gone) == 1:
        name, count = gone[0]
        return f", {count} of them for {name}, {GONE_PACKAGE}" if name else f", {count} of them for {GONE_PACKAGE}"
    pieces = [f"{count} for {name or 'one whose name is not known'}" for name, count in gone]
    pieces[0] = pieces[0].replace(" for ", " of them for ", 1)
    joined = ", ".join(pieces[:-1]) + f" and {pieces[-1]}"
    return f", {joined}, packages no longer on the job"


def _review_of(unit: str) -> str:
    """The review unit of a window 3 unit's package: a manual part or standard lines unit id less its ending."""
    return re.sub(r"(?:c-[1-9][0-9]*|s-1|r-1)$", "", unit)


def _spans(text: str) -> list[tuple[str, int, int]]:
    spans = []
    for piece in text.split("; "):
        m = SPAN_RE.match(piece.strip())
        if m:
            spans.append((m.group(1), int(m.group(2)), int(m.group(3))))
    return spans


def names_known(folder: Path) -> dict[str, str]:
    """Row subjects and Question ids with the words to say them in, off the names files and the copy."""
    names: dict[str, str] = {}
    for path in sorted((folder / "names").glob("*.txt")):
        for raw in (_text(path) or "").splitlines():
            fields = raw.split("\t")
            if len(fields) == 3 and fields[1].startswith("scopeItem:") and fields[2].strip():
                names[fields[1]] = fields[2].strip()
    close = folder.joinpath(*CLOSE_FOLDER)
    for path in sorted(close.glob("name-*.json")):
        for found in _walk(_json(path)):
            subject, value = found.get("subject"), found.get("value", found.get("name"))
            if isinstance(subject, str) and subject.startswith("scopeItem:") and isinstance(value, str) and value:
                names.setdefault(subject, value)
    for path in sorted(close.glob("questions-named-*.json")):
        for found in _walk(_json(path)):
            qid = found.get("questionId")
            if not isinstance(qid, str):
                continue
            rfi = found.get("rfiNumber")
            title = found.get("title")
            if isinstance(rfi, int):
                names[qid] = f"RFI #{rfi}"
            elif isinstance(title, str) and title.strip():
                names[qid] = f"the Question \u201c{title.strip()}\u201d"
    return names


def _walk(node):
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from _walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from _walk(value)


# --------------------------------------------------------------------------- #
# The facts
# --------------------------------------------------------------------------- #

class Facts:
    """Everything the report says, gathered once off the run folder. No input stops it."""

    def __init__(self, folder: Path, delivery_plan: Path | None):
        self.folder = folder
        self.delivery_plan = delivery_plan
        self.unavailable: list[str] = []
        self.unnamed: dict[str, int] = {}
        self.led = self._guard("the run's log", lambda: read_ledger(folder), None)
        if self.led is None:
            self.led = {
                "present": False, "lines": [], "phases": [], "repaired": [], "short": [], "amended": [],
                "unplaced": [], "notes": [], "dispatch": {}, "latest": {}, "results": {}, "sheets_of": {},
                "purpose_of": {},
            }
        self.run = self._shaped("run.json", _json(folder / "run.json"), dict, {})
        self.inventory = self._shaped("inventory.json", _json(folder / "inventory.json"), dict, None)
        self.packages = _json(folder / "plan" / "packages.json")
        self.window_1 = self._shaped("plan/window-1.json", _json(folder / "plan" / "window-1.json"), dict, None)
        self.window_2 = self._shaped("plan/window-2.json", _json(folder / "plan" / "window-2.json"), dict, None)
        empty3 = {"present": False, "units": {}, "omissions": [], "left_out": [], "unnamed": False}
        self.plan3 = self._guard("the window 3 read plan", lambda: read_plan_3(folder), empty3) or empty3
        self._taken: dict[str, str | None] = {}
        # The manual parts and standard lines units of a package deleted after window 3 was planned,
        # which the read plan no longer carries, off the plan file, and each deleted review's name.
        gone = self._guard("the window 3 plan file", lambda: gone_units(folder, self.plan3["units"]), ({}, {}))
        self.gone_units, self.gone_reviews = gone or ({}, {})
        self.names = self._guard("the names files", lambda: names_known(folder), {}) or {}
        self.ok: dict[str, set[str]] = {}
        self.skipped: dict[str, dict[str, str]] = {}
        # By window: each unit the estimator asked to read again whose read is not finished; each
        # whose latest asked-for read settled, with the ledger line that settled it; and each
        # skipped unit whose latest ask was taken back.
        self.asked: dict[str, dict[str, int]] = {}
        self.read_again: dict[str, dict[str, int]] = {}
        self.withdrawn: dict[str, set[str]] = {}
        for window in ("1", "2", "3", "r"):
            settled = self._guard(f"window {window}'s settled units",
                                  lambda w=window: plan_inventory.settled_of_lines(self.led["lines"], w), (set(), {}))
            self.ok[window], self.skipped[window] = settled or (set(), {})
            self.asked[window] = self._guard(f"window {window}'s asks to read again",
                                             lambda w=window: plan_inventory.open_grants(self.led["lines"], w), {}) or {}
            self.read_again[window] = self._guard(f"window {window}'s reads again",
                                                  lambda w=window: plan_inventory.served_reads(self.led["lines"], w), {}) or {}
            self.withdrawn[window] = self._guard(f"window {window}'s asks taken back",
                                                 lambda w=window: _withdrawn_units(self.led["lines"], w), set()) or set()

    def _guard(self, what: str, read, fallback):
        try:
            return read()
        except Exception as e:  # an input that cannot be read is said, never a stop
            self.unavailable.append(f"{what} could not be read ({type(e).__name__}: {str(e)[:160]})")
            return fallback

    def _shaped(self, name: str, data, kind: type, fallback):
        """A file's JSON where it is in its shape; otherwise the fallback, and the file named as not available."""
        if data is None:
            return fallback
        if not isinstance(data, kind):
            self.unavailable.append(f"{name} is not in its shape (a {type(data).__name__} where an object belongs)")
            return fallback
        return data

    # ---- names of units ------------------------------------------------- #

    def unit_name(self, window: str, unit: str) -> str:
        if window == "3":
            planned = self.plan3["units"].get(unit)
            if planned:
                # A package's second review is named apart from its first, so the estimator can ask
                # for either one to be read again.
                review = "second review" if unit_report.is_second_review(unit) else "review"
                return {
                    "review": f"the {planned['package']} {review}",
                    "standard": f"the {planned['package']} standard lines",
                }.get(planned["kind"], f"the {planned['package']} manual pages")
            gone = self.gone_units.get(unit)
            if gone:
                what = "standard lines" if gone["kind"] == "standard" else "manual pages"
                if gone["package"] and not gone["package"].startswith("the package with section "):
                    return f"the {gone['package']} {what}"
                return f"the {what} of {gone['package'] or GONE_PACKAGE}"
            return "a package review"
        if plan_inventory._is_repeated_unit(unit):
            # By its file, so two files' repeated notes are told apart.
            return f"the notes {self.file_said(self.repeated_file(unit))} repeats"
        sheets = self.led["sheets_of"].get((window, unit))
        return ", ".join(sheets) if sheets else "a sheet"

    def repeated_file(self, unit: str) -> str:
        """The drawing file a repeated lines unit reads, off the window 1 plan or its dispatch line."""
        for entry in (self.window_1 or {}).get("repeatedSets") or []:
            if isinstance(entry, dict) and entry.get("unitId") == unit and isinstance(entry.get("fileId"), str):
                return entry["fileId"]
        found = re.search(r"\brepeated lines of file (\S+)", self.led["purpose_of"].get(("1", unit), ""))
        return found.group(1) if found else ""

    def unit_kind(self, window: str, unit: str) -> str:
        """What a unit reads, as UNIT_KINDS counts it: a sheet, a file's repeated notes, or a package's part."""
        if window == "r":
            return "retire" if RETIRE_UNIT_RE.search(unit) else "recheck"
        if window == "3":
            planned = self.plan3["units"].get(unit) or self.gone_units.get(unit)
            return planned["kind"] if planned else "review"
        return "repeated" if plan_inventory._is_repeated_unit(unit) else "sheet"

    def reviewed_then_written(self) -> list[str]:
        """
        Each package that took an item from another package's review after its own review was
        verified, off the `row on another package` notes: the item's trade names the package,
        through the package list's `tradeCode` and `codes`, and the note's own place on the ledger
        says which came first, after the receiving package's review's latest `verified` line
        reading ok. How the writing review itself ended does not matter: a review skipped after it
        wrote the item leaves the item on the record all the same. A package whose review was never
        verified took nothing after it.
        """
        verified_at: dict[str, int] = {}
        review_of: dict[str, str] = {}
        for unit, planned in self.plan3["units"].items():
            if planned["kind"] == "review" and _review_of(unit) == unit:
                review_of[unit] = planned["package"]
        for line_no, line in self.led.get("verified_lines", []):
            if line["window"] == "3" and line["unit"] in review_of and line["result"] == "ok":
                verified_at[line["unit"]] = line_no
        rows = self.packages.get("packages") if isinstance(self.packages, dict) else None
        by_trade: dict[str, str] = {}
        for row in rows or []:
            if isinstance(row, dict):
                for code in [row.get("tradeCode"), *(row.get("codes") or [])]:
                    if isinstance(code, str):
                        by_trade.setdefault(code, str(row.get("name") or row.get("id")))
        unit_of_package = {name: unit for unit, name in review_of.items()}
        out: list[str] = []
        for note in self.led["notes"]:
            other = OTHER_PACKAGE_RE.match(note["clause"]) if note["window"] == "3" and note["kind"] == "anomaly" else None
            if not other:
                continue
            package = by_trade.get(other.group(2))
            review = unit_of_package.get(package or "")
            written_at = note.get("at")
            if review and review != _review_of(note["unit"]) and review in verified_at and written_at is not None \
                    and verified_at[review] < written_at:
                said = f"{package}: an item from the {review_of.get(_review_of(note['unit']), 'another')} review, written after its own review"
                if said not in out:
                    out.append(said)
        return out

    def package_of_unit(self, unit: str) -> str:
        """
        The package a window 3 unit id belongs to, by its review's unit, where the read plan names
        it, or where the plan file keeps it as a package deleted since.
        """
        planned = self.plan3["units"].get(_review_of(unit))
        if planned:
            return planned["package"]
        if _review_of(unit) in self.gone_reviews:
            return _gone_said(self.gone_reviews[_review_of(unit)])
        return "its package"

    def asked_name(self, window: str, unit: str) -> str:
        """A unit the estimator asked to read again, named as a gap names it."""
        if window == "3":
            return self.manual_name(unit)
        if window == "r" and RETIRE_UNIT_RE.search(unit):
            return "the items checked for retiring"
        return self.unit_name(window, unit)

    def manual_name(self, unit: str) -> str:
        """A window 3 unit as a gap names it: a manual part by its package, sections and page range."""
        planned = self.plan3["units"].get(unit) or self.gone_units.get(unit)
        if planned and planned["kind"] == "manual":
            spans = "; ".join(f"section {c}, pages {a} to {b}" for c, a, b in planned["spans"])
            return f"Manual pages for {_gone_said(planned['package'])}" + (f" ({spans})" if spans else "")
        return self.unit_name("3", unit)

    def group_name(self, window: str, unit: str) -> str:
        if window == "3":
            planned = self.plan3["units"].get(unit)
            if planned:
                return planned["package"]
            gone = self.gone_units.get(unit)
            return _gone_said(gone["package"]) if gone else "a package review"
        return self.unit_name(window, unit)

    def say(self, text: str, group: str) -> str:
        """A note's words with every id it names as a name, or a plain phrase where none is known."""
        def row(match: re.Match) -> str:
            subject = match.group(0).rstrip(".")
            if subject in self.names:
                return f"\u201c{self.names[subject]}\u201d"
            self.unnamed[group] = self.unnamed.get(group, 0) + 1
            return "an item"

        def question(match: re.Match) -> str:
            qid = match.group(1)
            if qid in self.names:
                return self.names[qid]
            self.unnamed[group] = self.unnamed.get(group, 0) + 1
            return "a Question"

        # A note names a Question as `Question <id>`; the name stands for both words.
        text = re.sub(rf"(?:\bQuestion )?({QUESTION_ID_RE.pattern})", question, text)
        text = REPLY_ID_RE.sub("a reply", text)
        return SUBJECT_RE.sub(row, text)

    def file_said(self, file_id: str) -> str:
        """
        One drawing file named by the first and last sheet numbers it prints, never by its id. Where
        two files or more print the same first and last sheet, each is told apart by its place among
        them in the order the set lists its files (`the second of the 2 drawing files of ...`).
        """
        sheets = self.inventory.get("sheets") if isinstance(self.inventory, dict) else None
        of_file: dict[str, list[str]] = {}
        for row in sheets if isinstance(sheets, list) else []:
            if isinstance(row, dict) and isinstance(row.get("fileId"), str) and row.get("sheetNumber"):
                of_file.setdefault(row["fileId"], []).append(str(row["sheetNumber"]))
        numbers = of_file.get(file_id)
        if not numbers:
            return "one drawing file"
        span = numbers[0] if len(numbers) == 1 else f"{numbers[0]} to {numbers[-1]}"
        alike = [other for other, theirs in of_file.items() if (theirs[0], theirs[-1], len(theirs) == 1) == (numbers[0], numbers[-1], len(numbers) == 1)]
        if len(alike) == 1:
            return f"the drawing file of {span}"
        place = alike.index(file_id)
        nth = FILE_PLACES[place] if place < len(FILE_PLACES) else f"number {place + 1}"
        return f"the {nth} of the {len(alike)} drawing files of {span}"

    # ---- figures -------------------------------------------------------- #

    def started(self) -> str | None:
        for line in self.led["phases"]:
            m = STARTED_RE.match(line)
            if m:
                return m.group(1)
        return None

    def items_by_trade(self) -> dict[str, int]:
        """
        The items each unit of windows 1 to 3 added, by trade, summed: each unit's latest set, whole,
        off the trades file of the pass its latest `verified` line names, whatever that read's
        result, since the runner writes a set off the record's own answer for the unit. A unit with
        no set there counts nothing. A read again whose set counts fewer shows the fewer.
        """
        by_trade: dict[str, int] = {}
        files: dict[str, dict] = {}
        for (window, unit), latest in self.led["latest"].items():
            if window not in ("1", "2", "3"):
                continue
            pass_id = latest["pass"]
            if pass_id not in files:
                try:
                    files[pass_id] = pass_summary.read_trades(self.folder / "trades" / f"{pass_id}.txt")
                except Exception:
                    files[pass_id] = {}
            for code, count in files[pass_id].get(unit, []):
                by_trade[code] = by_trade.get(code, 0) + count
        return by_trade

    def summed(self, field: str, windows: tuple[str, ...]) -> int:
        return sum(
            latest["fields"].get(field, 0) for (window, _unit), latest in self.led["latest"].items()
            if window in windows
        )

    def sheets_read(self) -> tuple[int, int | None]:
        read = sum(
            1 for window in ("1", "2") for unit in self.ok[window] if not plan_inventory._is_repeated_unit(unit)
        )
        sheets = self.inventory.get("sheets") if isinstance(self.inventory, dict) else None
        return read, len(sheets) if isinstance(sheets, list) else None

    def report_state(self, unit: str, kind: str) -> tuple[str, Path | None]:
        """
        Whose report a window 3 unit's latest read counts off, by the summary's own selection, and
        its path: `reader` where the reader's report of that read is on file and the report check
        holds it whole, `restored` where the run's restored report of that read stands in, and
        `none` where neither is on file. Only `reader` says which pages were read.
        """
        try:
            history = pass_summary.unit_report_script.unit_history(self.folder / pass_summary.LEDGER_NAME, "3", unit)
            if history["latest"] is None:
                return "none", None
            read, _verified = history["latest"]
            path, restored, problems = pass_summary.report_of_read(
                self.folder / pass_summary.REPORTS_FOLDER, unit, read, history["dispatches"], kind,
            )
        except Exception:
            return "none", None
        if not problems:
            return "reader", path
        return ("restored" if restored else "none"), None

    def spans_read(self, path: Path, kind: str, planned: list[tuple[str, int, int]]) -> list[tuple[str, int, int]]:
        """
        The spans a reader's own report says it read, off its `spans read:` lines, each held to the
        spans the plan gave the unit: a span the plan did not give is not counted. A section the
        reader left unread, as its runner allows where the manual was removed or the section left
        the package, is on no `spans read:` line, so its pages are never counted.
        """
        text = unit_report.report_text(path.read_bytes()) or ""
        lines = unit_report.sections(text, unit_report.LABELS[kind]).get("spans read", [])
        said = _spans("; ".join(re.sub(r"^[-*]\s+", "", line.strip()) for line in lines))
        return [span for span in planned if span in said]

    def manual_pages(self) -> tuple[int, dict[str, str], dict[str, list[str]], list[tuple[str | None, int]]]:
        """
        Pages read off the `spans read:` lines of reports the readers wrote, held to the plan, each
        unit verified ok whose pages are not known with why (`restored` or `none`), the sections
        read by package, and the pages read for each package deleted since window 3 was planned,
        with its name or None, in the plan file's order. A deleted package's parts are held to the
        spans the plan file kept for them, and its sections are listed under its name said as a
        package no longer on the job.
        """
        pages = 0
        not_known: dict[str, str] = {}
        by_package: dict[str, list[str]] = {}
        gone_pages: dict[str, int] = {}
        units = [(unit, planned, None) for unit, planned in self.plan3["units"].items()]
        units += [(unit, planned, _review_of(unit)) for unit, planned in self.gone_units.items()]
        for unit, planned, gone_review in units:
            if unit not in self.ok["3"] or not planned["spans"]:
                continue
            state, path = self.report_state(unit, planned["kind"])
            if state != "reader" or path is None:
                not_known[unit] = state
                continue
            try:
                read = self.spans_read(path, planned["kind"], planned["spans"])
            except (OSError, unit_report.ReportError):
                not_known[unit] = "none"
                continue
            counted = sum(last - first + 1 for _code, first, last in read)
            pages += counted
            label = planned["package"]
            if gone_review is not None:
                gone_pages[gone_review] = gone_pages.get(gone_review, 0) + counted
                label = _cap(f"{planned['package']}, {GONE_PACKAGE}" if planned["package"] else GONE_PACKAGE)
            by_package.setdefault(label, []).extend(
                f"{code} pages {first} to {last}" for code, first, last in read
            )
        gone = [(self.gone_reviews.get(review), count) for review, count in gone_pages.items() if count]
        return pages, not_known, by_package, gone

    def taken_by_second(self, unit: str) -> str | None:
        """
        The mode a first review's second review ran in, `continue` or `whole`, where that second
        review's latest read verified ok off its own report and it took work from the first; None
        where the unit is no first review, its second review did not verify ok, its report is not on
        file whole, or the first left it nothing.
        """
        if unit in self._taken:
            return self._taken[unit]
        self._taken[unit] = self._taken_by_second(unit)
        return self._taken[unit]

    def _taken_by_second(self, unit: str) -> str | None:
        if unit != _review_of(unit):
            return None
        second = unit + unit_report.SECOND_REVIEW_SUFFIX
        if second not in self.ok["3"]:
            return None
        state, path = self.report_state(second, "review")
        if state != "reader" or path is None:
            return None
        try:
            found = unit_report.sections(unit_report.report_text(path.read_bytes()) or "", unit_report.REVIEW_LABELS)
        except (OSError, unit_report.ReportError):
            return None
        role = " ".join(found.get("role", [])).strip()
        mode = role[len("second, "):] if role.startswith("second, ") else ""
        return mode if mode in ("continue", "whole") else None

    def not_checked(self) -> list[dict]:
        """
        Each entry of the `sections not checked:` and `families not checked:` lines of the report
        each window 3 review's and manual part's latest read verified ok counts off, where the
        reader's own report is on file and whole, with the unit, its kind, its label and, for a
        manual part, the planned spans its `spans read:` lines leave off. A restored report, or
        none on file, is named elsewhere as pages not known. A first review whose second review took
        its work gives none of what the second took: on a second review of the whole package, no
        entry; on one that continued it, no family left when the allowance was reached, which the
        second review checks again, and no section whose searches ran out. The second review names
        what it left itself.
        """
        out: list[dict] = []
        for unit, planned in self.plan3["units"].items():
            if planned["kind"] not in ("review", "manual") or unit not in self.ok["3"]:
                continue
            taken = self.taken_by_second(unit) if planned["kind"] == "review" else None
            if taken == "whole":
                continue
            state, path = self.report_state(unit, planned["kind"])
            if state != "reader" or path is None:
                continue
            try:
                text = unit_report.report_text(path.read_bytes()) or ""
                found = unit_report.sections(text, unit_report.LABELS[planned["kind"]])
                read = self.spans_read(path, planned["kind"], planned["spans"]) if planned["spans"] else []
            except (OSError, unit_report.ReportError):
                continue
            unread = [span for span in planned["spans"] if span not in read]
            for label in ("sections not checked", "families not checked"):
                for entry in unit_report._report_items(found.get(label, [])):
                    if taken == "continue" and ((label == "families not checked" and unit_report.ALLOWANCE_LEFT in entry)
                                                or REVIEW_SPENT_RE.match(entry)):
                        continue
                    out.append({"unit": unit, "kind": planned["kind"], "label": label, "entry": entry,
                                "unread": unread, "package": planned["package"]})
        return out

    def note_sheet(self, window: str, unit: str) -> str | None:
        """The sheet, or on a review its package's name, that the runner writes first in a unit's notes."""
        if window == "3":
            planned = self.plan3["units"].get(unit) or self.gone_units.get(unit)
            return planned["package"] if planned else None
        sheets = self.led["sheets_of"].get((window, unit))
        return sheets[0] if sheets else None

    def failure_said(self, note: dict) -> str:
        """One read's deviation note in plain words, by the check its runner names after the sheet."""
        return self._failure(note)[0]

    def _failure(self, note: dict) -> tuple[str, str | None]:
        """
        One read's deviation note in plain words, and what that failure may have left off the scope
        list (MISSING's sentence for its check), None where it left nothing off.
        """
        clause = note["clause"]
        blocked = pass_summary.BLOCKED_NOTE_RE.search(clause)
        if blocked:
            why = {"sign-in": "the Plumlayer sign-in had expired", "refused by the client": f"{app.name()} did not allow a call",
                   "server": "Plumlayer did not answer"}[blocked.group(2)]
            return f"it stopped because {why}", MISSING_STOPPED
        if pass_summary.INTERRUPTED_NOTE_RE.search(clause):
            return "it was cut off when the session stopped", MISSING_STOPPED
        if CHECKED_OFF_RE.match(clause):
            return "its report file was not whole, so its check was made off the report the reading returned", None
        end = _READ_END_RE.search(clause)
        body = clause[: end.start()] if end else clause
        parts = _check_parts(body, self.note_sheet(note["window"], note["unit"]))
        if parts:
            return dict(REASONS)[parts[0]], MISSING[parts[0]]
        group = self.group_name(note["window"], note["unit"])
        return f"its check noted “{self.say(body, group)}”", MISSING_UNKNOWN

    def skip_reason(self, window: str, unit: str) -> str:
        """The plain words for how a skipped unit's latest read failed, off that read's own lines."""
        return self.skip_failure(window, unit)[0]

    def skip_failure(self, window: str, unit: str) -> tuple[str, list[str]]:
        """
        How a skipped unit's latest read failed, off that read's own lines, and what it may have left
        off the scope list: each sentence MISSING gives its failed checks, once, and none where no
        failed check names anything that may be missing.
        """
        attempt = self.led["dispatch"].get((window, unit), 0)
        notes = [
            note for note in self.led["notes"]
            if note["window"] == window and note["unit"] == unit and note["kind"] == "deviation"
            and (m := _READ_END_RE.search(note["clause"])) and int(m.group(1)) == attempt
            and not CHECKED_OFF_RE.match(note["clause"]) and not RESTORED_RE.match(note["clause"])
        ]
        found: list[str] = []
        missing: list[str] = []
        for note in notes:
            words, left = self._failure(note)
            if words not in found:
                found.append(words)
            if left and left not in missing:
                missing.append(left)
        if not found:
            return REASON_FALLBACK, [MISSING_UNKNOWN]
        return "; ".join(found), missing

    # ---- what was planned, and what was finished ------------------------ #

    def planned(self, window: str) -> tuple[list[str] | None, int]:
        """The unit ids a window's plan carries, None where it has not been planned, and sheets held back."""
        if window == "1":
            if self.window_1 is None:
                return ([] if any(p.startswith("phase: window 1 skipped") for p in self.led["phases"]) else None), 0
            units = [u.get("id") for u in self.window_1.get("units", []) if isinstance(u, dict)]
            units += [u.get("unitId") for u in self.window_1.get("repeatedSets", []) if isinstance(u, dict)]
            return [u for u in units if isinstance(u, str)], 0
        if window == "2":
            if self.window_2 is None:
                return None, 0
            units = [u.get("id") for u in self.window_2.get("units", []) if isinstance(u, dict)]
            held = self.window_2.get("deferredCount", 0)
            return [u for u in units if isinstance(u, str)], held if isinstance(held, int) else 0
        if not self.plan3["present"]:
            return None, 0
        return list(self.plan3["units"]), 0

    def progress(self) -> tuple[list[dict], bool, bool]:
        """
        Each window's planned units reconciled one by one against the ledger, whether every window
        is planned and finished, and whether every planned unit verified ok.
        """
        rows: list[dict] = []
        complete = True
        all_ok = True
        for window in ("1", "2", "3"):
            units, held = self.planned(window)
            if units is None:
                rows.append({"window": window, "planned": None})
                complete = all_ok = False
                continue
            dispatched = {unit for (w, unit) in self.led["dispatch"] if w == window}
            ok = [u for u in units if u in self.ok[window]]
            skipped = [u for u in units if u in self.skipped[window]]
            started = [u for u in units if u in dispatched and u not in self.ok[window] and u not in self.skipped[window]]
            not_started = [u for u in units if u not in dispatched]
            rows.append({"window": window, "planned": units, "ok": ok, "skipped": skipped,
                         "started": started, "not_started": not_started, "held": held})
            if started or not_started or held:
                complete = False
            if skipped or started or not_started or held:
                all_ok = False
        if not any(p.startswith("phase: window 3 complete") for p in self.led["phases"]):
            complete = all_ok = False
        return rows, complete, all_ok


def note_body(note: dict) -> str:
    return ENDING_RE.sub("", note["clause"])


def amendments(led: dict) -> tuple[list[str], list[str]]:
    """
    The package amendments made, and those started and not confirmed. The lead appends
    `amending: <text>` before an amendment's calls and `amended: <the same text>` once they
    succeed, so an `amended:` line is a change made, and an `amending:` line no `amended:` line of
    the same text follows is one that may or may not have reached the packages. An older ledger's
    `amended:` lines, with no `amending:` line before them, are changes made.
    """
    made: list[str] = []
    pending: list[str] = []
    for kind, text in led["amended"]:
        if kind == "amending":
            pending.append(text)
            continue
        if text in pending:
            pending.remove(text)
        made.append(text)
    return made, pending


def _check_parts(body: str, sheet: str | None) -> tuple[str, str] | None:
    """
    The check a runner's failure note names, `<sheet> <check> <value>` with its read ending taken
    off, and the value after it: the check is the words right after the sheet, whole. Where the note
    does not open with the unit's sheet, the first place after a space where a check's name stands
    whole is taken. A note naming no check there is None, and is said in its own words. A runner
    that copies a report check's line after the word `report` (`report code lists ...`) names the
    part that line names, so `report` alone is the check of its counts against its lists. A package
    review's own checks (REVIEW_CHECKS) are taken only right after the package or after `report`.
    """
    after_sheet = bool(sheet and body.startswith(f"{sheet} "))
    if after_sheet:
        places = [body[len(sheet) + 1:]]
    else:
        places = [body[at.end():] for at in re.finditer(" ", body)]
    for rest in places:
        for name, _words in REASONS:
            # A review check's name is a common word, so it is taken only right after the package.
            if name in REVIEW_CHECKS and not after_sheet:
                continue
            if rest == name:
                return name, ""
            if rest.startswith(f"{name} "):
                value = rest[len(name) + 1:]
                if name == "report":
                    part = next((p for p in REPORT_PARTS if value == p or value.startswith((f"{p} ", f"{p}:"))), None)
                    if part:
                        return part, value[len(part):].lstrip(": ")
                return name, value
    return None



def _claim_of(facts: "Facts", note: dict) -> tuple[str, str] | None:
    """The check and value of a deviation note that ends `, read <k>`, by its place after the sheet."""
    end = _READ_END_RE.search(note["clause"])
    if end is None:
        return None
    return _check_parts(note["clause"][: end.start()], facts.note_sheet(note["window"], note["unit"]))


# A write an earlier read claimed on a named row, as the estimator reads it: the five claims an
# `owed:` answer may call not needed (unit_report.CLAIM_LISTS).
CLAIM_SAID = {
    "updated": "an update to {row}", "field updates": "a change to {row}",
    "manual updates": "a manual page cited on {row}", "questions linked": "a Question put on {row}",
    "page citations": "a page cited on {row}",
}


def _claim_said(facts: "Facts", note: dict, failed: str) -> str:
    """What a failed check said an earlier read claimed, off the clause it failed with, in plain words."""
    group = facts.group_name(note["window"], note["unit"])
    parts = _check_parts(failed, facts.note_sheet(note["window"], note["unit"]))
    if parts and parts[0] in CLAIM_SAID:
        subject = SUBJECT_RE.search(parts[1])
        row = facts.say(subject.group(0), group) if subject else "an item"
        return CLAIM_SAID[parts[0]].format(row=row)
    if parts:
        return dict(REASONS)[parts[0]]
    return facts.say(failed, group)


def anomaly_gap(note: dict) -> bool:
    """Whether an anomaly note is one the collection of what could not be done prints, by its shape."""
    clause = note["clause"]
    if note["window"] == "3" and (SECTION_NOT_READ_RE.match(clause) or UNSEARCHED_RE.match(clause)
                                  or BOUND_REACHED_RE.match(clause)):
        return True
    if note["window"] == "3" and (FOUND_LATER_RE.match(clause) or OTHER_PACKAGE_RE.match(clause)):
        return True
    trades = TRADES_NOT_KNOWN_RE.match(clause)
    return bool(PICTURE_RE.match(clause) or (trades and trades.group(2) == note["unit"]))


# --------------------------------------------------------------------------- #
# What the run could not do: one collection
# --------------------------------------------------------------------------- #

def _general_notes_found(facts: Facts) -> dict | None:
    """The run's general notes findings off `general_notes.findings`, once; None where they cannot be read."""
    if not hasattr(facts, "_general_notes"):
        facts._general_notes = facts._guard("the general notes I listed while reading the sheets",
                                            lambda: general_notes.findings(facts.folder), None)
    return facts._general_notes


def _listed(names: list[str]) -> str:
    return ", ".join(dict.fromkeys(names))


def general_note_gaps(facts: Facts) -> list[tuple[tuple, str, str]]:
    """
    Each way the run's general notes reached no row, said once for the run in the report's first
    person and the estimator's words: by sheet number and standard, never by a file, a box, a unit
    or a note's number. A skipped sheet is named among the skipped units already.
    """
    found = _general_notes_found(facts)
    if not found:
        return []
    out: list[tuple[tuple, str, str]] = []
    not_known = list(dict.fromkeys(facts.unit_name(window, unit) for window, unit, _why in found["not_known"]))
    if not_known:
        one = len(not_known) == 1
        out.append((("general notes", "not known"), "general notes on sheets I could not confirm",
                    f"I could not confirm my reading of {'that sheet' if one else 'those sheets'}, so any standards "
                    f"in {'its' if one else 'their'} general notes reached no row: {_listed(not_known)}."))
    not_read = []
    for window, unit, entry in found["not_read"]:
        sheet = re.match(r"^([^|\s](?:[^|]*?[^|\s])?) p[1-9][0-9]*(?: |$)", entry)
        not_read.append(sheet.group(1) if sheet else facts.unit_name(window, unit))
    if not_read:
        n = len(not_read)
        out.append((("general notes", "not read"), "general notes I could not read back",
                    f"I could not read back {_plural(n, 'general note')} I wrote down, so "
                    f"{'its standard' if n == 1 else 'their standards'} reached no row: {_listed(not_read)}."))
    if found["earlier"]:
        n = len(found["earlier"])
        out.append((("general notes", "earlier"), "general notes on sheets read with an earlier version",
                    f"I read {_plural(n, 'sheet')} with an earlier version of Plumlayer that did not list general "
                    f"notes, so the standards in {'its' if n == 1 else 'their'} general notes reached only the rows "
                    f"that stood when {'the' if n == 1 else 'each'} sheet was read."))
    if found["no_sheet"]:
        n = len(found["no_sheet"])
        out.append((("general notes", "no sheet"), "general notes on pages with no sheet number",
                    f"{_cap(_plural(n, 'general note'))} {'appears' if n == 1 else 'appear'} only on drawing pages "
                    f"with no sheet number, so {'its standard' if n == 1 else 'their standards'} reached only the "
                    f"rows that stood when I read {'it' if n == 1 else 'them'}."))
    if found["unplaced"]:
        n = len(found["unplaced"])
        said = [f"{note['sheet']} ({note['standard']})" for note in found["unplaced"]]
        out.append((("general notes", "unplaced"), "general notes that match no package's trade",
                    f"{_cap(_plural(n, 'general note'))} {'matches' if n == 1 else 'match'} no package's trade, "
                    f"so {'its standard' if n == 1 else 'their standards'} reached no row: {_listed(said)}."))
    return out


# A sheet reader's `text read:` value for a page whose text is not its own text layer: a scan.
SCANNED_TEXT_RE = re.compile(r"^(?:ocr|textlayerandocr)\b")
# The sheet types whose lines read as whole sentences, which a reader reads from their text alone.
WORDS_SHEET_TYPES = ("notes", "cover-index")
def read_from_picture(pages_read: str) -> bool:
    """
    Whether a `pages read:` value states that the page was read from its picture: the reader's own
    words `read from the picture` or `read from its picture`, in any capitals, in a piece of the
    line whose own clause does not take them back. A render named without those words is no such
    statement. The report check reads the statement by the same rule
    (`unit_report.picture_statements_in`), so the two never disagree on a line.
    """
    return unit_report.picture_statements_in(pages_read)[0]


def latest_report_text(facts: Facts, window: str, unit: str, kind: str) -> str | None:
    """
    The latest read's own report of a unit of windows 1 and 2, where the report check reads it
    whole: `<unit>.md`, or `<unit>.read-<n>.md` where the runner renamed it, as the summary takes
    it. None where neither is on file or the report is cut off.
    """
    try:
        history = pass_summary.unit_report_script.unit_history(facts.folder / pass_summary.LEDGER_NAME, window, unit)
        read = history["latest"][0] if history["latest"] else history["dispatches"]
        path = pass_summary.unit_report(facts.folder / pass_summary.REPORTS_FOLDER, unit, read, history["dispatches"])
        text = unit_report.report_text(path.read_bytes())
    except Exception:
        return None
    if not text or unit_report.problems(text, kind)[0]:
        return None
    return text


def text_only_sheets(facts: Facts) -> list[tuple[str, str, str]]:
    """
    Each sheet of windows 1 and 2, skipped or verified ok, whose latest read's own report gives a
    scanned page (`text read:` of `ocr` or `textLayerAndOcr`) and does not say on `pages read:`
    that the page was read from its picture (`read_from_picture`), a render named without those
    words being no such statement: a sheet read from its text alone. A sheet whose type reads as sentences (WORDS_SHEET_TYPES), a
    file's repeated lines and a unit with no whole report on file are left out. Each with its
    window, unit and sheet.
    """
    out: list[tuple[str, str, str]] = []
    for window, kind in (("1", "vocabulary"), ("2", "sheet")):
        for unit in [*facts.ok[window], *facts.skipped[window]]:
            if plan_inventory._is_repeated_unit(unit):
                continue
            text = latest_report_text(facts, window, unit, kind)
            if not text:
                continue
            found = unit_report.sections(text, unit_report.LABELS[kind])
            if not SCANNED_TEXT_RE.match(unit_report.text_read_of(found).lower()):
                continue
            if read_from_picture(" ".join(found.get("pages read") or [])):
                continue
            sheet_type, _why = unit_report.scan_sheet_type(facts.folder, kind, unit)
            if sheet_type in WORDS_SHEET_TYPES:
                continue
            out.append((window, unit, facts.unit_name(window, unit)))
    return sorted(out, key=lambda found: (found[0], found[2]))


LEFT_SHAPES_TITLE = "Items the manual parts left in a shape their rules do not give"
# The runner's wording note on a manual part's left item outside the five shapes its rules give
# (`unit_report.left_reason_findings`), after the sheet the note names.
LEFT_REASON_NOTE_RE = re.compile(r"(?:^| )wording left reasons: (.+)$")


def left_reason_items(facts: Facts) -> dict[str, list[str]]:
    """
    Each manual part's left item that its report check read outside the five shapes, by package,
    as the wording note gives it, each item once. The check never failed a read for one, so these
    are words for the estimator to read, never a failure.
    """
    out: dict[str, list[str]] = {}
    for note in facts.led["notes"]:
        if note["window"] != "3" or note["kind"] != "deviation":
            continue
        found = LEFT_REASON_NOTE_RE.search(note["clause"])
        if found is None:
            continue
        group = facts.group_name(note["window"], note["unit"])
        said = facts.say(found.group(1).strip(), group)
        items = out.setdefault(group, [])
        if said not in items:
            items.append(said)
    return out


def general_note_looks(facts: Facts) -> tuple[list[str], list[str]]:
    """
    Off each standard lines unit's and manual part's own report, where its latest read verified ok
    and the report is on file and whole: each note it left off rows, and each note it did not
    reach to compare, by the package, the note's sheet and its standard. A printed note the latest
    read named nowhere after it was sent back once is said the same way, off the runner's
    `anomaly general note not reached:` note of that read (GENERAL_NOTE_NOT_REACHED_RE): a manual
    part's as not compared with the manual, a standard lines unit's as left off the package's rows.
    That note is the report check's own finding, so it is said whatever the latest read ended in,
    a read that failed another check and left its unit skipped among them.
    """
    left: list[str] = []
    not_reached: list[str] = []
    for note in facts.led["notes"]:
        found = GENERAL_NOTE_NOT_REACHED_RE.match(note["clause"]) if note["kind"] == "anomaly" else None
        planned = facts.plan3["units"].get(note["unit"]) if found and note["window"] == "3" else None
        latest = facts.led["latest"].get(("3", note["unit"])) if planned else None
        if not planned or not latest or note["attempt"] != latest["attempt"]:
            continue
        sheet, standard = found.group(1).strip(), found.group(3).strip()
        if planned["kind"] == "manual":
            not_reached.append(f"{planned['package']}: the general note on {sheet} that names {standard} "
                               f"was not compared with the manual")
        elif planned["kind"] == "standard":
            left.append(f"{planned['package']}: the general note on {sheet} that names {standard} was not "
                        f"reached, so it is on none of the package's rows")
    for unit, planned in facts.plan3["units"].items():
        if planned["kind"] not in ("standard", "manual") or unit not in facts.ok["3"]:
            continue
        state, path = facts.report_state(unit, planned["kind"])
        if state != "reader" or path is None:
            continue
        try:
            text = unit_report.report_text(path.read_bytes()) or ""
        except OSError:
            continue
        found = unit_report.sections(text, unit_report.LABELS[planned["kind"]])
        if planned["kind"] == "standard":
            for entry in unit_report._report_items(found.get("general notes", [])):
                shaped = unit_report.GENERAL_NOTE_RE.match(entry)
                if shaped and not unit_report._is_none([shaped.group(6)]):
                    left.append(f"{planned['package']}: the general note on {shaped.group(2)} that names "
                                f"{shaped.group(3)} was left off {shaped.group(6).strip().rstrip('.')}")
            continue
        for entry in unit_report._report_items(found.get("general notes compared", [])):
            shaped = unit_report.COMPARED_NOTE_RE.match(entry)
            if shaped and shaped.group(6).strip() == unit_report.NOT_REACHED:
                not_reached.append(f"{planned['package']}: the general note on {shaped.group(2)} that names "
                                   f"{shaped.group(4)} was not compared with the manual")
    return left, not_reached


def gaps(facts: Facts) -> list[dict]:
    """
    Everything the run could not read, match, search or check, each once, with the few words the
    short version names it by. The report's `What I could not read` and the short version's
    `Could not read` both print this list. Each entry is told apart from another by what it is
    about, its unit, read, file, section and pages, and by what was found, left or given as the
    reason, never by the sentence it prints, so two gaps whose sentences read alike are both named.
    The one exception is a manual section not read: each such sentence names the pages the part's
    report or the plan gives, and one that reads word for word as one already printed is not
    printed again.
    """
    out: list[dict] = []
    seen: set[tuple] = set()
    led = facts.led

    def add(key: tuple, name: str, line: str, unit: tuple[str, str] | None = None) -> None:
        """One entry; `unit` the window and id of a unit read and not confirmed, skipped or asked for."""
        if key not in seen:
            seen.add(key)
            out.append({"name": name, "line": line, "unit": unit})

    # A sheet is named once for its picture. The scanned sheets whose latest whole report says they
    # were read from their text alone, and each part of a sheet a read's note names as not read from
    # its picture, in the reader's words. A skipped sheet says both inside its own entry; a sheet
    # read from its text alone says its parts inside that one entry; any other part is an entry,
    # with its sheet and page, a part noted by a skipped package unit or recheck among them, since
    # that unit's entry names no sheet.
    text_alone = text_only_sheets(facts)
    alone_skipped = {(window, unit) for window, unit, _sheet in text_alone if unit in facts.skipped[window]}

    def skipped_sheet(window: str, unit: str) -> bool:
        """Whether a unit is one sheet of windows 1 or 2, skipped: its own entry names the sheet."""
        return window in ("1", "2") and unit in facts.skipped[window] and facts.unit_kind(window, unit) == "sheet"

    picture_parts: dict[tuple[str, str], list[str]] = {}
    for note in led["notes"]:
        picture = PICTURE_RE.match(note["clause"]) if note["kind"] == "anomaly" else None
        if picture:
            said = facts.say(picture.group(3), facts.group_name(note["window"], note["unit"]))
            parts = picture_parts.setdefault((note["window"], note["unit"]), [])
            if said not in parts:
                parts.append(said)
    # Each skipped unit, with the reason off its last read and what that read may have left off.
    for window in ("1", "2", "3"):
        for unit, clause in facts.skipped[window].items():
            times = re.search(r"read ([1-9][0-9]*) times", clause)
            k = times.group(1) if times else "two"
            name = facts.manual_name(unit) if window == "3" else facts.unit_name(window, unit)
            reason, missing = facts.skip_failure(window, unit)
            planned = facts.plan3["units"].get(unit) if window == "3" else None
            if planned and planned["kind"] == "standard":
                missing = [*missing, f"Some of {planned['package']}'s standard lines may be missing, and its review added none."]
            # What may be missing where any failed check names it; otherwise only what is known.
            said = f"{' '.join(missing)} Anything it wrote stays on the scope list." if missing else NOT_CONFIRMED
            kind = facts.unit_kind(window, unit)
            check = {
                "sheet": "Check this sheet yourself.",
                "repeated": "Check the notes printed on that file's sheets against the scope list yourself.",
            }.get(kind, "Check it yourself.")
            line = (
                f"{_cap(name)}: I read it {k} times and could not confirm what I wrote. "
                f"The last time, {reason}. {said} {check}"
            )
            if window == "1" and not plan_inventory._is_repeated_unit(unit):
                line += (
                    " It was read first for the marks and terms the later sheets use, and it was not "
                    "read again with them, so those sheets may be less complete for it."
                )
            if planned and planned["kind"] == "review":
                line += f" The headings and the order of the items on {planned['package']} were not settled."
            if unit in facts.withdrawn[window]:
                line += " You asked for it to be read again, and it could not be read again in this run."
            if (window, unit) in alone_skipped and SCAN_FAILURE not in reason:
                line += " It is a scan, and its last read was from its text alone, without its picture."
            if skipped_sheet(window, unit) and picture_parts.get((window, unit)):
                line += f" A read of it noted a part not read from its picture: {'; '.join(picture_parts[(window, unit)])}."
            add(("skipped", window, unit), name, line, (window, unit))
    # The general notes whose standards reached no row, said once for the run.
    for key, name, line in general_note_gaps(facts):
        add(key, name, line)
    # A sheet the recheck skipped: nothing on it was retired, and its rows are named under the
    # recheck. A retire unit skipped: its items are named there for him to check.
    raised_on_skipped = skipped_recheck_questions(facts.folder, facts.led)
    for unit, clause in facts.skipped["r"].items():
        times = re.search(r"read ([1-9][0-9]*) times", clause)
        k = times.group(1) if times else "two"
        name = facts.asked_name("r", unit)
        if RETIRE_UNIT_RE.search(unit):
            line = (f"The items no longer on the new drawings: I tried {k} times to retire them and could "
                    f"not confirm that they are retired, so check each one; they are named under the "
                    f"recheck of the new drawings.")
        else:
            line = (f"{_cap(name)}: the recheck read its rows {k} times and could not confirm what it found, so "
                    f"no item on it was retired; its rows are named under the recheck of the new drawings.")
            # A Question a read of it raised stays on the project whatever its check found.
            # Each is said as the names lookup gives it: its RFI number, or "the Question" and its title.
            titles = [facts.names[qid] for qid in raised_on_skipped.get(unit, []) if qid in facts.names]
            if titles:
                line += (f" A read of it raised {' and '.join(titles)}, which {'stays' if len(titles) == 1 else 'stay'} "
                         f"on the project; check {'it' if len(titles) == 1 else 'each'} before it is sent.")
        add(("skipped", "r", unit), name, line, ("r", unit))
    # Each unit he asked to read again whose asked-for read has not settled.
    for window in ("1", "2", "3", "r"):
        for unit in facts.asked.get(window, {}):
            if unit in facts.ok[window] or unit in facts.skipped[window]:
                continue
            name = facts.asked_name(window, unit)
            add(("asked", window, unit), name,
                f"You asked for {name} to be read again, and it was not read again before this report.", (window, unit))
    # Every other `unread` note, whatever its clause.
    for note in led["notes"]:
        if note["kind"] != "unread" or plan_inventory.SKIPPED_NOTE_RE.search(" " + note["clause"]):
            continue
        clause = note["clause"]
        group = facts.group_name(note["window"], note["unit"]) if note["unit"] != "-" else "the sheets"
        repeated = UNREAD_FILE_RE.match(clause)
        listed = UNREAD_BLOCKS_RE.match(clause)
        section = UNREAD_SECTION_RE.match(clause) if note["window"] == "3" else None
        if repeated:
            where = facts.file_said(repeated.group(1))
            add(("repeated lines", repeated.group(1)), f"the notes {where} repeats",
                f"The notes repeated across the sheets of {where} were not read once for the file: "
                f"{facts.say(repeated.group(2), group)}. Its sheets were planned to be read whole instead.")
        elif listed:
            where = facts.file_said(listed.group(1))
            add(("blocks not listed", listed.group(1)), f"notes {where} repeats",
                f"{_plural(int(listed.group(2)), 'block')} of the notes repeated across the sheets of {where}, "
                f"{_plural(int(listed.group(3)), 'line')}, were not listed: {facts.say(listed.group(4), group)}. "
                f"Its sheets were planned to be read whole instead.")
        elif section:
            add(("section", note["unit"], section.group(1), section.group(2), section.group(3)),
                f"section {section.group(1)}", f"For {group}, {facts.say(clause, group)}.")
        else:
            add(("unread", note["window"], note["unit"], clause), group,
                f"{_cap(group)}: not read: {facts.say(clause, group)}.")
    # A skipped sheet said what its picture left unread in its own entry above, and gets no second
    # line here, whatever check its last read failed.
    text_only = [(window, unit, sheet) for window, unit, sheet in text_alone if unit not in facts.skipped[window]]
    whole_sheet = {(window, unit) for window, unit, _sheet in text_only}
    # Each part of a scanned sheet not read from its picture, on a sheet neither skipped nor read
    # from its text alone.
    for note in led["notes"]:
        picture = PICTURE_RE.match(note["clause"]) if note["kind"] == "anomaly" else None
        if not picture:
            continue
        if (note["window"], note["unit"]) in whole_sheet or skipped_sheet(note["window"], note["unit"]):
            continue
        group = facts.group_name(note["window"], note["unit"])
        body = facts.say(note_body(note), group)
        add(("picture", picture.group(1), picture.group(2), picture.group(3)), f"{picture.group(1)} (a scan)",
            f"{body}. It is a scan, and I could not read that part from its picture, so some of what is drawn there may not be on an item.")
    # Each scanned sheet its latest read's own report says was read from its text alone.
    for window, unit, sheet in text_only:
        parts = picture_parts.get((window, unit), [])
        noted = f" Its reader noted: {'; '.join(parts)}." if parts else ""
        add(("text only", window, unit), f"{sheet} (a scan)",
            f"{sheet}: it is a scan, and I read it from its text alone, without its picture, so anything drawn on it "
            f"that is not printed as text, such as a plan's linework or a detail's parts, may not be on an item.{noted}")
    # What the index left uncited, every kind it counts, off the last index line.
    index_lines = [line for line in led["phases"] if line.startswith("phase: index built")]
    if index_lines:
        figures = dict(re.findall(r"([A-Za-z]+) (\d+)", index_lines[-1]))
        known = {kind for kind, _line, _name in INDEX_KINDS}
        for kind, line, name in INDEX_KINDS:
            n = int(figures.get(kind, 0))
            if n:
                add(("index", kind), _counted(f"{{n}} {name}", n), _counted(line, n))
        other = sum(int(n) for kind, n in figures.items() if kind not in known)
        if other:
            add(("index", "other"), _counted(f"{{n}} {INDEX_OTHER[1]}", other), _counted(INDEX_OTHER[0], other))
    # Sheets left out at the start, or by the delivery's plan.
    window_1 = facts.window_1 or {}
    excluded = [key.split("@")[0] for key in window_1.get("excluded", []) or [] if isinstance(key, str)]
    if excluded:
        reasons = "; ".join(f"{e.get('pattern')}: {e.get('reason')}" for e in window_1.get("exclude", []) or [] if isinstance(e, dict))
        add(("left out",), "sheets left out at the start",
            f"Left out of the read plan at the start: {', '.join(dict.fromkeys(excluded))}" + (f" ({reasons})" if reasons else "") + ".")
    left_by_plan = window_1.get("leftByPlan") or []
    left_sheets = [key.split("@")[0] for key in left_by_plan if isinstance(key, str)]
    if left_sheets:
        add(("left by plan",), "sheets the delivery's plan left",
            f"Left unread by the plan you approved for this delivery: {', '.join(dict.fromkeys(left_sheets))}.")
    # Manual sections, or runs of their pages, no unit of the plan reads. A skipped manual part's
    # pages are named with the part, by its sections and pages, above.
    for item in facts.plan3["omissions"]:
        if item["reason"] == plan_inventory.NOT_READ_SKIPPED:
            continue
        package = facts.plan3["units"].get(item["unit"], {}).get("package") or facts.package_of_unit(item["unit"])
        pages = f" pages {item['pages'][0]} to {item['pages'][1]}" if item.get("pages") else ""
        add(("omitted", item["unit"], item["code"], item.get("pages")), f"section {item['code']}{pages}",
            f"Section {item['code']}{pages} for {package}: no unit read it, because {item['reason']}.")
    # A manual part's section not read is named once for that part. Where the part's latest read
    # verified ok and its own report of that read is on file and whole, the entry built from that
    # report, below, is the one: it holds the current reason and the pages left. Otherwise (the part
    # skipped, never verified ok, or its report lost or not on file) the part's latest `section ...
    # not read` anomaly is, with the pages the plan gave the part, so two parts of one section are
    # told apart by their pages; an earlier anomaly of that part and section is history.
    _read, part_known, _by_package, _gone = facts.manual_pages()
    standing = {
        unit for unit, planned in facts.plan3["units"].items()
        if planned["kind"] == "manual" and unit in facts.ok["3"] and unit not in part_known
        and facts.report_state(unit, "manual")[0] == "reader"
    }
    section_notes: dict[tuple[str, str], re.Match] = {}
    for note in led["notes"]:
        section = SECTION_NOT_READ_RE.match(note["clause"]) if note["kind"] == "anomaly" and note["window"] == "3" else None
        if section:
            section_notes.pop((note["unit"], section.group(1)), None)
            section_notes[(note["unit"], section.group(1))] = section
    section_said: set[str] = set()

    def add_section(key: tuple, name: str, line: str) -> None:
        """A manual section's gap, where no gap already printed reads the same sentence."""
        if line not in section_said:
            section_said.add(line)
            add(key, name, line)

    used_notes: set[tuple[str, str]] = set()
    for (unit, code), section in section_notes.items():
        if unit in standing:
            continue
        planned = facts.plan3["units"].get(unit) or facts.gone_units.get(unit, {})
        used_notes.add((unit, code))
        pages = "; ".join(f"pages {a} to {b}" for c, a, b in planned.get("spans", []) if c == code) \
            if planned.get("kind") == "manual" else ""
        group = facts.group_name("3", unit)
        add_section(("not read", unit, code), f"section {code}",
                    f"{group}: section {code}{f' ({pages})' if pages else ''} not read: "
                    f"{facts.say(section.group(2), group)}.")
    # Each section and family a verified review or manual part did not check, off its own report, by
    # the shapes its producer writes, and an entry in none in its own words. A manual part's section
    # left unread is named here, with its pages, and its anomaly above adds nothing. Each entry's key
    # holds its reason, so two reasons for one section are both named.
    no_sections: list[str] = []
    no_manual = False
    checked = facts.not_checked()
    # A review's `not read` or `not known` entry copies the notes script's line for a gap of its
    # package's section: where the collection already names that section of that package as a part's
    # gap (a skipped part, or one whose report was lost or is not on file), a part's anomaly or a
    # plan omission, it is the same gap, named once, there.
    named_sections = {
        (_review_of(part), code)
        for part, planned in facts.plan3["units"].items()
        if planned["kind"] == "manual" and (part in facts.skipped["3"] or part in part_known)
        for code, _first, _last in planned["spans"]
    }
    named_sections |= {(_review_of(item["unit"]), item["code"]) for item in facts.plan3["omissions"]}
    named_sections |= {
        (_review_of(unit), code) for unit, code in used_notes
        if facts.plan3["units"].get(unit, {}).get("kind") == "manual"
    }
    named_sections |= {
        (_review_of(item["unit"]), part.group(1)) for item in checked
        if item["kind"] == "manual" and (part := PART_UNREAD_RE.match(item["entry"]))
    }
    for item in checked:
        unit, package, entry = item["unit"], item["package"], item["entry"]
        said = facts.say(entry, package)
        if item["label"] == "families not checked":
            referral = FAMILY_REFERRAL_RE.match(entry)
            if referral:
                add(("family", unit, entry), f"{referral.group(1)} for {package}",
                    f"{package}: {facts.say(referral.group(1), package)} was not checked against the manual. Section "
                    f"{referral.group(2)} was named for it, and the first two pages read there did not settle it.")
            else:
                add(("family", unit, entry), f"a family of items for {package}",
                    f"{package}: a family of items was not checked against the manual: {said}.")
            continue
        unread = REVIEW_UNREAD_RE.match(entry) if item["kind"] == "review" else None
        spent = REVIEW_SPENT_RE.match(entry) if item["kind"] == "review" else None
        notes_unread = REVIEW_NOTES_UNREAD_RE.match(entry) if item["kind"] == "review" else None
        part = PART_UNREAD_RE.match(entry) if item["kind"] == "manual" else None
        owners = OWNERS_WORK_RE.match(entry)
        if part:
            code = part.group(1)
            pages = "; ".join(f"pages {a} to {b}" for c, a, b in item["unread"] if c == code)
            add_section(("not read", unit, code), f"section {code} for {package}",
                        f"Manual pages for {package} (section {code}{', ' + pages if pages else ''}): not read, because "
                        f"{PART_UNREAD_SAID[part.group(2)]}.")
        elif unread and (_review_of(unit), unread.group(1)) in named_sections:
            continue
        elif unread:
            why = facts.say(re.sub(r"^not known, ", "", unread.group(3)), package)
            add(("checked", unit, unread.group(1), unread.group(2), unread.group(3)), f"section {unread.group(1)} for {package}",
                f"{package}: section {unread.group(1)} was not checked against the drawings, since "
                + (f"its manual pages were not read ({why})." if unread.group(2) == "not read" else
                   f"which of its manual pages were read is not known ({why})."))
        elif spent:
            add(("checked", unit, spent.group(1), "searches spent"), f"section {spent.group(1)} for {package}",
                f"{package}: section {spent.group(1)} was not checked for work no sheet shows, because the "
                f"review's searches ran out first.")
        elif notes_unread:
            add(("checked", unit, notes_unread.group(1), "notes not read"), f"section {notes_unread.group(1)} for {package}",
                f"{package}: section {notes_unread.group(1)} was not checked, because the review did not read "
                f"the part of the manual notes that holds it.")
        elif owners:
            # Each part of the section, and its review, names the owner's work: one entry a package's section.
            add(("owner's work", _review_of(unit), owners.group(1)), f"section {owners.group(1)} for {package}",
                f"{package}: section {owners.group(1)} is work the owner contracts for, so it was not checked "
                f"as this package's work.")
        elif NO_SECTIONS_RE.match(entry):
            no_sections.append(package)
        elif NO_MANUAL_RE.match(entry):
            no_manual = True
        else:
            add(("checked", unit, entry), f"a section for {package}",
                f"{package}: a section was not checked: {said}.")
    if no_sections:
        add(("no sections",), "packages with no manual section",
            f"No manual section is on {', '.join(dict.fromkeys(no_sections))}, so no section was checked for "
            f"{'it' if len(set(no_sections)) == 1 else 'them'}.")
    if no_manual:
        add(("no manual",), "the project manual",
            "No project manual was read in, so no review checked the drawings against one.")
    # Each standard line whose condition a review found after the line was written or left: the
    # review writes nothing for it, so the estimator decides.
    for note in led["notes"]:
        later = FOUND_LATER_RE.match(note["clause"]) if note["kind"] == "anomaly" and note["window"] == "3" else None
        if later:
            group = facts.group_name("3", note["unit"])
            line, where, what = (facts.say(part.strip(), group) for part in later.groups())
            add(("found later", note["unit"], *(part.strip() for part in later.groups())),
                f"the standard line {line} for {group}",
                f"{group}: the review found the condition of the standard line {line} at {where} after the "
                f"line was written or left ({what}), and wrote nothing for it. Check the line yourself.")
    # Each package whose review reached its allowance and whose second review took what it left.
    for unit, planned in facts.plan3["units"].items():
        if planned["kind"] == "review" and facts.taken_by_second(unit):
            package = planned["package"]
            add(("second review", unit), f"the second review of {package}",
                f"{package}: Claude reviewed this package a second time, after using every drawing search or "
                f"page one review allows. Anything the second review left is named below.")
    # A review that reached one of its bounds: the limit, then what it left, in the review's words. A
    # first review's bound whose work its second review took is left out, and the second names what
    # it left: every bound where the second reviewed the package whole, and the allowance's where it
    # continued the first, which takes the steps the allowance left and no other read's.
    for note in led["notes"]:
        bound = BOUND_REACHED_RE.match(note["clause"]) if note["kind"] == "anomaly" and note["window"] == "3" else None
        taken = facts.taken_by_second(note["unit"]) if bound else None
        if taken == "whole" or (taken == "continue" and bound.group(1).strip().lower() in unit_report.ALLOWANCE_BOUNDS):
            continue
        if bound:
            group = facts.group_name("3", note["unit"])
            which = "second review" if _review_of(note["unit"]) != note["unit"] else "review"
            add(("bound", note["unit"], bound.group(1), bound.group(3)), f"{group}: {bound.group(1)}",
                f"{_cap(group)}: the {which} stopped at its limit of {bound.group(2)} {bound.group(1)}. What the "
                f"{which} left, in its report's words: “{facts.say(bound.group(3), group)}”.")
    # Words a review could not search.
    unsearched: dict[str, list[str]] = {}
    for note in led["notes"]:
        words = UNSEARCHED_RE.match(note["clause"]) if note["kind"] == "anomaly" and note["window"] == "3" else None
        if words:
            found = unsearched.setdefault(facts.group_name("3", note["unit"]), [])
            if words.group(1) not in found:
                found.append(words.group(1))
    for package, words in unsearched.items():
        add(("unsearched", package), f"searches for {package}",
            f"{package}: I could not search for {', '.join(words)}, so I may have missed work for this "
            f"package. Search them in the drawings on plumlayer.com.")
    # Window 3 units whose pages read are not known: a report written from the record, or none on file.
    _pages, not_known, _by_package, _gone = facts.manual_pages()
    restored_units = [
        note["unit"] for note in led["notes"]
        if note["window"] == "3" and note["kind"] == "deviation"
        and (m := RESTORED_RE.match(note["clause"])) and m.group(1) == note["unit"]
    ]
    for unit in [*restored_units, *[u for u, state in not_known.items() if state == "restored"]]:
        name = facts.manual_name(unit)
        add(("pages", unit), f"{name}'s pages",
            f"{_cap(name)}: its reader's report was lost, so I wrote it from the record; which pages it "
            f"opened and what it searched are not known.")
    for unit, state in not_known.items():
        if state == "none" and unit not in restored_units:
            name = facts.manual_name(unit)
            add(("pages", unit), f"{name}'s pages",
                f"{_cap(name)}: it was checked, but no report of its last read is on file, so which pages "
                f"it read is not known.")
    # Reads whose trades are not known, each by its unit and read.
    for note in led["notes"]:
        trades = TRADES_NOT_KNOWN_RE.match(note["clause"]) if note["kind"] == "anomaly" else None
        if trades and trades.group(2) == note["unit"]:
            name = facts.manual_name(note["unit"]) if note["window"] == "3" else facts.unit_name(note["window"], note["unit"])
            add(("trades", note["window"], note["unit"], trades.group(1)), f"{name}'s trades",
                f"{_cap(name)}, read {trades.group(1)}: the trades it wrote to are not known, so a later "
                f"pass on an addendum may leave out a package it wrote to.")
    # Deviation notes of a window's boundary, and any other deviation with no read ending. Names a
    # boundary took off the record so its scan could run are history, in the detail part.
    for note in led["notes"]:
        if note["kind"] != "deviation" or _READ_END_RE.search(note["clause"]):
            continue
        clause = note["clause"]
        if note["unit"] == "-" or note["pass"] == "boundary":
            when = f"the end of window {note['window']}"
            scan = SCAN_NOT_RUN_RE.match(clause)
            if scan:
                add(("scan", note["window"]), f"the check for work written twice at {when}",
                    f"At {when}, the check for the same work written by two groups of sheets read side "
                    f"by side was not run: the names of {_plural(int(scan.group(1)), 'reading')}' items were missing.")
            elif not NAMES_FETCHED_RE.match(clause):
                add(("boundary", note["window"], clause), f"a note at {when}",
                    f"At {when}: {facts.say(clause, 'the sheets')}.")
            continue
        if any(pattern.search(clause) for pattern, _words in BOOKKEEPING):
            continue
        name = facts.unit_name(note["window"], note["unit"])
        if NO_SHEET_CITED_RE.match(clause):
            add(("no sheet", note["window"], note["unit"]), name,
                f"{_cap(name)}: its reading cited no sheet, so nothing it wrote is tied to the sheet. Check it yourself.")
        else:
            add(("deviation", note["window"], note["unit"], clause), name,
                f"{_cap(name)}: {facts.say(clause, facts.group_name(note['window'], note['unit']))}.")
    # The schedules and legends on no trade at the close: no package's review reads their codes.
    unplaced, why = kinds_on_no_trade(facts.folder)
    if why is not None:
        add(("kinds",), "the list of schedules and legends",
            f"The list of schedules and legends could not be read at the close: {why}.")
    elif unplaced:
        add(("kinds",), "schedules and legends on no trade",
            "These schedules and legends were on no trade at the close, so no package's review took their codes in "
            "from its own schedules: " + ", ".join(f"{label} ({_plural(count, 'code')})" for label, count in unplaced)
            + ".")
    return out


def kinds_on_no_trade(folder: Path) -> tuple[list[tuple[str, int]], str | None]:
    """
    Each kind the close's copy of `list_definition_kinds` shows on no trade with codes under it, as
    its label and its count of codes, and why the copy could not be read where it could not. A kind
    with no codes, or on a trade, is not named.
    """
    path = folder.joinpath(*CLOSE_FOLDER, KINDS_NAME)
    if not path.is_file():
        return [], "the close's copy of it is not on file"
    data = _json(path)
    kinds = data.get("kinds") if isinstance(data, dict) else None
    if not isinstance(kinds, list) or not all(isinstance(kind, dict) for kind in kinds):
        return [], "the close's copy of it is not the list Plumlayer gives"
    out: list[tuple[str, int]] = []
    for kind in kinds:
        count = kind.get("codeCount")
        if kind.get("belongsToTrade") is None and isinstance(count, int) and count > 0:
            label = kind.get("label") if isinstance(kind.get("label"), str) and kind["label"].strip() else kind.get("kind")
            out.append((str(label), count))
    return out, None


def read_again_line(facts: Facts, collection: list[dict]) -> str | None:
    """
    The line that ends What I could not read where it names a skipped sheet or package part of
    windows 1 to 3: what to type to have one read again, "Read", its name as the list gives it, and
    "again", with one example of each kind the list holds, each the first of its kind. Each name is
    one `lead_pass.py skipped` prints for that unit alone, which the scope-run skill matches. None
    where nothing of those windows was skipped.
    """
    examples: dict[str, str] = {}
    for entry in collection:
        window, unit = entry["unit"] or ("", "")
        if window not in ("1", "2", "3") or unit not in facts.skipped[window]:
            continue
        examples.setdefault(facts.unit_kind(window, unit), entry["name"])
    if not examples:
        return None
    said = [f'"Read {_typed(examples[kind])} again"' for kind, _one, _many in UNIT_KINDS if kind in examples]
    joined = said[0] if len(said) == 1 else ", ".join(said[:-1]) + f" or {said[-1]}"
    return f'To have one of these read again, type "Read", its name as this list gives it, and "again", such as {joined}.'


def _typed(name: str) -> str:
    """A name as it reads after "Read": a manual part's name opens in lower case there."""
    return name[0].lower() + name[1:] if name.startswith("Manual pages") else name


def _item_parts(text: str) -> tuple[str, str | None, str | None]:
    """A left item's what, row and why, its row and why None where it is in no shape with them."""
    match = unit_report._LEFT_ITEM_RE.match(text.strip())
    if match is None:
        return text.strip(), None, None
    return match.group("what").strip(), match.group("row"), match.group("why").strip()


def _items_report(facts: "Facts", review: str) -> Path | None:
    """
    The report a review's item outcomes are read off: the one of its latest verified read, or,
    where that read repaired only the headings or the rows' order, the one of the read that repair
    started from (`unit_report.repair_start`), as the handoff reads it. None where the ledger cannot
    tell which, or that report is not on file whole.

    The ledger alone reads a second review's retry as a repair wherever its own owed lines name
    only a heading or order check. Such a retry reviews the package whole where it still owes its
    first review's checks, and its report says which it was: a repair's `allowance:` reads none.
    So for a second review whose latest read the ledger reads as a repair, the reports are read
    from the latest back, and the first that names an allowance is the one: the whole read the
    repairs after it left standing. None where one of those reports is not on file whole, since
    nothing then says which read holds the outcomes, or where none of them names an allowance.
    """
    try:
        history = unit_report.unit_history(facts.folder / pass_summary.LEDGER_NAME, "3", review)
        read = unit_report.repair_start(history, review)
        latest = history["latest"]
        folder = facts.folder / pass_summary.REPORTS_FOLDER
        if latest is not None and read != latest[0] and unit_report.is_second_review(review):
            for back in range(latest[0], (read or 1) - 1, -1):
                path, _restored, problems = pass_summary.report_of_read(folder, review, back, history["dispatches"], "review")
                if problems:
                    return None
                found = unit_report.sections(unit_report.report_text(path.read_bytes()) or "", unit_report.REVIEW_LABELS)
                if not unit_report._is_none(found.get("allowance", [])):
                    return path
            return None
        if read is None:
            return None
        path, _restored, problems = pass_summary.report_of_read(folder, review, read, history["dispatches"], "review")
    except Exception:
        return None
    return None if problems else path


def _review_note_of(item: dict, notes: list[str]) -> str | None:
    """
    The entry of a review's own `not written:` line that says the same requirement as an item it
    named `not written after looking`: an entry on the item's section and the row the item names
    whose words are the item's, and otherwise the one entry on that section and row. An item that
    names no row is matched by its words alone. None where no entry, or more than one, could be it.
    """
    what, row, _why = _item_parts(item["text"])
    section = unit_report.item_section(item)
    candidates = []
    for note in notes:
        fields = unit_report.not_written_fields(note)
        if fields is None:
            continue
        where = fields[0].split()
        code = where[1] if where and where[0].lower() == "section" and len(where) > 1 else (where[0] if where else "")
        if code != section or (row is not None and fields[2].strip("`") != row):
            continue
        if " ".join(fields[1].split()).lower() == " ".join(what.split()).lower():
            return note
        candidates.append(note)
    return candidates[0] if row is not None and len(candidates) == 1 else None


def item_looks(facts: "Facts") -> tuple[list[str], list[str], set[tuple[str, str]]]:
    """
    The closing report's words for each item a package's manual parts left, off the package's saved
    list and the latest outcome each item took: the first review's latest verified report, replaced
    for each item it names by the second review's. Returns the entries for "Requirements read and
    not written", those for "For you to decide", and the parts' `not written:` lines the list pairs
    with an item that has an outcome other than `gone`, as `(part, line)`, which are left out of the
    parts' own notes. An item written, already written, retired, combined, or put on grain
    questions, door-owned suggestions or the silences adds nothing: the scope list or the line the
    review wrote it on says it already. A package with no saved list adds nothing and leaves out none.
    """
    not_written: list[str] = []
    door: list[str] = []
    paired: set[tuple[str, str]] = set()
    for unit, planned in facts.plan3["units"].items():
        if planned["kind"] != "review" or unit != _review_of(unit):
            continue
        saved = unit_report.load_items(unit_report.items_path(facts.folder, unit))
        if saved is None:
            continue
        outcomes: dict[int, tuple[str, str]] = {}
        # Each review's own `not written:` entries, which the runner copied to the ledger whole.
        review_notes: dict[str, list[str]] = {}
        for review in (unit, unit + unit_report.SECOND_REVIEW_SUFFIX):
            if review not in facts.ok["3"]:
                continue
            path = _items_report(facts, review)
            if path is None:
                continue
            found = unit_report.sections(unit_report.report_text(path.read_bytes()) or "", unit_report.REVIEW_LABELS)
            outcomes.update({number: (review, outcome) for number, outcome in unit_report.item_outcomes(found)})
            review_notes[review] = [" ".join(entry.split())
                                    for entry in unit_report._report_items(found.get("not written", []))
                                    if not unit_report._is_none([entry])]
        group = facts.group_name("3", unit)
        for item in saved[1]:
            review, outcome = outcomes.get(item["number"], (None, None))
            said = unit_report.item_outcome(outcome) if outcome else None
            if said is None:
                continue
            name, match, _charged = said
            if name != "gone" and item.get("not_written"):
                paired.add((item["part"], " ".join(item["not_written"].split())))
            # An item the review looked at and did not write is also on that review's own `not
            # written:` line: said once, in the item's words.
            if name == "not written after looking":
                note = _review_note_of(item, review_notes.get(review, []))
                if note is not None:
                    review_notes[review].remove(note)
                    paired.add((review, note))
            text = item["text"]
            what, row, why = _item_parts(text)
            # The row and the Question are said apart, so the punctuation after them is never read
            # as part of an id.
            for_row = f", for {facts.say(row, group)}" if row and row != "no row" else ""
            why = facts.say(why, group) if why else why
            if name == "kept":
                reshaped = re.match(r"^(retire for|split into) (.+?)(?: for (\S+))? because (.+)$", text)
                kept_as = outcome[len("kept, "):].strip()
                if reshaped and reshaped.group(1) == "retire for":
                    entry = f"A manual part would retire {reshaped.group(2)} because {reshaped.group(4)}; the review kept it as {kept_as}."
                elif reshaped:
                    entry = (f"A manual part would split {reshaped.group(3) or 'an item'} into {reshaped.group(2)} because "
                             f"{reshaped.group(4)}; the review kept it as {kept_as}.")
                else:
                    entry = f"A manual part left “{text}”; the review kept the item as {kept_as}."
                door.append(f"{group}: {facts.say(entry, group)}")
                continue
            if name == "not written after looking":
                entry = f"{what}{for_row}: the review read it and did not write it, because {outcome.split(', ', 1)[1]}."
            elif name == "as the part left it" and item.get("shape") == "no room":
                entry = f"{what}{for_row}: the manual part said the item's description has no room for it."
            elif name == "as the part left it" and item.get("shape") == "no row":
                entry = f"{what}: the manual part read it as needing no row, because {why}."
            elif name == "as the part left it" and item.get("shape") == "open Question":
                entry = f"{what}{for_row}: waits on {why[len('open '):] if why and why.startswith('open ') else 'a Question'}."
            elif name == "handed":
                entry = f"{what}{for_row}: not taken, the review's allowance was reached."
            else:
                continue
            not_written.append(f"{group}: {facts.say(entry.rstrip('.') + '.', group)}")
    return not_written, door, paired


def mark_outstanding(facts: Facts) -> None:
    """
    Mark each `not written:` note still outstanding: the entries of a unit's latest read that
    verified ok, which noted again each one it still did not write, and of every read after it; and
    of every read where none verified ok, a skipped unit among them. A read that verified ok answered
    every earlier entry, written or not needed, so an earlier read's entries are history. A first
    review's entries its second review took are history too, the second noting again each one it
    still did not write: every entry where the second reviewed the package whole, and each one left
    when the allowance was reached where it continued the first, never one another limit left.
    """
    led = facts.led
    for note in led["notes"]:
        if note["kind"] != "anomaly" or not NOT_WRITTEN_RE.match(note["clause"]):
            continue
        ok_reads = [k for k, result in led["results"].get((note["window"], note["unit"]), {}).items() if result == "ok"]
        note["outstanding"] = not ok_reads or note["attempt"] >= max(ok_reads)
        taken = facts.taken_by_second(note["unit"]) if note["window"] == "3" and note["outstanding"] else None
        if taken == "whole" or (taken == "continue" and unit_report.ALLOWANCE_LEFT in note["clause"]):
            note["outstanding"] = False


# --------------------------------------------------------------------------- #
# The report
# --------------------------------------------------------------------------- #

def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _duration(start: str | None, end: str) -> str | None:
    if start is None:
        return None
    try:
        a = datetime.datetime.strptime(start, "%Y-%m-%dT%H:%M:%SZ")
        b = datetime.datetime.strptime(end, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None
    minutes = max(0, int((b - a).total_seconds() // 60))
    return f"{_plural(minutes // 60, 'hour')} {_plural(minutes % 60, 'minute')}"


def _when(stamp: str) -> str:
    return stamp.replace("T", " ").replace("Z", " UTC")


def _guarded(title: str, write) -> list[str]:
    """One section of the report; a section that fails says so and why, and the rest are written."""
    try:
        return write()
    except Exception as e:
        return [f"## {title}", "", f"- This section is not available: it failed ({type(e).__name__}: {str(e)[:200]}).", ""]


def _progress_lines(rows: list[dict]) -> list[str]:
    lines: list[str] = []
    for row in rows:
        said = WINDOW_SAID[row["window"]]
        if row["planned"] is None:
            lines.append(f"- {said}: not planned when this report was written, so none of it was read.")
            continue
        parts = [
            f"{len(row['planned'])} planned",
            f"{len(row['ok'])} read and checked",
        ]
        if row["skipped"]:
            parts.append(f"{len(row['skipped'])} read and not confirmed, named above")
        parts.append(f"{len(row['started'])} started and not finished")
        parts.append(f"{len(row['not_started'])} not started")
        if row["held"]:
            parts.append(f"{_plural(row['held'], 'sheet')} held back for later and not yet planned")
        lines.append(f"- {said}: {', '.join(parts)}.")
    return lines


def build(facts: Facts, stopped: str | None, finished: str) -> tuple[list[str], dict]:
    """The report's lines (body, then detail), and the figures the short version says."""
    led = facts.led
    short: dict = {"could_not": [], "look": 0, "changes": 0, "grain": 0}
    lines: list[str] = []
    collection: list[dict] = []
    progress: tuple[list[dict], bool, bool] = ([], False, False)
    by_trade: dict[str, int] = {}
    by_package: dict[str, list[str]] = {}
    fold_said: list[str] = []
    fold_lines: list[tuple[str, str]] = []
    raised = replied = 0

    def headline() -> list[str]:
        nonlocal by_trade, by_package, raised, replied
        label = facts.run.get("label") if isinstance(facts.run.get("label"), str) else None
        out: list[str] = []
        took = _duration(facts.started(), finished)
        what = f"Scope run on {label}" if label else "Scope run on a drawing set whose label is not available"
        if stopped:
            out += [f"# {what}: stopped {_when(finished)}", "",
                    f"The run stopped before its end: {stopped}. This report covers what it read until then."]
        else:
            out += [f"# {what}: finished {_when(finished)}", "",
                    f"Finished {_when(finished)}, " + (f"{took} after reading started." if took else
                                                      "and how long it took is not known: this run's log does not say when reading started.")]
        out.append("")
        read, total = facts.sheets_read()
        pages, not_known, by_package, gone = facts.manual_pages()
        by_trade = facts.items_by_trade()
        added = sum(by_trade.values())
        updated = facts.summed("updated", ("1", "2", "3"))
        raised = facts.summed("questions", ("1", "2", "3", "r"))
        replied = facts.summed("replied", ("1", "2", "3", "r"))
        combined = sum(
            1 for note in led["notes"]
            if note["window"] == "3" and note["kind"] == "anomaly"
            and (pair := SAME_WORK_RE.match(note["clause"])) and pair.group(1).endswith(", combined")
        )
        manual = f" and {pages} pages of the project manual" if pages else ""
        if pages and gone:
            manual += _gone_pages_said(gone)
        if not_known:
            manual += (f"; {_plural(len(not_known), 'review or manual part', 'reviews or manual parts')} "
                       f"{'was' if len(not_known) == 1 else 'were'} checked whose pages read are not known")
        out.append(
            f"I read {read} of the {total if total is not None else 'planned'} sheets{manual}. "
            f"I added {added} items and updated {updated}. "
            f"The package reviews combined {_plural(combined, 'item')} into another item that carries the same work. "
            f"I raised {raised} Questions and replied on {replied}. Each trade's page on plumlayer.com "
            f"shows its items, and every item lists the sheets that say what it is."
        )
        # Each read he asked for whose latest asked-for read settled.
        asked = [facts.asked_name(window, unit) for window in ("1", "2", "3", "r") for unit in facts.read_again.get(window, {})]
        if asked:
            out += ["", f"Read again at your request: {', '.join(dict.fromkeys(asked))}."]
        trade_said = _trade_names(facts.folder)
        short.update(
            read=read, total=total, added=added, raised=raised,
            by_trade={trade_said.get(code, code): n for code, n in by_trade.items()},
        )
        out.append("")
        return out

    lines += _guarded("The run", headline)

    def could_not_read() -> list[str]:
        nonlocal collection, progress
        collection = gaps(facts)
        short["could_not"] = [entry["name"] for entry in collection if not entry["unit"]]
        short["not_confirmed"] = [entry["name"] for entry in collection if entry["unit"]]
        short["not_confirmed_kinds"] = [facts.unit_kind(*entry["unit"]) for entry in collection if entry["unit"]]
        short["read_again"] = read_again_line(facts, collection)
        progress = facts.progress()
        rows, complete, all_ok = progress
        out = ["## What I could not read", ""]
        if collection:
            out += [f"- {entry['line']}" for entry in collection]
            if short["read_again"]:
                out += ["", short["read_again"]]
        elif complete and all_ok:
            out.append("Nothing. Every sheet and manual page planned was read and checked.")
        else:
            out.append("Nothing is named here, but the run did not finish everything it planned: how far it got is below.")
        out.append("")
        if stopped or not complete:
            out += ["## How far the run got", ""]
            out += _progress_lines(rows)
            out.append("")
        return out

    lines += _guarded("What I could not read", could_not_read)

    def questions() -> list[str]:
        # The copy is `list_questions` over the whole project. It gives the open counts beside the
        # counts of every Question; a copy from a server that gives no open counts is printed as
        # every Question, under the heading that says so, so no figure is called open that is not.
        counts = _json(facts.folder.joinpath(*CLOSE_FOLDER, "questions.json"))
        trade_names = _trade_names(facts.folder)

        def field(name: str):
            return counts.get(name) if isinstance(counts, dict) else None

        open_shape = (isinstance(field("openTradeCounts"), dict) and isinstance(field("openEveryTradeCount"), int)
                      and isinstance(field("openUntradedCount"), int))
        names = (("openTradeCounts", "openEveryTradeCount", "openUntradedCount") if open_shape
                 else ("tradeCounts", "everyTradeCount", "untradedCount"))
        trades, every, untraded = (field(name) for name in names)
        title = OPEN_QUESTIONS_TITLE if open_shape else QUESTIONS_TITLE
        out = [f"## {title}", ""]
        if isinstance(trades, dict) and isinstance(every, int) and isinstance(untraded, int):
            # Each trade's count, as the server gives it, already includes the every-trade
            # Questions. It is printed as it stands, the figure the trade's page holds, and said so,
            # so the every-trade figure beside it never reads as one to add.
            if open_shape:
                out.append("- These count the open Questions on the project. Each trade's figure includes the open "
                           "Questions that apply to every trade.")
            else:
                out.append("- These count every Question on the project, open and closed. Each trade's figure "
                           "includes the Questions that apply to every trade.")
            per = [
                f"{trade_names.get(code, code)}: {n}"
                for code, n in sorted(((c, n) for c, n in trades.items() if isinstance(n, int)), key=lambda pair: (-pair[1], pair[0]))
                if n > 0
            ]
            out.append("- " + ("; ".join(per) if per else "no trade has a figure of its own"))
            out.append(f"- Of those, on every trade: {every}, already in each trade's figure. Trade not known yet: {untraded}.")
            if field("scanTruncated") is True:
                out.append("- The project holds more Questions than one read reaches, so these figures may be short.")
        elif counts is None:
            out.append("- The Questions by trade are not available: the copy of the project's Question counts is not on file.")
        else:
            out.append("- The Questions by trade are not available: the copy of the project's Question counts is not in its shape.")
        if not open_shape:
            out.append("- The open ones are on each trade's page on plumlayer.com.")
        out.append(f"- {raised} raised by this run, and replies on {replied}.")
        out.append("")
        return out

    lines += _guarded(QUESTIONS_TITLE, questions)

    def to_look_at() -> list[str]:
        look: dict[str, list[str]] = {}
        grain: list[str] = []
        door: list[str] = []
        overlap: list[str] = []
        pairs: list[str] = []
        not_written: list[str] = []
        not_needed: list[str] = []
        on_question = 0
        mark_outstanding(facts)
        # The parts' items, item by item, each by the latest outcome a review gave it; a part's own
        # `not written:` note the list pairs with an item that took an outcome is left out for it.
        items_not_written, items_door, paired = facts._guard(
            "the items the manual parts left", lambda: item_looks(facts), ([], [], set())) or ([], [], set())
        for note in led["notes"]:
            window, unit, kind, clause = note["window"], note["unit"], note["kind"], note["clause"]
            group = facts.group_name(window, unit) if unit != "-" else "the sheets"
            if kind == "anomaly":
                if LANDED_RE.search(clause):
                    on_question += 1
                    continue
                pair = SAME_WORK_RE.match(clause) if window == "3" else None
                written = NOT_WRITTEN_RE.match(clause)
                needed = NOT_NEEDED_RE.match(clause)
                if pair:
                    said = facts.say(pair.group(1), group)
                    if pair.group(1).endswith(", combined"):
                        pairs.append(f"Combined: {said.rsplit(', combined', 1)[0]}. Tell me to put the retired item back.")
                    else:
                        pairs.append(f"Left for you: {said}. Retire one on the site or tell me to.")
                elif written:
                    entry = " ".join(clause[len("not written: "):].split())
                    if note.get("outstanding") and (unit, entry) not in paired:
                        where, what, row, why = (facts.say(part.strip(), group) for part in written.groups())
                        said = f"{group}: {where}: {what}, for {row}, not written because {why}. No later read wrote it."
                        if said not in not_written:
                            not_written.append(said)
                elif needed:
                    not_needed.append(f"{group}: {_claim_said(facts, note, needed.group(1))}; {facts.say(needed.group(2), group)}")
                elif GENERAL_NOTE_NOT_REACHED_RE.match(clause):
                    # Named with the package's general notes below (`general_note_looks`).
                    pass
                elif not anomaly_gap(note):
                    look.setdefault(group, []).append(facts.say(note_body(note), group))
            elif kind == "grain":
                grain.append(f"{group}: {facts.say(clause, group)}")
            elif kind == "door":
                door.append(f"{group}: {facts.say(clause, group)}")
            elif kind == "overlap" and not OVERLAP_SCAN_RE.match(clause):
                m = OVERLAP_PAIR_RE.match(clause)
                if m:
                    overlap.append(
                        f"\u201c{m.group(1)}\u201d on {facts.unit_name(window, m.group(2))} and on {facts.unit_name(window, m.group(3))}"
                    )
                else:
                    look.setdefault(group, []).append(facts.say(clause, group))
            elif kind == "deviation" and (made := _claim_of(facts, note)) and made[0] == "created subjects":
                subject = SUBJECT_RE.search(made[1])
                if subject:
                    look.setdefault(group, []).append(
                        f"{facts.say(subject.group(0), group)} was written under another reading's numbering; check which sheet it belongs to"
                    )
        notes_left, notes_not_reached = facts._guard("the general notes the standard lines and the manual parts left",
                                                     lambda: general_note_looks(facts), ([], [])) or ([], [])
        exclusions, exclusions_cut = facts._guard("the exclusions that name someone with no package",
                                                  lambda: exclusion_endings(facts.folder), ([], False)) or ([], False)
        not_written += items_not_written
        door += items_door
        out = ["## To look at", ""]
        count_look = 0
        for group, entries in look.items():
            for entry in dict.fromkeys(entries):
                out.append(f"- {group}: {entry}.")
                count_look += 1
        for title, entries in (
            ("Items I was not sure how finely to split", grain),
            ("For you to decide", door),
            ("Items that may be the same work twice", overlap),
            ("Items that carry the same work", pairs),
            ("Requirements read and not written", not_written),
            ("Writes a read said it made that its check did not find, which the next read said were not needed", not_needed),
            ("General notes left off rows they may govern", notes_left),
            ("General notes not compared with the manual", notes_not_reached),
            ("Packages that took an item after their own review, so their headings and order may need a look",
             facts.reviewed_then_written()),
            (EXCLUSIONS_TITLE, [f"\u201c{name}\u201d" for name in exclusions]),
        ):
            unique = list(dict.fromkeys(entries))
            if unique:
                out.append(f"- {title}:")
                out.extend(f"  - {entry}" for entry in unique)
                count_look += len(unique)
            if title == EXCLUSIONS_TITLE and exclusions_cut:
                if not unique:
                    out.append(f"- {title}:")
                out.append(f"  {EXCLUSIONS_INCOMPLETE}")
        if count_look == 0 and not exclusions_cut:
            out.append("Nothing beyond what is on a Question.")
        if on_question:
            out.append(
                f"- {on_question} more {'note already sits' if on_question == 1 else 'notes already sit'} on a "
                f"Question or a reply, on each trade's page on plumlayer.com."
            )
        short["look"] = count_look
        short["grain"] = len(dict.fromkeys(grain))
        out.append("")
        return out

    lines += _guarded("To look at", to_look_at)

    def package_changes() -> list[str]:
        nonlocal fold_said, fold_lines
        close = facts.folder.joinpath(*CLOSE_FOLDER)
        out = ["## Package changes", ""]
        changes: list[str] = []
        try:
            _path, fold_lines = fold_report.read_report(facts.folder)
        except fold_report.FoldReportError as e:
            if "no fold report" in str(e):
                changes.append(
                    "The fold's report is not on file, so the packages folded are not listed here."
                    if "phase: packages folded" in led["phases"]
                    else "The fold of the packages before the reviews is not on file: the run did not reach it."
                )
            else:
                changes.append(f"The fold's report could not be read: {e}.")
        fold_said = [_fold_said(facts, label_, line) for label_, line in fold_lines]
        changes.extend(f"{said}." for said in fold_said)
        made, started = amendments(led)
        changes.extend(f"Amended: {entry}." for entry in made)
        changes.extend(
            f"Started and not confirmed: {entry}. The package on plumlayer.com may or may not show this change."
            for entry in started
        )
        gr = _json(close / "general-requirements.json")
        package = gr.get("package", gr) if isinstance(gr, dict) else None
        sections = package.get("manualSections") if isinstance(package, dict) else None
        if isinstance(sections, list):
            codes = [s if isinstance(s, str) else str(s.get("code") or s.get("section") or "") if isinstance(s, dict) else "" for s in sections]
            changes.append(
                f"General requirements: the package carries {_plural(len(codes), 'Division 01 section')}"
                + (f" ({', '.join(c for c in codes if c)})" if any(codes) else "") + "."
            )
        else:
            packages_file = _json(facts.folder / "plan" / "packages.json")
            rows = packages_file.get("packages", []) if isinstance(packages_file, dict) else packages_file
            has_gr = isinstance(rows, list) and any(
                isinstance(p, dict) and p.get("tradeCode") == GENERAL_REQUIREMENTS_CODE for p in rows
            )
            changes.append(
                ("General requirements: the package's sections are not available, since its copy is not on file."
                 if gr is None else "General requirements: the package's sections are not available, since its copy is not in its shape.")
                if has_gr else "General requirements: this run made no general requirements package."
            )
        for entry in led["unplaced"]:
            changes.append(f"On no package: {entry}.")
        fresh = _json(close / "packages.json")
        placement = fresh.get("manualSectionPlacement") if isinstance(fresh, dict) else None
        if isinstance(placement, dict):
            open_sections = placement.get("onNoPackage") or []
            if isinstance(open_sections, list) and open_sections:
                codes = [s if isinstance(s, str) else str(s.get("code") or s.get("section") or s.get("number") or "") if isinstance(s, dict) else "" for s in open_sections]
                changes.append(f"Manual sections still on no package: {', '.join(c for c in codes if c)}.")
            if placement.get("truncated"):
                changes.append("The count of manual sections on no package is incomplete: one read did not reach them all.")
        out.extend(f"- {entry}" for entry in changes) if changes else out.append("None.")
        short["changes"] = len(fold_lines) + len(made)
        out.append("")
        return out

    lines += _guarded("Package changes", package_changes)

    def recheck_section() -> list[str]:
        if not (any(line.startswith("phase: recheck complete") for line in led["phases"]) or any(
            key[0] == "r" for key in led["dispatch"]
        )):
            return []
        return ["## The recheck of the new drawings", "", *(f"- {entry}" for entry in _recheck_lines(facts)), ""]

    lines += _guarded("The recheck of the new drawings", recheck_section)

    def still_open() -> list[str]:
        close = facts.folder.joinpath(*CLOSE_FOLDER)
        out = ["## Still open", ""]
        index_lines = [line for line in led["phases"] if line.startswith("phase: index built")]
        if index_lines:
            figures = dict(re.findall(r"([A-Za-z]+) (\d+)", index_lines[-1]))
            nowhere = int(figures.get("codeNoLocation", 0))
            dropped = int(figures.get("codeOnlyOnReplacedPages", 0))
            found = _leftover_lines(close / "leftover-codeNoLocation.json", "Codes found nowhere", nowhere)
            if dropped:
                found += _leftover_lines(close / "leftover-codeOnlyOnReplacedPages.json", "Codes a later drawing issue dropped", dropped)
                found.append("- An item that still names a dropped code is work the revision may have taken out. Check it.")
            out += found or ["- Nothing the index left uncited is named by code; what it left is counted above."]
        else:
            out.append("- The index of every page each item appears on had not run when this report was written.")
        out.append("")
        return out

    lines += _guarded("Still open", still_open)

    def what_went_wrong() -> list[str]:
        out = ["## What went wrong along the way", ""]
        wrong: list[str] = []
        for entry in led["short"]:
            m = re.match(r"^(\S+) (\S+) (\S+) record (\d+) runner (\d+)$", entry)
            if m:
                wrong.append(
                    f"The record holds fewer entries for {facts.unit_name(m.group(1), m.group(3))} than the "
                    f"check of it found ({m.group(4)} against {m.group(5)}). Look at its items."
                )
        for line in led["repaired"]:
            m = ledger_script.REPAIRED_RE.match(line)
            if m:
                count = int(m.group(1))
                wrong.append(f"{_plural(count, 'line')} of the run's log {'was' if count == 1 else 'were'} changed outside the run and put back.")
        blocked = sum(1 for n in led["notes"] if n["kind"] == "deviation" and pass_summary.BLOCKED_NOTE_RE.search(n["clause"]))
        cut = sum(1 for n in led["notes"] if n["kind"] == "deviation" and pass_summary.INTERRUPTED_NOTE_RE.search(n["clause"]))
        if blocked:
            wrong.append(f"{_plural(blocked, 'read')} stopped because a call to Plumlayer could not be made; none counted against its sheet or package.")
        if cut:
            wrong.append(f"{_plural(cut, 'read')} cut off when the session stopped; none counted against its sheet or package.")
        # The failed checks are the reads whose `verified` line reads mismatch, each once. A skipped
        # unit is counted once, whatever its last read ended in (a mismatch, no report, a reader
        # that stopped answering), so the count is the units named above.
        again = waiting = 0
        for (window, unit), results in led["results"].items():
            reads = led["dispatch"].get((window, unit), 0)
            for attempt, result in results.items():
                if result != "mismatch":
                    continue
                if attempt < reads:
                    again += 1
                elif unit not in facts.skipped.get(window, {}):
                    waiting += 1
        if again:
            wrong.append(f"{_plural(again, 'check')} of a read did not pass, and each of those was read again.")
        skipped = [facts.unit_kind(window, unit) for window in ("1", "2", "3", "r") for unit in facts.skipped.get(window, {})]
        if skipped:
            one = len(skipped) == 1
            wrong.append(f"{len(skipped)} of what I read did not pass {'its' if one else 'their'} check on "
                         f"{'its' if one else 'their'} last read, so {'it was' if one else 'each was'} skipped "
                         f"and is named above: {kinds_said(skipped)}.")
        if waiting:
            wrong.append(f"{_plural(waiting, 'check')} did not pass on a read that was not yet read again when this report was written.")
        out.extend(f"- {entry}" for entry in wrong) if wrong else out.append("Nothing.")
        out.append("")
        if facts.unavailable:
            out.append("Not available for this report: " + "; ".join(facts.unavailable) + ".")
            out.append("")
        return out

    lines += _guarded("What went wrong along the way", what_went_wrong)

    # ---- the detail part ---------------------------------------------------
    lines += ["---", "", "## In detail", ""]

    def detail_manual() -> list[str]:
        out = ["### Manual sections read, by package", ""]
        if by_package:
            out.extend(f"- {package}: {', '.join(spans)}" for package, spans in by_package.items())
        else:
            out.append("None read yet." if facts.plan3["present"] else "The package reviews had not been planned when this report was written.")
        out.append("")
        return out

    lines += _guarded("Manual sections read, by package", detail_manual)

    def detail_left_shapes() -> list[str]:
        by_group = left_reason_items(facts)
        if not by_group:
            return []
        out = [f"### {LEFT_SHAPES_TITLE}", ""]
        for group, items in by_group.items():
            out.append(f"- {group}: {_plural(len(items), 'item')}")
            out.extend(f"  - {item}" for item in items)
        out.append("")
        return out

    lines += _guarded(LEFT_SHAPES_TITLE, detail_left_shapes)

    def detail_reads() -> list[str]:
        out = ["### What failed and how it was fixed", ""]
        said = _reads_said(facts)
        out += said if said else ["Nothing failed."]
        out.append("")
        return out

    lines += _guarded("What failed and how it was fixed", detail_reads)

    def detail_progress() -> list[str]:
        rows, complete, _all_ok = progress if progress[0] else facts.progress()
        if stopped or not complete:
            return []
        return ["### What was planned and what was finished", "", *_progress_lines(rows), ""]

    lines += _guarded("What was planned and what was finished", detail_progress)

    def detail_fold() -> list[str]:
        out = ["### Each fold act, and how to undo it", ""]
        if fold_lines:
            out.extend(f"- {said}. To undo it, tell me, or change the package on plumlayer.com." for said in fold_said)
        else:
            out.append("No fold acts are on file.")
        out.append("")
        if facts.plan3["left_out"] or facts.plan3["unnamed"]:
            out += ["### Packages this pass on an addendum did not review", ""]
            if facts.plan3["unnamed"]:
                out.append("Every package was reviewed: a reading changed items on trades it did not name.")
            out.extend(
                f"- {name}: this pass wrote no item on its trade, so the addendum's sheets changed nothing it prices that the readers found."
                for name in facts.plan3["left_out"]
            )
            out.append("")
        return out

    lines += _guarded("Each fold act, and how to undo it", detail_fold)

    def detail_defined() -> list[str]:
        out = ["### Newly defined", ""]
        kinds: list[str] = []
        declared: list[str] = []
        for n in led["notes"]:
            if n["kind"] != "kinds" or KINDS_NOT_WRITTEN_RE.match(n["clause"]):
                continue
            if KINDS_DECLARED_RE.match(n["clause"]):
                declared.append(n["clause"])
            else:
                kinds.extend(n["clause"].split())
        kinds = list(dict.fromkeys(kinds))
        out.append(f"- Kinds of marks defined: {', '.join(kinds)}." if kinds else "- No new kind of mark was defined.")
        if declared:
            out.append(f"- {_plural(len(declared), 'kind')} declared at a window's end, off the record's own entries.")
        out.append("")
        if by_trade:
            names = _trade_names(facts.folder)
            out += ["### What I added, by trade", ""]
            out.extend(
                f"- {names.get(code, code)}: {n}" for code, n in sorted(by_trade.items(), key=lambda pair: (-pair[1], pair[0]))
            )
            out.append("")
        return out

    lines += _guarded("Newly defined", detail_defined)

    if facts.unnamed:
        lines.append(
            "Some notes above name an item or a Question I could not look up by name: "
            + "; ".join(f"{_plural(n, 'name')} for {group}" for group, n in facts.unnamed.items()) + "."
        )
        lines.append("")
    return lines, short


def _reads_said(facts: Facts) -> list[str]:
    """Each read that did not pass or stopped, said once with what followed it, and the run's other notes on its reads."""
    led = facts.led
    by_read: dict[tuple[str, str, int], list[str]] = {}
    other: list[str] = []
    for note in led["notes"]:
        if note["kind"] != "deviation" or RESTORED_RE.match(note["clause"]):
            continue
        fetched = NAMES_FETCHED_RE.match(note["clause"])
        if fetched and (note["unit"] == "-" or note["pass"] == "boundary"):
            # Recovered at the boundary: the names were fetched again and the scan then ran.
            other.append(
                f"- At the end of window {note['window']}, the names of the items "
                f"{facts.unit_name(note['window'], fetched.group(1))} wrote were missing, so I took them off "
                f"the record before checking for the same work written twice."
            )
            continue
        if note["unit"] == "-":
            continue
        end = _READ_END_RE.search(note["clause"])
        if end is None:
            for pattern, words in BOOKKEEPING:
                found = pattern.search(note["clause"])
                if found:
                    other.append(f"- {_cap(facts.unit_name(note['window'], note['unit']))}: {words.format(*found.groups())}.")
                    break
            continue
        key = (note["window"], note["unit"], int(end.group(1)))
        said = facts.failure_said(note)
        if said not in by_read.setdefault(key, []):
            by_read[key].append(said)
    for (window, unit), results in led["results"].items():
        for attempt, result in results.items():
            if result == "mismatch" and (window, unit, attempt) not in by_read:
                by_read[(window, unit, attempt)] = [REASON_FALLBACK]
    out: list[str] = []
    for (window, unit, attempt), said in by_read.items():
        reads = led["dispatch"].get((window, unit), 0)
        if unit in facts.ok.get(window, set()):
            after = "read again and confirmed" if attempt < reads else "confirmed"
        elif unit in facts.skipped.get(window, {}):
            after = "read again, and in the end skipped, named above" if attempt < reads else "skipped, named above"
        else:
            after = "read again, and not yet confirmed" if attempt < reads else "not settled when this report was written"
        out.append(f"- {_cap(facts.unit_name(window, unit))}, read {attempt}: {'; '.join(said)}; {after}.")
    return out + list(dict.fromkeys(other))


def _fold_said(facts: Facts, label: str, line: str) -> str:
    """One fold act as the estimator reads it: its label in words, and no package id."""
    rest = line[len(label) + 2:]
    if label == "deleted":
        m = re.match(r"^(.+?), trade [^,]+, package pkg-[^\s,]+, (.+)$", rest)
        rest = f"{m.group(1)}: {m.group(2)}" if m else rest
    rest = re.sub(r",? package pkg-[^\s,]+", "", rest)
    return f"{FOLD_SAID.get(label, label)}: {facts.say(rest, 'the packages')}"


def _trade_names(folder: Path) -> dict[str, str]:
    for path in (folder.joinpath(*CLOSE_FOLDER, "packages.json"), folder / "plan" / "packages.json"):
        data = _json(path)
        rows = data.get("packages") if isinstance(data, dict) else data
        if isinstance(rows, list):
            return {
                row["tradeCode"]: row["name"] for row in rows
                if isinstance(row, dict) and isinstance(row.get("tradeCode"), str) and isinstance(row.get("name"), str)
            }
    return {}


def _leftover_lines(path: Path, title: str, count: int) -> list[str]:
    data = _json(path)
    rows = data.get("rows") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        return [f"- {title}: {count}; the list of them is not available, since its copy is not on file."] if count else []
    codes = []
    for row in rows:
        if isinstance(row, dict):
            code = row.get("code") or row.get("tag") or row.get("text")
            sheets = row.get("sheets") or row.get("sheetNumbers")
            if code:
                codes.append(f"{code}" + (f" (on {', '.join(map(str, sheets))})" if isinstance(sheets, list) and sheets else ""))
    more = count - len(codes)
    return [f"- {title}: {', '.join(codes)}" + (f", and {more} more" if more > 0 else "") + "."] if codes else []


def _recheck_lines(facts: Facts) -> list[str]:
    if not any(line.startswith("phase: recheck complete") for line in facts.led["phases"]):
        return ["The recheck did not finish, so its figures are not available."]
    if facts.delivery_plan is None:
        return ["The recheck's figures are not available: the closing step was not given the delivery's plan."]
    try:
        import recheck
        lines = recheck.report_lines(facts.folder, facts.delivery_plan)
    except Exception as e:  # the recheck's own refusal, named and never a stop
        return [f"The recheck's figures are not available: {str(e)[:200]}."]
    # The first line is the ledger's own; package ids stay in the run's files. A row on a sheet the
    # recheck skipped is named by its item's subject, said here as the item's name.
    return [
        facts.say(said, "the recheck") if said.startswith("not confirmed: ") else said
        for said in (re.sub(r" \((?:pkg-[^)\s]+|none)\):", ":", line) for line in lines[1:])
    ]


def short_version(short: dict, stopped: str | None, finished: str, took: str | None, report: Path) -> list[str]:
    top = sorted(short.get("by_trade", {}).items(), key=lambda pair: (-pair[1], pair[0]))[:SHORT_NAMED]
    # The units read and not confirmed are counted apart from everything else the run could not
    # read or check, so neither count stands for the other; together they are the report's list.
    unconfirmed = short.get("not_confirmed", [])
    could = short.get("could_not", [])

    def lines(shown: int) -> list[str]:
        def named(names: list[str]) -> str:
            if not shown:
                return ", each named in the full report"
            return " (" + ", ".join(names[:shown]) + (f", and {len(names) - shown} more" if len(names) > shown else "") + ")"

        out = [
            (f"The scope run stopped {_when(finished)}: {stopped}." if stopped else
             f"The scope run finished {_when(finished)}" + (f", {took} after it started." if took else "."))
        ]
        out.append(f"Sheets read: {short.get('read', 0)} of {short.get('total') or 'the planned'}.")
        out.append(f"Items added: {short.get('added', 0)}" + (f", most on {', '.join(f'{c} ({n})' for c, n in top)}." if top else "."))
        out.append(f"Questions raised: {short.get('raised', 0)}.")
        if unconfirmed:
            kinds = kinds_said(short.get("not_confirmed_kinds", []))
            out.append(f"Read and not confirmed: {len(unconfirmed)}" + (f", {kinds}" if kinds else "") + f"{named(unconfirmed)}.")
        label = "Also could not read or check" if unconfirmed else "Could not read"
        out.append(f"{label}: {len(could)}{named(could)}." if could else f"{label}: none.")
        if short.get("read_again"):
            out.append(short["read_again"])
        out.append(f"Flagged to look at: {short.get('look', 0)}, of them not sure how finely to split: {short.get('grain', 0)}.")
        out.append(f"Package changes: {short.get('changes', 0)}.")
        out.append(f"The full report: {report}")
        return out

    # Names are long where a manual part lists its sections, so fewer are named before any count
    # is dropped: every count line stays while the short version fits with no name at all.
    for shown in range(SHORT_NAMED, -1, -1):
        out = lines(shown)
        text = "\n".join(out)
        if len(text) <= SHORT_CAP:
            break
    while len(text) > SHORT_CAP and len(out) > 2:
        out.pop(-2)
        text = "\n".join(out)
    if len(text) > SHORT_CAP:
        out = [out[0][: SHORT_CAP - len(out[-1]) - 2], out[-1]]
    return out


# --------------------------------------------------------------------------- #
# Modes
# --------------------------------------------------------------------------- #

def write(folder: Path, delivery_plan: Path | None, stopped: str | None) -> tuple[int, list[str]]:
    report = folder / REPORT_NAME
    finished = None
    old = _text(report)
    if old is not None and not stopped:
        for raw in old.splitlines()[:3]:
            m = FINISHED_MARK_RE.match(raw.strip())
            if m:
                finished = m.group(1)
    finished = finished or _now()
    facts = Facts(folder, delivery_plan)
    body, short = build(facts, stopped, finished)
    lines = ["<!-- Audience: user. Written by close_report.py off the run folder; write it again rather than editing it. -->"]
    if not stopped:
        lines.append(f"<!-- finished {finished} -->")
    lines.extend(body)
    data = ("\n".join(lines).rstrip() + "\n").encode("utf-8")
    try:
        ledger_script.publish(report, data)
    except (OSError, ledger_script.LedgerError) as e:
        return 1, [f"close_report: the report could not be written: {e}"]
    took = _duration(facts.started(), finished)
    return 0, short_version(short, stopped, finished, took, report)


def _withdrawn_units(lines: list[str], window: str) -> set[str]:
    """Each unit of a window whose latest ask to read it again was taken back by a withdrawal."""
    cancelled = plan_inventory.cancelled_lines(lines, window)
    found: set[str] = set()
    for number, raw in enumerate(lines, 1):
        parts = raw.strip().split()
        if len(parts) < 6 or parts[0] != "note" or parts[1] != window or parts[4] != "deviation":
            continue
        tail = " " + " ".join(parts[5:])
        if plan_inventory.WITHDRAWN_NOTE_RE.search(tail) and number in cancelled:
            found.add(parts[3])
        elif plan_inventory.GRANTED_NOTE_RE.search(tail) and number not in cancelled:
            found.discard(parts[3])
    return found


def skipped_recheck_questions(folder: Path, led: dict) -> dict[str, list[str]]:
    """
    The Questions each read of a recheck sheet the run skipped says it raised, off every report of
    that sheet's reads on disk, `<unit>.md` and each `<unit>.read-<k>.md`. A skipped sheet's reports
    are never used for what the recheck found, but a Question a read raised stays on the project, so
    the closing report names each one the names lookup finds; an id it does not find was never
    raised and is not said.
    """
    out: dict[str, list[str]] = {}
    try:
        skipped = plan_inventory.settled_of_lines(led["lines"], "r")[1]
    except Exception:
        return out
    reports = folder / plan_inventory.REPORTS_FOLDER
    for unit in skipped:
        if RETIRE_UNIT_RE.search(unit):
            continue
        paths = [reports / f"{unit}.md", *sorted(reports.glob(f"{unit}.read-*.md"))]
        found: list[str] = []
        for path in paths:
            if not path.is_file() or path.name.endswith(".restored.md"):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            current = False
            for raw in text.splitlines():
                line = raw.strip()
                label = re.match(r"^([a-z][a-z -]*?):(?:\s|$)", line)
                if label:
                    current = label.group(1) == "questions raised ids"
                if current or (line.startswith("asked:") and "| raised |" in line):
                    for qid in QUESTION_ID_RE.findall(line):
                        if qid not in found:
                            found.append(qid)
        if found:
            out[unit] = found
    return out


def _unresolved_subjects(folder: Path, led: dict) -> list[str]:
    """The item subjects of every row on a sheet the recheck skipped, off its rows files."""
    subjects: list[str] = []
    try:
        skipped = plan_inventory.settled_of_lines(led["lines"], "r")[1]
    except Exception:
        return subjects
    for unit in skipped:
        data = _json(folder / "recheck" / "units" / f"{unit}.json")
        for row in data.get("rows", []) if isinstance(data, dict) else []:
            subject = row.get("row", {}).get("subject") if isinstance(row, dict) and isinstance(row.get("row"), dict) else None
            if isinstance(subject, str) and subject.startswith("scopeItem:") and subject not in subjects:
                subjects.append(subject)
    return subjects


# The copy's calls for the exclusion rows' names and removals. A name search's `text` matches the
# name's value, and a compact page holds up to 500 entries; a compact removal entry is cut before
# `retracted`, so the removals are read in full, 100 a page, two pages.
EXCLUSION_NAME_FILES = ("exclusion-names-by.json", "exclusion-names-nic.json")
EXCLUSION_RETRACTION_FILES = ("exclusion-retractions-000.json", "exclusion-retractions-001.json")
EXCLUSION_CALLS = (
    (EXCLUSION_NAME_FILES[0], {"predicate": "name", "text": " - by ", "limit": 500}),
    (EXCLUSION_NAME_FILES[1], {"predicate": "name", "text": " - Not in Contract", "limit": 500}),
    (EXCLUSION_RETRACTION_FILES[0], {"predicate": "scopeItemRetraction", "full": True, "limit": 100, "offset": 0}),
    (EXCLUSION_RETRACTION_FILES[1], {"predicate": "scopeItemRetraction", "full": True, "limit": 100, "offset": 100}),
)
EXCLUSIONS_TITLE = "Exclusions that name someone with no package on this job"
EXCLUSIONS_INCOMPLETE = ("This list may be incomplete: the record held more than one call returned, "
                         "or the job's packages were not on file at the close.")


def _search_answer(path: Path) -> tuple[list[dict], int | None]:
    """A copied `search` answer's entries and its `count`, the real total for its filter; none where it is missing or out of shape."""
    data = _json(path)
    if not isinstance(data, dict) or not isinstance(data.get("entries"), list):
        return [], None
    count = data.get("count")
    return [e for e in data["entries"] if isinstance(e, dict)], count if isinstance(count, int) else None


def _newest(entries: list[dict]) -> dict[str, dict]:
    """Each subject's newest entry, by `assertedAt`, among the entries no other entry given supersedes."""
    replaced = {e.get("supersedesId") for e in entries if e.get("supersedesId")}
    newest: dict[str, dict] = {}
    for entry in entries:
        subject = entry.get("subject")
        if not isinstance(subject, str) or (entry.get("id") and entry.get("id") in replaced):
            continue
        if subject not in newest or str(entry.get("assertedAt") or "") >= str(newest[subject].get("assertedAt") or ""):
            newest[subject] = entry
    return newest


def _close_package_names(folder: Path) -> set[str] | None:
    """The names of the job's packages on the close's own copy of them, or None where that copy is not on file or holds none."""
    data = _json(folder.joinpath(*CLOSE_FOLDER, "packages.json"))
    rows = data.get("packages") if isinstance(data, dict) else data
    if not isinstance(rows, list):
        return None
    names = {row["name"] for row in rows if isinstance(row, dict) and isinstance(row.get("name"), str)}
    return names or None


def _name_of(entry: dict) -> str | None:
    value = entry.get("value", entry.get("valuePreview"))
    if isinstance(value, str) and value.startswith('"'):
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            pass
    return value if isinstance(value, str) else None


def exclusion_endings(folder: Path) -> tuple[list[str], bool]:
    """
    The current names of the exclusion rows whose ending names someone with no package on this
    job, and whether the list may be incomplete. A row's current name is its newest name entry in
    the two name answers; a row whose newest removal entry, across both removal pages, reads
    `retracted: true` is off the list, and a restore writes `retracted: false` over it. A name is
    listed where its party (`unit_report.exclusion_party`) is neither fixed nor exactly a
    package's name. A name cut short cannot be read to its ending: it is left off, and the list
    said as possibly incomplete, as it is where an answer counts more entries than it holds or a
    file is missing.
    """
    close = folder.joinpath(*CLOSE_FOLDER)
    if not any((close / name).exists() for name in EXCLUSION_NAME_FILES + EXCLUSION_RETRACTION_FILES):
        # The copy made none of these calls, as for a run folder from before them: nothing to list.
        return [], False
    incomplete = False
    names: list[dict] = []
    for file_name in EXCLUSION_NAME_FILES:
        entries, count = _search_answer(close / file_name)
        names += entries
        if count is None or count > len(entries):
            incomplete = True
    removals: list[dict] = []
    counts: list[int] = []
    for file_name in EXCLUSION_RETRACTION_FILES:
        page, count = _search_answer(close / file_name)
        removals += page
        if count is None:
            incomplete = True
        else:
            counts.append(count)
    if counts and max(counts) > len(removals):
        incomplete = True
    taken_off = {
        subject for subject, entry in _newest(removals).items()
        if isinstance(entry.get("value"), dict) and entry["value"].get("retracted") is True
    }
    # The packages as the close's own copy holds them, and no older list: a package renamed or
    # folded since the run was planned would make a sound ending read as naming no package. With
    # no copy of them, no ending can be judged, so nothing is listed and the list is said as
    # possibly incomplete.
    packages = _close_package_names(folder)
    if packages is None:
        return [], True
    listed: list[str] = []
    for subject, entry in _newest(names).items():
        if subject in taken_off:
            continue
        if entry.get("valueTruncated"):
            incomplete = True
            continue
        name = _name_of(entry)
        if name is None:
            incomplete = True
            continue
        party = unit_report.exclusion_party(name)
        if party is None or party == unit_report.FIXED or party in packages:
            continue
        listed.append(" ".join(name.split()))
    return list(dict.fromkeys(listed)), incomplete


def ids(folder: Path, project: str) -> list[str]:
    led = read_ledger(folder)
    names = names_known(folder)
    rows: list[str] = [s for s in _unresolved_subjects(folder, led) if s not in names]
    questions: list[str] = []
    # A Question a read of a skipped recheck sheet raised, looked up so the report can name it.
    for found in skipped_recheck_questions(folder, led).values():
        questions += [qid for qid in found if qid not in names and qid not in questions]
    for note in led["notes"]:
        if note["kind"] not in ("anomaly", "grain", "door", "deviation"):
            continue
        clause = note["clause"]
        if note["kind"] == "anomaly" and LANDED_RE.search(clause):
            continue
        for qid in QUESTION_ID_RE.findall(clause):
            if qid not in names and qid not in questions:
                questions.append(qid)
        for subject in SUBJECT_RE.findall(clause):
            subject = subject.rstrip(".")
            if subject not in names and subject not in rows:
                rows.append(subject)
    room = MAX_IDS
    rows = rows[:room]
    room -= len(rows)
    questions = questions[:max(0, room)]
    calls: list[str] = []

    def call(name: str, verb: str, args: dict) -> None:
        calls.append(f"{name} {verb} {json.dumps(args)}")

    call("questions.json", "list_questions", {"projectId": project, "status": "all", "limit": 0})
    call("packages.json", "solicitation_list_packages", {"projectId": project})
    call(KINDS_NAME, "list_definition_kinds", {"projectId": project})
    packages = _json(folder / "plan" / "packages.json")
    package_rows = packages.get("packages") if isinstance(packages, dict) else packages
    for row in package_rows if isinstance(package_rows, list) else []:
        if isinstance(row, dict) and row.get("tradeCode") == GENERAL_REQUIREMENTS_CODE and isinstance(row.get("id"), str):
            call("general-requirements.json", "solicitation_get_package", {"packageId": row["id"]})
            break
    for file_name, arguments in EXCLUSION_CALLS:
        call(file_name, "search", {"projectId": project, **arguments})
    index_lines = [line for line in led["phases"] if line.startswith("phase: index built")]
    if index_lines:
        figures = dict(re.findall(r"([A-Za-z]+) (\d+)", index_lines[-1]))
        for kind in ("codeNoLocation", "codeOnlyOnReplacedPages"):
            if int(figures.get(kind, 0)) > 0:
                call(f"leftover-{kind}.json", "index_citations_leftover", {"projectId": project, "kind": kind, "limit": 50})
    for at in range(0, len(questions), QUESTIONS_PER_CALL):
        call(
            f"questions-named-{at // QUESTIONS_PER_CALL:03d}.json", "list_questions",
            {"projectId": project, "questionIds": questions[at: at + QUESTIONS_PER_CALL]},
        )
    for number, subject in enumerate(rows):
        call(f"name-{number:03d}.json", "search", {"projectId": project, "subject": subject, "predicate": "name"})
    path = folder / "reports" / CALLS_NAME
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        ledger_script.publish(path, "".join(f"{line}\n" for line in calls).encode("utf-8"))
    except (OSError, ledger_script.LedgerError) as e:
        return [f"close_report: the calls file could not be written: {e}; write the report without the copy"]
    return [f"close_report: {len(calls)} calls written to {path}, ids looked up {len(rows) + len(questions)}"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write a scope run's closing report off its run folder.")
    modes = parser.add_subparsers(dest="mode", required=True)
    one = modes.add_parser("ids", help="write the calls the copy agent makes for the report's names and counts")
    one.add_argument("run_folder", type=Path)
    one.add_argument("--project", required=True, help="the project id")
    two = modes.add_parser("write", help="write closing-report.md and print the short version")
    two.add_argument("run_folder", type=Path)
    two.add_argument("--delivery-plan", type=Path, help="the delivery's plan file, where the recheck ran")
    two.add_argument("--stopped", help="why the run stopped early, in plain words")
    args = parser.parse_args(argv)
    code = 0
    try:
        if args.mode == "ids":
            lines = ids(args.run_folder, args.project)
        else:
            code, lines = write(args.run_folder, args.delivery_plan, args.stopped)
    except Exception as e:  # nothing raises to the top: the lead reads one line and the exit code
        code, lines = (1 if args.mode == "write" else 0), [f"close_report: {args.mode} failed: {type(e).__name__}: {str(e)[:200]}"]
    for line in lines:
        print(line)
    return code


if __name__ == "__main__":
    sys.exit(main())
