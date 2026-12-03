"""
unit_report.py: hold a reader's report to its shape, hand a read the work an earlier read left,
restore a lost report of a passed package review from what the run already holds, write a unit's
trades as one set, gather the trades every read of a unit touched, keep the lists a check
confirmed off a returned message, and hold a window 1 unit's code lists to the codes on the record.

A reader writes its report to `<run folder>/reports/<unit id>.md` and returns it. A runner never
writes, completes or copies into that file. This script reads it, and writes files of its own
beside it. Every file it writes it replaces whole, through `ledger.publish`: a temporary file in
the same folder, then one atomic replace, so a stop at any point leaves the old file or the new one:
the owed file, the restored report, the trades file and its `.written` file, and the confirmed file.

Eight modes:

    sh run.sh unit_report.py check --kind <sheet|vocabulary|review|manual|standard> --report <path or -> [--owed <path or none>] [--spans '<Reads: line>'] [--run-folder '<run folder>' --unit <unit id> [--read <k>]]

        Holds one report to its kind's shape: a file, or with `-` the reader's returned message on
        stdin through a quoted heredoc. The kinds are the five readers of windows 1, 2 and 3: a
        window 2 sheet (`scope-reader`), a window 1 unit (`scope-vocabulary-reader`), a package
        review, a manual part and a standard lines unit (`scope-standard-lines`). Window r is
        not held here.

        - Every label of the kind's shape opens a line (SHEET_LABELS, VOCABULARY_LABELS,
          REVIEW_LABELS, MANUAL_LABELS, STANDARD_LABELS, each the agent's own report shape), with a
          whole number on `created:`, `updated:`, `questions raised:`, `questions replied:`,
          `sent:` and `landed:`, and on a window 3 unit a whole number on `searches:`. A report short of any of
          this is not whole, and so is one whose bytes are not UTF-8, read the same strict way off
          a file and off stdin.
        - The counts every report shape makes equal to a list are compared with it. The runner
          checks on the record only the subjects and ids a report names, and holds the `created:`
          figure to the rows the record gained, so a `created` figure that differs from `created
          subjects:` is a wording finding. A `questions raised` figure above the ids on `questions
          raised ids:`, and a `questions replied` figure above 0 with no id on `questions replied
          ids:`, claim a Question or a reply no id names: each is a mismatch named `report`. Ids
          beyond the figure are each checked, so more ids than the figure, or ids with a figure of
          0, is a wording finding naming them. `questions replied:` counts replies while its list
          names the Questions replied to, so a replies figure above its ids is no finding. On
          `created subjects:`, `<first> to <last>` (or `through`, `thru`) names every row between
          two rows of one numbering; a range the check does not read as rows (written last row
          first, more than MAX_RANGE rows, or two ends it cannot count between) is a mismatch
          named `created subjects`, never read as its two ends. `updated` is held to no list:
          `updated:` counts rows its list leaves off (a heading-only row, a retired row) and leaves
          off rows a list names (a citation the door answered duplicate).
        - With `--owed <path>`, the `owed:` line is held to that file, the one `owed` wrote for
          this read: every `not written by read <j>: <entry>` line of it is named on `owed:`, copied
          whole, then ` | ` and one of `written <subject>`, `read, nothing to write` (a sheet or a
          window 1 unit only) or `not written, <why>`, and nothing else is named there; a list
          marker `- ` or `* ` before a line of it is read past. `written
          <subject>` counts only where the subject is on this report's `created subjects:` and not
          among the file's `held:` subjects, which an earlier read left under the prefix, or opens
          a line of this report's `field updates:` (a list marker `- ` or `* ` before the subject
          is read past), which the runner binds to the time of this read's dispatch; a citation
          alone discharges nothing. `not written, <why>` on a review or a manual part needs the
          entry on this report's `not written:` line too. Each `check read <j> failed:` line of the
          file whose check held a write an earlier read claimed on a named row (`updated`, `field
          updates`, `manual updates`, `questions linked`, `page citations`) is named on `owed:`
          too, copied whole, then ` | ` and `written <subject>` or `not needed, <why>`. There
          `written <subject>` counts where the subject is the row the failed check names and this
          report names it on its own list for that write (CLAIM_LISTS: `updated subjects:`,
          `questions linked:`, `manual updates:`, `field updates:` or `page citations:`), which the
          runner holds to the record again, so that check passing now is the proof; the row need
          not be one this read created. On a `field updates` claim naming a predicate, a
          `field updates:` line of the row names that predicate too, and on a `questions linked`
          claim naming a Question, the `questions linked:` line of that Question names the row. Any
          other `check read` line (a heading, a created subject, the rows' order and the rest)
          needs no answer, and one named on `owed:` with any answer is taken: the runner's own
          check of that kind holds this read to it again. Each `owed:` line, and the
          `not written:` line it is held to, is read with each control character as a space, as
          the ledger and so the owed file hold an entry. With `--owed none`, a first read, `owed:`
          reads `none`. An answer is the only place a read says what became of an owed write, so
          a failure is a mismatch named `owed`: an entry left unnamed, an answer with no outcome,
          a `written` answer the rules above do not bear out, `read, nothing to write` on a window
          3 unit, and two answers to one entry that differ. A line that answers no entry of the
          file, an `owed:` line on a read handed no owed file, and the same answer given twice are
          wording findings.

        - On a window 1 unit, each entry of `code lists:` is in one of its shapes:
          `<kind> printed <n> recorded <n>`, ending with any of `, columns not read: <headers>`,
          `, <k> already recorded on <sheet>` and `, <k> not readable: <codes>`, `<k>` the number
          of codes it names; `<what the list is> none printed`; or the whole line `none`. Words in
          parentheses are set aside, a wording finding, where they hold none of an entry's own
          endings (a figure printed or recorded, a count of codes, `already recorded on`, `not
          readable`, `columns not read`); words that hold one stay, and their entry is read with
          them. The codes check counts a kind only off an entry it reads a kind and a printed
          count from, so an entry it cannot read them from, and a kind named on two entries that differ, are
          mismatches named `code lists`. The same entry given twice is a wording finding.

        - On a window 2 sheet and a window 1 unit, `text read:` names the page's `textSource`:
          `textLayer`, `ocr`, `textLayerAndOcr` or `none`, or on a window 1 unit reading a file's
          repeated lines `repeated lines`; a source word with words before it saying it was not
          there (`no textLayer available`) is not that source. Other words on the line are a
          wording finding named `scan`. With `--run-folder` and `--unit`, the unit's sheet type
          comes off `plan/window-<n>.json` (the unit's `unitKey`) and `inventory.json`, as `codes`
          takes it. Where that type is one of PICTURE_SHEET_TYPES (a plan, a diagram, a schedule or
          a legend) and the source is not `textLayer`, the report says on any line but `owed:`
          that the page was read from the picture, or in words that take that statement back
          (`not`, `could not`, `never`, `failed to`, as `picture_statements_in` reads them, the
          one rule close_report.py's `read_from_picture` uses too) that
          it was not, and a report saying neither is a mismatch named `scan`, so the unit is read
          again. A repeated lines unit, a unit the plan does not carry, a sheet the inventory does
          not carry or carries with no type, and a run folder with no plan or inventory to read,
          are not held to it. Wherever a sheet reader's report says a page was not read from its
          picture and its `anomalies:` line does not carry that in close_report.py's PICTURE_RE
          shape, the check prints that line for the runner to append, so the closing report lists
          and counts the sheet as not read from its picture.

        - On a window 2 sheet, a window 1 unit and a manual part, each entry of `exclusions:`
          reads `<subject> | carried on <subject>, created`, `<subject> | carried on <subject>,
          cited` or `<subject> | taken off`, or the whole line is `none`. An entry out of that
          shape is a mismatch named `exclusions`, since the line is the runner's only source for
          which rows to ask the record about; the same entry given twice is a wording finding. The
          `exclusions` mode holds the line to the record.

        - With `--spans`, a manual part's `Reads:` line as its dispatch named it, every span of it
          is on `spans read:`, a span left off only where its section is on `sections not
          checked:` as `manual removed`, `manual changed` or `not on the package`, and each span
          read has a section line `<span> | puts: ... | rows: ... | left: ... | silence: ...`
          (a line wrapped before one of its fields is joined to the line before it). A failure is
          a mismatch named `spans` or `section lines`.

        - On a standard lines unit, each entry of `general notes:` reads `note <n> <sheet> p<page> |
          standard: ... | cited: ... | already on: ... | left: ...`, and every subject after
          `cited:` is on `updated subjects:`. On a manual part, each entry of `general notes
          compared:` reads `note <n> <sheet> p<page> | <section> | note: ... | section: ... | <how
          it ended>`, one of `agree`, `agree, edition only`, `agree, named by one`, `Question
          <id>`, `reply <id>`, `closed Question <id>`, `not reached`, `not compared, Division 01`
          or `not compared, no section for its work in this part`, a Question's id on `questions
          raised ids:` and a reply's on `questions replied ids:`, each a mismatch where missing,
          since the runner checks on the record only what those lists name. The closing report
          reads a note left or not reached off these entries. A sheet reader's `standards:`
          entries are not held here: one out of shape fails no read, and `general_notes.py` names
          it not read for the closing report. With `--run-folder` and `--unit`, each note
          `general_notes.py` prints for the unit is named by an entry in its shape, an entry out
          of its shape naming no note whatever number it opens with; a run folder with no window
          3 plan, or one that does not carry the unit, holds none. A printed note named nowhere is
          a mismatch named `general notes` or `general notes compared`, once: where the owed file
          shows it was sent back already, the read passes and the check prints the note as
          `anomaly general note not reached: <sheet> p<page> | standard: <standard>` for the
          runner to append, which the closing report names as it names a note not reached. An
          entry out of its shape, a note named twice and a note named that was not printed are
          wording findings.
        - On a manual part, each item of a section line's `left:` field and each `not written:`
          entry is read against the five shapes its mandate 12 gives an item it leaves: `<what>
          for <subject> because no room`, `<what> for <subject> because open Question <its id>`,
          `<what> for no row because <why>`, `retire for ...` and `split into ...` (a `not
          written:` entry by its third and fourth fields). A `; ` splits a `left:` field only
          where the next segment opens one of the five (`_LEFT_ITEM_SPLIT_RE`). An item outside
          them is a wording finding `left reasons`, its first 140 characters; it never fails a
          read.

        Where the report alone can say a fact, or a line is the runner's only source for what to
        ask the record, a disagreement fails the read, as listed above. Where the record call made
        for the read settles the fact, a line written out of the form asked for is a wording
        finding: a label given on more than one line keeps all its text; entries joined with `; `
        on one line are split; `none` followed by words with no subject, id, code, number, `except`
        or `but` in them is none (`_is_none`), and any other `none` line is read as its entries;
        `sent:` gives its first whole number; a manual part's `carried:` line may be left out; a
        span matches with or without its `(section ...)` ending, and a span beyond the dispatch's,
        named twice or out of order is a wording finding. An owed answer `not written, <why>`
        whose entry is not on `not written:` is repaired: the entry is printed for the runner to
        note as this read's not written entry. A package review fails its read on every finding,
        wording included.

        Exit 0: the report can be read and nothing that fails the read was found; it prints
        `report whole`. Exit 2: the report cannot be read; it prints one line on stdout, `missing`
        or `not whole: <what>`, ready for the runner's note. Exit 3: the report can be read and
        something fails the read; it prints one line per mismatch, `<check> <value>`, ready for a
        `deviation` note. On exit 0 and 3, after those lines, it prints one `wording <check>:
        <value>` line per wording finding, which the runner writes as `note <window> <pass> <unit>
        deviation <sheet> wording <check>: <value>`, a note ending with no read number that no
        later step counts as a failure, and one `anomaly <line>` line per line the runner appends
        as an anomaly note: `anomaly not written: <entry>` per repaired owed entry, a page not read
        from its picture, and a general note not reached. A mistake in the call (a missing
        argument, an argument out of its shape, nothing on stdin with `--report -`) prints no line
        on stdout: argparse prints its usage on stderr and exits 2, and a named failure prints
        `unit_report: <why>` on stderr and exits 1. With `--report -` the call's arguments are
        checked first, and a call with nothing on stdin is refused, waiting at most `_stdin.py`'s
        WAIT_SECONDS on an open pipe with nothing in it.

        With `--read <k>` beside `--run-folder` and `--unit`, every line it prints on exit 0 and 3
        but `report whole` is the ledger line the runner appends, built here, so the runner copies
        the check's words and adds none of its own: each mismatch as `note <window> <pass> <unit>
        deviation <sheet> <check> <value>, read <k>`, each wording finding as `note <window>
        <pass> <unit> deviation <sheet> wording <check>: <value>`, and each anomaly as `note
        <window> <pass> <unit> anomaly <line>`. The window comes off the kind, the pass off the
        unit's latest `dispatch` line, and `<sheet>` is what the closing report reads after the
        unit (`close_report.note_sheet`): on a window 3 unit its package's name off the read plan,
        and otherwise the first sheet of that `dispatch` line, or `repeated lines` where it names
        none. A `<k>` other than the count of the unit's `dispatch` lines in the window is refused
        as a mistake in the call, before anything is read on stdin.

    sh run.sh unit_report.py owed '<run folder>' <window> <unit id> --read <k>

        Writes `<run folder>/owed/<unit id>.read-<k>.md`, the work read k of a unit owes, off the
        ledger alone, with the subjects that stand under the unit's prefix before read k on stdin,
        one per line, or `none`:

            owed: <unit id> read <k>
            held: <subject>                                    (one per line, or `held: none`)
            not written by read <j>: <entry copied whole>
            check read <j> failed: <clause copied whole>
            no report from read <j>

        or `none` after the `held:` lines where nothing is owed. The entries are the unit's
        `anomaly not written: <entry>` notes and its `deviation ..., read <j>` notes, from the last
        read that verified ok, or the first read where none did, up to read k - 1: a read that
        verified ok took off every entry before it and noted again what it did not write, and a
        read that did not discharged nothing. Its failed checks and lost reports are those of the
        reads after it that did not verify ok. An entry two reads noted is written once, under the
        earlier. A first read owes nothing: for read 1 of a unit with no earlier dispatch it prints
        `none`, reads no stdin and writes nothing, as the runner hands a first read `Owed: none`.

    sh run.sh unit_report.py restore '<run folder>' 3 <unit id>

        For a window 3 unit, a package review, a manual part or a standard lines unit, whose latest `verified` line reads ok, with no
        `dispatch` line after it, and whose own report of that read is not whole, writes
        `<run folder>/reports/<unit id>.read-<k>.restored.md`, `<k>` the read that line checked,
        from the read plan, that `verified` line, the names and trades files and the unit's notes
        of that read, and appends one note to the ledger through `ledger.py`:

            note 3 <pass id> <unit id> deviation <package name> report written from the record to reports/<unit id>.read-<k>.restored.md, read <k>

        The reader's own file is never opened for writing or renamed. Run twice, it writes the same
        file and appends the note once. It refuses a unit of another window, one the read plan
        does not carry, and one whose latest `verified` line does not read ok or has a `dispatch`
        line after it: a read that failed is read again, never restored. Where the reader's report
        of that read is whole, it says so and writes nothing.

    sh run.sh unit_report.py trades '<run folder>' <pass id> <unit id> <<'EOF'
    <unit id> trade <catalog id> <count>
    <unit id> touched <catalog id>
    EOF

        Writes one unit's trades as one set: `<run folder>/trades/<pass id>.txt`, `<pass id>` the
        pass the unit's latest `verified` line names, then holds exactly the lines on stdin for the
        unit, in the file's two shapes, or none where stdin reads `none` or `<unit id> none`. The unit's earlier lines
        are taken out and the new ones stand where the first of them stood, or at the end; every
        other unit's line stays as it was. The file is replaced whole. Then the unit's line on
        `<run folder>/trades/<pass id>.written` becomes `<unit id> read <k>`, one unit per line,
        `<k>` the read the unit's last `verified` line naming the pass closed, counted by the
        unit's `dispatch` lines above it. It tells a unit whose set is empty from one whose set was
        never written, and a set written for an earlier read from the latest read's; no other
        script reads it, and the trades file's shapes are unchanged. Run twice with the same lines,
        it changes nothing. It refuses a line of another unit, a line in neither shape, a catalog
        id given two counts, and a unit with no `verified` line naming the pass. A `verified` line
        reading mismatch is taken as one reading ok is: a `trade` count is every subject standing
        under the unit's numbering on that trade, the rows of earlier reads and of a failed read
        included, so the runner writes the set off the read's `verify_unit` answer whatever the
        read's result.

    sh run.sh unit_report.py touched '<run folder>' <window> <unit id> --kind <sheet|vocabulary|review|manual>

        Prints one `<unit id> touched <catalog id>` line per catalog id that any read of the unit
        carrying a `verified` line, ok or mismatch, named on its `trades touched:` line, each once:
        a failed read's writes stay on the record, so its trades are the unit's too. Each read's
        ids come off its own report where the report check holds it whole, and otherwise off its
        confirmed file. A read with neither is named on stderr, its trades not known, and one
        `note <window> <pass> <unit id> anomaly the trades read <k> of <unit id> wrote to are not
        known, ...` goes on the ledger through `ledger.py` for it, under the pass of the unit's
        latest `verified` line, where the ledger does not already carry that note for that read, so
        the check-in and the close-out name it and a second run appends nothing. The runner copies
        the lines on stdout into the unit's trades call.

    sh run.sh unit_report.py confirmed '<run folder>' <window> <unit id> --read <k> <<'EOF'
    updated subjects: <subjects, or none>
    questions raised ids: <ids, or none>
    questions replied ids: <ids, or none>
    trades touched: <catalog ids, one per line, or none>
    standards: <the notes, one per line, or none>
    EOF

        Where the runner verified read k off the reader's returned message, the report file not
        being whole, writes the three lists its check confirmed, and the catalog ids on the
        message's `trades touched:` line and the notes on its `standards:` line as reported, to
        `<run folder>/confirmed/<unit id>.read-<k>.md`, before that read's closing append, so a
        later runner merging the unit's reads, or writing its trades set with its `touched`
        lines after a stop, has them where no whole report of the read is on file. It is the
        runner's record of its own check, not a report: its first line says so,
        and no line of it says a page was read. A file of a read with no `verified` line on the
        ledger, the runner having stopped before the closing append, is ignored. The `standards:`
        list is the one a runner may leave out; `general_notes.py` then names that read's notes
        as not known.

    sh run.sh unit_report.py codes '<run folder>' <unit id> <<'EOF'
    code lists: <the report's `code lists:` line, its entries on the lines under it as the report gives them>
    subjects: <nothing, or `truncated` where the sheet's row says the scan was cut>
    <each subject the `verify_unit` row of the unit's sheet lists, one per line>
    EOF

        Holds a window 1 unit's `code lists:` line to the codes on the record citing its sheet. The
        sheet's type comes off `plan/window-1.json` (the unit's `unitKey`) and `inventory.json`.
        A subject runs from one `<kind>:` to the next comma or the next `<kind>:`, so a code holding
        a space counts as one code. The `code lists:` line is read as the report check reads it.
        The subjects are counted by kind, the part before the first `:`, leaving out rows,
        Questions, the sheet's own reading and kind declarations (NOT_CODE_KINDS). It prints
        `codes <kind> printed <n> on the record <c>` for each kind whose count `c` is below the
        codes its entry says the page prints less those already recorded on another sheet and
        those not readable, and `codes none on the record on a <schedule or legend> sheet` where
        the sheet is a schedule or a legend, no code cites it, no entry reads `none printed`, and
        no kind's printed codes are all already recorded or not readable. An entry it reads no kind
        and printed count from, and a kind named on two entries that differ, leave codes uncounted:
        each prints `codes <entry or kind>, ...` too. Exit 0 prints `codes whole`, or `codes not
        held: <why>` for a repeated lines unit, a sheet with no type, or a row of subjects the scan
        cut; exit 3 prints the mismatches, one per line, ready for a `deviation` note under the
        check `codes`. After them it prints the line's wording findings as the report check prints
        them (words set aside in parentheses, the same entry given twice), which fail nothing.

    sh run.sh unit_report.py exclusions <<'EOF'
    exclusions: <the report's `exclusions:` line, whole, its entries on the lines under it>
    subjects:
    <each subject of the unit's `verify_unit` answer that carries a name, every page of it, as `<subject> | <name> | <belongsToTrade, or none>`>
    cited:
    <each row a `cited` entry names, the same way, or `<subject> | not on the record`>
    EOF

        Holds a window 1 unit's, a window 2 sheet's or a manual part's `exclusions:` line to the
        record. An exclusion row is a row whose current name ends ` - by <party>` or
        ` - Not in Contract` (EXCLUSION_ENDING_RE, the last ` - ` of the name); a party that ends
        `(supplied by ...)` or `(installed by ...)` makes no exclusion row, and `Owner`, `Tenant`,
        `Utility`, `Separate Contract` and ` - Not in Contract` are fixed endings (FIXED_ENDINGS),
        compared in any case. A row of `subjects:` needs an entry where its name ends with a
        party that is not fixed and its trade is not `none`: a taken-off scope item keeps its name
        and reads trade `none`, and a live one always has a trade. A row's subject is the text
        before its first ` | `, its trade the text after its last, and its name the text between.

        A mismatch, each printed `exclusions <value>`: a row that needs an entry and that no
        `created` or `cited` entry names (a `none` line among them); an entry whose own subject is
        not among `subjects:`; a `created` or `cited` entry whose row's current name has no
        exclusion ending; a `created` entry whose carrier is not among `subjects:`; a `cited`
        entry whose carrier reads `not on the record`; and a carrier whose name has an exclusion
        ending, a fixed one included, or whose trade is `none`. A wording finding: an entry whose
        row now has a fixed ending or reads trade `none`, whose carrier is then not checked;
        `taken off` on a row whose trade is not `none`, whose need for an entry stands; and the
        same entry given twice. A `cited` carrier missing from `cited:` is the runner's own
        mistake: `unit_report: the cited row <subject> is not on stdin`, exit 1. Exit 0 prints
        `exclusions whole`, exit 3 the mismatches, one per line, ready for a `deviation` note
        under the check `exclusions`; the wording findings follow either way. The check proves
        that each named carrier is a live row with a trade and no exclusion ending, under the
        prefix or on the record; it does not prove that the carrier sits on the package the
        exclusion names or carries the same work.

Exit codes for `owed`, `restore`, `trades`, `touched`, `confirmed`, `codes` and `exclusions`: 0
done; 1 a named failure, one line on stderr; 2 argparse rejected the invocation; and for `codes`
and `exclusions`, 3 a mismatch.
Each mode that reads stdin checks its arguments first and refuses, in one line, a call with
nothing on stdin (`_stdin.py`): it waits at most WAIT_SECONDS on an open pipe with nothing in it,
so no step stays open on a pipe nothing writes to.

Grounding role: reads files and copies lines. It reads no record, and no line it writes says a page
was read or a search was run.
"""

from __future__ import annotations

import argparse
import codecs
import re
import sys
from pathlib import Path

# Each reader's report shape, in its order, the label each line opens with, as the agent's own
# report shape gives it. The harness holds each list to its agent's shape. A window 1 or window 2
# sheet reader names on `standards:` each general note that states only a standard, which
# `general_notes.py` gathers for window 3.
SHEET_LABELS = (
    "unit", "pages read", "pages unread", "text read", "cited sheets", "page citations", "set version",
    "created", "created subjects", "updated subjects", "questions raised ids", "questions replied ids",
    "questions linked", "sent", "trades", "trades touched", "exclusions", "definitions kinds added",
    "schedules under rows", "sheet readings written", "standards", "anomalies", "grain questions",
    "door-owned suggestions", "owed",
)
# A window 1 unit (`scope-vocabulary-reader`) names, after the kinds it added, every code list its
# page prints, each entry in one of the shapes `code_list_entry` reads.
VOCABULARY_LABELS = (
    "unit", "pages read", "pages unread", "text read", "cited sheets", "page citations", "set version",
    "created", "created subjects", "updated subjects", "questions raised ids", "questions replied ids",
    "questions linked", "sent", "trades", "trades touched", "exclusions", "definitions kinds added", "code lists",
    "schedules under rows", "sheet readings written", "standards", "anomalies", "grain questions",
    "door-owned suggestions", "owed",
)
REVIEW_LABELS = (
    "unit", "role", "harvested", "headings read with fields", "notes read", "searches", "allowance", "terms",
    "terms too general", "pages opened", "created",
    "created subjects", "updated subjects", "manual updates", "field updates", "questions raised ids",
    "questions replied ids", "questions linked", "questions alone", "sent", "trades",
    "sheet readings written", "anomalies", "grain questions", "rows named for their heading", "silent sections",
    "unspecified work", "compared", "left by the parts", "sections not checked", "families not checked",
    "standard lines found later", "headings written", "rows ordered", "rows on other packages",
    "exclusions naming this package", "bounds reached", "left", "door-owned suggestions", "not written", "owed",
)
# The labels a package review's report gained with its allowance and second review, then with its
# rows held by their names, and then with the rows named for their heading and its search for
# exclusion rows naming its package. A report without them still reads whole, so a report written
# before them is read as it was; the review's own checks (`review_mismatches`) name each one missing
# as a mismatch.
REVIEW_LATER_LABELS = ("role", "allowance", "terms", "left", "headings read with fields", "rows named for their heading",
                       "exclusions naming this package")
# The four of them a first review's report has held since reviews named what they left: a second
# review's handoff reads a first review missing any of these as one written before then.
REVIEW_LEFT_LABELS = ("role", "allowance", "terms", "left")
# A manual part (`scope-manual-reader`): it reads its spans and says what each left on its section
# line, settles no heading, and names on `general notes compared:` each note the notes script
# printed for it, with how its comparison with the manual ended.
MANUAL_LABELS = (
    "unit", "harvested", "notes read", "searches", "terms too general", "pages opened", "created",
    "created subjects", "updated subjects", "manual updates", "field updates", "questions raised ids",
    "questions replied ids", "questions linked", "questions alone", "sent", "trades", "exclusions",
    "sheet readings written", "anomalies", "grain questions", "silent sections", "unspecified work",
    "compared", "general notes compared", "spans read", "section lines", "context pages", "carried",
    "sections not checked", "families not checked", "door-owned suggestions", "not written", "owed",
)
# The reasons a manual part leaves one of its spans off `spans read:`, named for its section on
# `sections not checked:`.
UNREAD_SPAN_REASONS = ("manual removed", "manual changed", "not on the package")
_SPAN_TEXT_RE = re.compile(r"^(\S+) p([1-9][0-9]*)-p([1-9][0-9]*) of (\S+)(?: \(section p([1-9][0-9]*)-p([1-9][0-9]*)\))?$")
_SECTION_LINE_RE = re.compile(r"^(.+?) \| puts: (.+?) \| rows: (.+?) \| left: (.+?) \| silence: (.+)$")
# A package's standard lines unit (`scope-standard-lines`): it reads no manual page and settles no
# heading, raises no Question, names each line the script printed on `standard lines:`, and each
# general note the notes script printed on `general notes:`.
STANDARD_LABELS = (
    "unit", "searches", "pages opened", "created", "created subjects", "updated subjects",
    "manual updates", "field updates", "questions raised ids", "questions replied ids", "sent",
    "trades", "anomalies", "standard lines", "general notes", "door-owned suggestions", "not written",
    "owed",
)
LABELS = {
    "sheet": SHEET_LABELS, "vocabulary": VOCABULARY_LABELS, "review": REVIEW_LABELS,
    "manual": MANUAL_LABELS, "standard": STANDARD_LABELS,
}
WINDOW_3_KINDS = ("review", "manual", "standard")
# The kinds whose report names, on `exclusions:`, each exclusion row under the unit's prefix that
# names a package or a trade, with the row that carries its work.
EXCLUSION_KINDS = ("sheet", "vocabulary", "manual")
# The window each sheet reader's kind reads in, whose plan file names its unit's sheet.
SHEET_KIND_WINDOWS = {"vocabulary": "1", "sheet": "2"}
# How a page's text was read, as `get_page_text` and `read_sheet_context`'s `pageRead` give its
# `textSource`, compared folded to lower case, and the value a repeated lines unit gives instead.
TEXT_SOURCES = ("textlayer", "ocr", "textlayerandocr", "none")
REPEATED_TEXT_READ = "repeated lines"
# The sheet types a reader reads from its picture where the page's text was not its own text
# layer: every plan, every diagram (a riser, a one-line), a schedule and a legend, the retired
# `plan` and `schematic` among them, as the window 2 reading order names them. Both readers'
# text names the same list.
PICTURE_SHEET_TYPES = (
    "floor-plan", "enlarged-plan", "site-plan", "plan", "overall-plan", "RCP", "edge-of-slab",
    "diagram", "schematic", "schedule", "legend",
)
REPEATED_NOT_HELD = "a repeated lines unit"

_CREATED_LINE_RE = re.compile(
    r"^created: (\S+)\s+updated: (\S+)\s+questions raised: (\S+)\s+questions replied: (\S+)\s*$"
)
_SENT_LINE_RE = re.compile(r"^sent: (\S+)\s+landed: (\S+)\s+conflicts:")
_SUBJECT_RE = re.compile(r"scope[A-Za-z]*:[^\s,;()]+")
_QUESTION_RE = re.compile(r"question:[^\s,;()]+")
_REPLY_RE = re.compile(r"(?:question:|clm-)[^\s,;()]+")

# The three outcomes an `owed:` entry ends with, after ` | `.
_OUTCOME_RE = re.compile(r"^(?:written (\S+)|read, nothing to write|not written, .+)$")
# The two outcomes a failed claim ends with, after ` | `.
_CLAIM_OUTCOME_RE = re.compile(r"^(?:written (\S+)|not needed, .+)$")

# The lines of an owed file, as `owed` writes them.
_OWED_ENTRY_RE = re.compile(r"^not written by read ([1-9][0-9]*): (.+)$")
_HELD_RE = re.compile(r"^held: (.+)$")
# A failed check of an earlier read, and the checks among them that held a write the read claimed
# on a named row: an update, a field update, a Question cited on a row, a manual update. The
# runner's note names the check, then the subject, then the read.
_FAILED_RE = re.compile(r"^check read ([1-9][0-9]*) failed: (.+)$")
_CLAIM_CHECK_RE = re.compile(
    r"(?:^| )(updated|field updates|manual updates|questions linked|page citations) (.*?), read [1-9][0-9]*$"
)
# An `owed` failure quotes the owed line it failed on, which can be a failed claim: its check is
# `owed`, named before the claim it quotes.
_OWED_CHECK_RE = re.compile(r"(?:^| )owed (?:check read [1-9][0-9]* failed:|not written by read [1-9][0-9]*:)")
# A predicate that carries a trade code, as `packageRole:09 21 16` does, runs on through the code's
# groups: two writes of one predicate on two trades are two writes.
_CODED_PREDICATE_RE = re.compile(r":\d{2}$")
_CODE_GROUP_RE = re.compile(r"^\d{2}(?:\.\d{2})?$")
# The report's own list each claimed write is named on, the list the runner's check holds to the
# record for that write: a read that writes the row again names it there, and the runner checks
# every row on that list against the record again.
CLAIM_LISTS = {
    "updated": "updated subjects", "questions linked": "questions linked",
    "manual updates": "manual updates", "field updates": "field updates",
    "page citations": "page citations",
}
# The lists whose lines each open with the row they name; the others name rows anywhere on a line.
_ROW_FIRST_LISTS = ("manual updates", "field updates", "page citations")

# A window 1 or window 2 reader's `standards:` entry: the note's sheet, page and file, its box, the
# catalog codes of the trades it governs, the standard and the kind of work; and, on a file's
# repeated lines only, a note on a page with no sheet number, which is counted and cited nowhere new.
# The sheet runs up to ` p<page> of `, so a sheet number holding a space is read whole. An entry out
# of these shapes fails no read: `general_notes.py` names it not read, and the closing report says so.
TRADE_CODE = r"[0-9]{2} [0-9]{2} [0-9]{2}(?:\.[0-9]+)?"
STANDARDS_ENTRY_RE = re.compile(
    rf"^([^|\s](?:[^|]*?[^|\s])?) p([1-9][0-9]*) of (\S+) \| box (-?[0-9.]+) (-?[0-9.]+) (-?[0-9.]+) (-?[0-9.]+) \| "
    rf"trades ({TRADE_CODE}(?:, {TRADE_CODE})*) \| standard: (.+?) \| governs: (.+?) \| cited on: (.+)$"
)
NO_SHEET_ENTRY_RE = re.compile(r"^no sheet number p([1-9][0-9]*) of (\S+) \| standard: (.+?) \| governs: (.+)$")
# A standard lines unit's `general notes:` entry and a manual part's `general notes compared:`
# entry, each opening with the number the notes script printed for the note, then its sheet.
GENERAL_NOTE_RE = re.compile(
    r"^note ([1-9][0-9]*) ([^|\s](?:[^|]*?[^|\s])?) p[1-9][0-9]* \| standard: (.+?) \| cited: (.+?) \| already on: (.+?) \| left: (.+)$"
)
COMPARED_NOTE_RE = re.compile(
    r"^note ([1-9][0-9]*) ([^|\s](?:[^|]*?[^|\s])?) p[1-9][0-9]* \| (.+?) \| note: (.+?) \| section: (.+?) \| ([^|]+)$"
)
_COMPARED_OUTCOME_RE = re.compile(
    r"^(?:agree|agree, edition only|agree, named by one|Question (\S+)|reply (\S+)|closed Question \S+|"
    r"not reached|not compared, Division 01|not compared, no section for its work in this part)$"
)
NOT_REACHED = "not reached"

# A list marker a report line may open with, as a bulleted list under a label carries it.
_LIST_MARKER_RE = re.compile(r"^[-*]\s+")

NOT_UTF8 = "not whole: the report is not UTF-8 text"

# The ledger's notes this script reads: what a read did not write, and how a read ended.
_NOT_WRITTEN_NOTE = "not written: "
_READ_END_RE = re.compile(r", read ([1-9][0-9]*)$")
_NO_REPORT_RE = re.compile(r"(?: no report| reader stopped answering), read [1-9][0-9]*$")

OWED_FOLDER = "owed"
REPORTS_FOLDER = "reports"


class ReportError(Exception):
    """A named failure with a one-line reason, reported on stderr and exiting 1."""


# How a restored report names the kind of window 3 unit it stands in for.
UNIT_KIND_SAID = {"manual": "manual part", "standard": "standard lines unit", "review": "package review"}


def restored_name(unit: str, read: int) -> str:
    return f"{unit}.read-{read}.restored.md"


# --------------------------------------------------------------------------- #
# check
# --------------------------------------------------------------------------- #

def _label_of(line: str, labels: tuple[str, ...]) -> str | None:
    for label in sorted(labels, key=len, reverse=True):
        if line == f"{label}:" or line.startswith(f"{label}: "):
            return label
    return None


def sections(text: str, labels: tuple[str, ...]) -> dict[str, list[str]]:
    """
    Each label's text: what follows the label on its line, then each line under it up to the next
    label, blank lines dropped. A label written again on a later line adds its text, and entries
    joined on one line by `; ` are read one per line, as `_sections` says.

    A reader's report is read off the text `chosen_text` takes, the same reading the check held it
    to, so a report another model wrote in markdown is read as the same report and a report whole as
    written is read exactly as before. Any other set of labels, short of a label as written, is read
    once more as `loose_text` gives it where that finds more labels.
    """
    kind = next((k for k, v in LABELS.items() if v == labels), None)
    if kind is not None:
        return _sections(chosen_text(text, (kind,)), labels)
    found = _sections(text, labels)
    if len(found) < len(labels):
        loose = _sections(loose_text(text, labels), labels)
        if len(loose) > len(found):
            return loose
    return found


def _whole(text: str, kind: str) -> bool:
    """Whether a report reads whole as one of `kind`'s shape: every label, and its count lines."""
    broken, _mismatches = _problems(text, kind, None, False, None, None, None)
    return not broken


def chosen_text(text: str, kinds: tuple[str, ...]) -> str:
    """
    The text a report is held to and read off: as written where it is whole as written for one of
    `kinds`, otherwise as `loose_text` gives it where that is whole for one of them, otherwise as
    written. `problems` holds a report to this text, and every reading of the report takes it.
    """
    if any(_whole(text, kind) for kind in kinds):
        return text
    for kind in kinds:
        loose = loose_text(text, LABELS[kind])
        if _whole(loose, kind):
            return loose
    return text


# What `loose_text` reads past: a code fence line, a markdown heading line, a list marker or a
# number before a label, bold and code marks, a label in other case, and a space before its colon.
_FENCE_LINE_RE = re.compile(r"^(?:```|~~~)")
_HEADING_LINE_RE = re.compile(r"^#{1,6}\s")
_LOOSE_LABEL_RE = re.compile(r"^(?:(?:[-*+]|[0-9]+[.)])\s+)?([A-Za-z][A-Za-z0-9 -]*?)\s*:(?:\s+|$)")
# The labels the created line and the sent line carry after their first, in the case they take.
_INLINE_LABEL_RE = re.compile(r"\b(updated|questions raised|questions replied|landed|conflicts)\s*:", re.IGNORECASE)


def loose_text(text: str, labels: tuple[str, ...]) -> str:
    """
    A report's text with the markdown a model other than the one the report shapes were tuned on
    tends to add taken off: code fence and heading lines dropped, bold and code marks removed, and
    a line that opens with one of `labels`, after a list marker or a number, in any case, with or
    without a space before its colon, rewritten to open `<label>: ` as the shapes give it. Nothing
    else on a line changes, so every count and id is held to the same checks.
    """
    wanted = {label.lower() for label in labels}
    out: list[str] = []
    for raw in text.splitlines():
        line = raw.replace(" ", " ").strip()
        if _FENCE_LINE_RE.match(line) or _HEADING_LINE_RE.match(line):
            continue
        line = line.replace("**", "").replace("`", "").strip()
        label = _LOOSE_LABEL_RE.match(line)
        if label and label.group(1).strip().lower() in wanted:
            rest = line[label.end():].strip()
            line = f"{label.group(1).strip().lower()}:" + (f" {rest}" if rest else "")
            line = _INLINE_LABEL_RE.sub(lambda m: m.group(1).lower() + ":", line)
        out.append(line)
    return "\n".join(out) + "\n"


# Where one line carries several entries of a list joined by `; `, each entry after the first opens
# the way an entry of its list opens: a manual span (and so a section line), a general note, or an
# owed entry. A `; ` before anything else is part of the entry.
_JOINED_ENTRY_RE = re.compile(
    r"; (?=note [1-9][0-9]* |\S+ p[1-9][0-9]*-p[1-9][0-9]* of |not written by read [1-9]|check read [1-9][0-9]* failed:)"
)


def _entries_of_line(line: str) -> list[str]:
    return [part.strip() for part in _JOINED_ENTRY_RE.split(line) if part.strip()]


def _sections(text: str, labels: tuple[str, ...]) -> dict[str, list[str]]:
    """
    Each label's lines. A label written again on a later line adds its text to the label's lines,
    so a list written under its label twice keeps both parts, and a line carrying several entries
    joined by `; ` is read as one line per entry.
    """
    found: dict[str, list[str]] = {}
    current: list[str] | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        label = _label_of(line, labels)
        if label is None:
            if current is not None:
                current.extend(_entries_of_line(line))
            continue
        rest = line[len(label) + 1:].strip()
        current = found.setdefault(label, [])
        if rest:
            current.extend(_entries_of_line(rest))
    return found


# A list that names nothing: `none`, alone or followed by words in parentheses or after a comma,
# a semicolon, a stop, a colon or a dash, and `notes: none` as the notes script prints it, where
# nothing after the word holds what an entry holds (`_ENTRY_AFTER_NONE_RE`). `none of ...` and any
# other `none` followed by a word is an entry.
_NONE_RE = re.compile(r"^(?:notes:\s*)?none(?:\s*[(,;.:\-]|\s*$)", re.IGNORECASE)
# What, after a leading `none`, makes the list a list of entries all the same: a subject, a
# Question or reply id, a code (`<kind>:<code>`), a number, or `except` or `but`. So `none, except
# scopeItem:P1-1-2` names that row, and a `none` on the first line hides no entry under it.
_ENTRY_AFTER_NONE_RE = re.compile(
    r"scope[A-Za-z]*:\S|question:\S|clm-\S|\b[A-Za-z][A-Za-z0-9]*:[^\s:]|[0-9]|\b(?:except|but)\b", re.IGNORECASE
)


def _is_none(lines: list[str]) -> bool:
    """
    Whether a list names nothing: empty, or `none` as `_NONE_RE` reads it with nothing after the
    word that an entry holds. Every other list is read as its entries.
    """
    text = " ".join(_LIST_MARKER_RE.sub("", line.strip(), count=1).strip().strip('"`').strip() for line in lines).strip()
    if not text:
        return True
    shaped = _NONE_RE.match(text)
    if shaped is None:
        return False
    after = text[text.lower().index("none") + len("none"):]
    return _ENTRY_AFTER_NONE_RE.search(after) is None


def _distinct(pattern: re.Pattern, lines: list[str]) -> list[str]:
    seen: list[str] = []
    for line in lines:
        for token in pattern.findall(line):
            token = token.rstrip(".")
            if token not in seen:
                seen.append(token)
    return seen


def _whole_number(text: str) -> int | None:
    return int(text) if text.isdigit() else None


def claim_of(line: str) -> tuple[str, list[str]] | None:
    """
    The check and the rows a `check read <j> failed:` line names where the failed check held a
    write the read claimed on a named row, or None for any other line.
    """
    failed = _FAILED_RE.match(line)
    if failed is None:
        return None
    check = _CLAIM_CHECK_RE.search(failed.group(2))
    if check is None or _OWED_CHECK_RE.search(failed.group(2)[: check.start() + 1]):
        return None
    subjects = _distinct(_SUBJECT_RE, [check.group(2)])
    return (check.group(1), subjects) if subjects else None


def predicate_of(words: list[str]) -> str | None:
    """
    The predicate a run of words opens with: the first word, and where it ends in a trade code's
    first group, the code's other groups after it, so `packageRole:09 21 16` is read whole.
    """
    if not words:
        return None
    first = words[0].rstrip(".,;")
    if not first:
        return None
    out = [first]
    if _CODED_PREDICATE_RE.search(first):
        for word in words[1:3]:
            group = word.rstrip(".,;")
            if _CODE_GROUP_RE.match(group) is None:
                break
            out.append(group)
    return " ".join(out)


def claimed_write(check: str, value: str, subjects: list[str]) -> dict:
    """
    What a failed claim names beside its row, where its check names one: the predicate after the
    row on a `field updates` claim, the Question on a `questions linked` claim.
    """
    if check == "questions linked":
        questions = _distinct(_QUESTION_RE, [value])
        return {"question": questions[0]} if questions else {}
    if check == "field updates":
        words = value.split()
        at = next((i for i, word in enumerate(words) if word.rstrip(".,;") in subjects), None)
        rest = words[at + 1:] if at is not None else []
        while rest and (not rest[0].rstrip(".,;") or _SUBJECT_RE.match(rest[0])):
            rest = rest[1:]
        predicate = predicate_of(rest)
        return {"predicate": predicate} if predicate else {}
    return {}


def _flat(text: str) -> str:
    """`text` with each control character a space and every run of spaces one, as the ledger holds it."""
    import ledger as ledger_script

    return " ".join(ledger_script.one_line(text).split())


def claim_subjects(line: str) -> list[str] | None:
    """The rows `claim_of` finds on a failed claim, or None."""
    claimed = claim_of(line)
    return claimed[1] if claimed else None


def listed_rows(found: dict[str, list[str]], label: str) -> set[str]:
    """
    The rows a report names on one of its lists: on `manual updates:`, `field updates:` and `page
    citations:` the row each line opens with, a list marker `- ` or `* ` read past, and on any other
    list every row it names.
    """
    lines = found.get(label)
    if not lines or _is_none(lines):
        return set()
    if label not in _ROW_FIRST_LISTS:
        return set(_distinct(_SUBJECT_RE, lines))
    rows = set()
    for line in lines:
        first = _SUBJECT_RE.match(_LIST_MARKER_RE.sub("", line, count=1))
        if first:
            rows.add(first.group(0).rstrip("."))
    return rows


def field_predicates(found: dict[str, list[str]], subject: str) -> set[str]:
    """The predicates the report's `field updates:` lines that open with `subject` name after it."""
    lines = found.get("field updates")
    if not lines or _is_none(lines):
        return set()
    out = set()
    for line in lines:
        words = _LIST_MARKER_RE.sub("", line, count=1).split()
        if len(words) > 1 and words[0].rstrip(".") == subject:
            predicate = predicate_of(words[1:])
            if predicate:
                out.add(predicate)
    return out


def linked_rows(found: dict[str, list[str]], question: str) -> set[str]:
    """The rows the report's `questions linked:` lines naming `question` name."""
    lines = found.get("questions linked")
    if not lines or _is_none(lines):
        return set()
    return {
        row for line in lines if question in _distinct(_QUESTION_RE, [line])
        for row in _distinct(_SUBJECT_RE, [line])
    }


def read_owed_file(path: Path) -> dict:
    """The entries an owed file names, as `parse_owed` reads them."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        raise ReportError(f"cannot read the owed file {path}: {e}") from e
    return parse_owed(text)


def parse_owed(text: str) -> dict:
    """
    The entries an owed file names, each a `not written by read` line or a `check read` line, and
    the subjects it says were held before the read. Each entry is `{"line", "claim", "check",
    "required"}`: `claim` the rows a failed claim names, None on any other line; `required` true on
    a `not written by read` line and a failed claim, the lines `owed:` has to answer, and false on
    every other failed check, which the runner's own check of that kind holds this read to again.
    A failed claim also carries `predicate` (`field updates`) or `question` (`questions linked`)
    where its line names one.
    """
    entries: list[dict] = []
    held: list[str] = []
    others: list[str] = []
    for raw in text.splitlines():
        line = _flat(raw)
        if line and not _OWED_ENTRY_RE.match(line) and not _FAILED_RE.match(line):
            # Any other line of the file, a `no report from read <j>` line among them: a reader
            # that copies one onto `owed:` is not refused for it.
            others.append(line)
        if _OWED_ENTRY_RE.match(line):
            entries.append({"line": line, "claim": None, "check": None, "required": True})
        failed = _FAILED_RE.match(line)
        if failed:
            entry = {"line": line, "claim": None, "check": None, "required": False}
            claimed = claim_of(line)
            if claimed:
                value = _CLAIM_CHECK_RE.search(failed.group(2)).group(2)
                entry.update(claim=claimed[1], check=claimed[0], required=True)
                entry.update(claimed_write(claimed[0], value, claimed[1]))
            entries.append(entry)
        held_line = _HELD_RE.match(line)
        if held_line and held_line.group(1) != "none":
            held.append(held_line.group(1).strip())
    return {"entries": entries, "held": held, "others": others}


_READS_OPENING_RE = re.compile(r"^reads:?\s+", re.IGNORECASE)


def dispatched_spans(reads: str) -> list[str]:
    """
    The spans a manual part's `Reads:` line names, each as written there: `; ` or a line break
    between them, a leading `Reads:` or `reads` and a list marker before a span read past.
    """
    text = _READS_OPENING_RE.sub("", reads.strip())
    spans = [_LIST_MARKER_RE.sub("", span.strip(), count=1).strip() for span in re.split(r";|\r?\n", text)]
    spans = [span for span in spans if span]
    for span in spans:
        if _SPAN_TEXT_RE.match(span) is None:
            raise ReportError(f"the dispatched span {span!r} is not `<code> p<a>-p<b> of <fileId>`")
    return spans


def _report_items(lines: list[str]) -> list[str]:
    """A list label's entries, one per line, a list marker read past and `none` (`_is_none`) reading nothing."""
    if _is_none(lines):
        return []
    items = [_LIST_MARKER_RE.sub("", line.strip(), count=1).strip() for line in lines]
    return [item for item in items if item]


_SPAN_OPENING_RE = re.compile(r"^\S+ p[1-9][0-9]*-p[1-9][0-9]* of \S+")


def span_key(text: str) -> tuple[str, int, int, str] | None:
    """
    A span as its section code, first and last page and file, its `(section p<a>-p<b>)` ending read
    past, so a span matches with or without that ending; None where the text is no span.
    """
    match = _SPAN_TEXT_RE.match(text.strip().rstrip(".").strip())
    return (match.group(1), int(match.group(2)), int(match.group(3)), match.group(4)) if match else None


def _section_lines(found: dict[str, list[str]]) -> list[str]:
    """`section lines:` entries, a line that does not open with a span joined to the line before it."""
    out: list[str] = []
    for line in _report_items(found.get("section lines", [])):
        if out and _SPAN_OPENING_RE.match(line) is None:
            out[-1] = f"{out[-1]} {line}"
        else:
            out.append(line)
    return out


def span_findings(found: dict[str, list[str]], spans: list[str]) -> tuple[list[str], list[tuple[str, str]]]:
    """
    A manual part's `spans read:` and `section lines:` held to the spans its dispatch named, each
    span matched by its code, pages and file with or without its section ending. Strict, each a
    mismatch named `spans` or `section lines`: a dispatched span read nowhere, its section not on
    `sections not checked:` with one of UNREAD_SPAN_REASONS; and a span read with no section line,
    or whose section line lacks one of its four fields. Wording, each `(check, value)`: a span read
    beyond the dispatch's, a span named twice, the dispatch's order not kept, and a section line of
    no span read or named twice.
    """
    strict: list[str] = []
    wording: list[tuple[str, str]] = []
    unread = set()
    for line in _report_items(found.get("sections not checked", [])):
        code = line.split()[0] if line.split() else ""
        if any(reason in line for reason in UNREAD_SPAN_REASONS):
            unread.add(code)
    dispatched = {span_key(span): span for span in spans}
    wanted = [span_key(span) for span in spans if span.split()[0] not in unread]
    read_items = _report_items(found.get("spans read", []))
    read = [span_key(item) for item in read_items]
    for item, key in zip(read_items, read):
        if key is None:
            wording.append(("spans", f"{item[:120]}, which does not name a section, its pages and its file"))
        elif key not in dispatched:
            wording.append(("spans", f"beyond the dispatch, {item[:120]}"))
    missing = [dispatched[key] for key in wanted if key not in read]
    if missing:
        strict.append(f"spans without {'; '.join(missing)}")
    kept = [key for key in read if key in wanted]
    if len(set(kept)) != len(kept):
        wording.append(("spans", "a span named twice"))
    elif kept != [key for key in wanted if key in kept]:
        wording.append(("spans", "read out of the dispatched order"))

    lines = _section_lines(found)
    named: list[tuple[str, int, int, str]] = []
    for line in lines:
        match = _SECTION_LINE_RE.match(line)
        key = span_key(match.group(1)) if match else span_key(" ".join(line.split()[:4]))
        if match is None:
            strict.append(f"section lines {line[:120]}, which is not `<span> | puts: | rows: | left: | silence:`")
        if key is not None:
            named.append(key)
    for key in dict.fromkeys(kept):
        if named.count(key) == 0:
            strict.append(f"section lines {dispatched[key]}, with no section line")
        elif named.count(key) > 1:
            wording.append(("section lines", f"{dispatched[key]}, named twice"))
    for key in named:
        if key not in kept:
            wording.append(("section lines", f"{key[0]} p{key[1]}-p{key[2]} of {key[3]}, pages this read did not name as read"))
    return strict, wording


def span_mismatches(found: dict[str, list[str]], spans: list[str]) -> list[str]:
    """The strict half of `span_findings`: what fails a manual part's read on its spans."""
    return span_findings(found, spans)[0]


# The five shapes of an item a manual part leaves on a section line's `left:` field (its mandate
# 12's bullet on what it leaves): `<what> for <the row's full subject> because no room`, `<what> for
# <the row's full subject> because open Question <its full id>`, `<what> for no row because <why>`,
# `retire for <...>` and `split into <...>`. A `; ` splits the field only where the next segment
# opens one of them, so a `; ` inside a reason stays in its item; a reason that itself holds
# `; retire for`, `; split into` or `; <words> for no row because` is split there, as the part's
# rules tell it to write a comma inside an item.
_LEFT_ITEM_SPLIT_RE = re.compile(
    r";\s+(?=retire for |split into |[^;]*? for (?:scopeItem:[^\s,;()]+|no row) because )"
)
_LEFT_ITEM_RE = re.compile(r"^(?P<what>.+?) for (?P<row>scopeItem:[^\s,;()]+|no row) because (?P<why>.+)$", re.DOTALL)
_LEFT_RESHAPED = ("retire for ", "split into ")
_NO_ROOM_RE = re.compile(r"^no room\b")
_OPEN_QUESTION_RE = re.compile(r"^open Question (question:[^\s,;()]+)\.?$")
LEFT_REASONS_CHECK = "left reasons"
LEFT_SHAPES = ("no room", "open Question", "no row", "retire for", "split into")
LEFT_OUTSIDE = "outside"


def left_items(field: str) -> list[str]:
    """A section line's `left:` field as its items, `none` reading none."""
    text = field.strip()
    if not text or _is_none([text]):
        return []
    return [item.strip() for item in _LEFT_ITEM_SPLIT_RE.split(text) if item.strip()]


def left_shape(row: str, why: str) -> str:
    """The shape of an item for `row` (a subject or `no row`) because `why`, or LEFT_OUTSIDE."""
    why = why.strip()
    if not why:
        return LEFT_OUTSIDE
    if row == "no row":
        return "no row"
    if _NO_ROOM_RE.match(why):
        return "no room"
    if _OPEN_QUESTION_RE.match(why):
        return "open Question"
    return LEFT_OUTSIDE


def left_item_shape(item: str) -> str:
    """One of LEFT_SHAPES for a `left:` item in one of the five shapes, otherwise LEFT_OUTSIDE."""
    text = item.strip()
    for opening in _LEFT_RESHAPED:
        if text.startswith(opening):
            return opening.strip()
    match = _LEFT_ITEM_RE.match(text)
    if match is None:
        return LEFT_OUTSIDE
    return left_shape(match.group("row"), match.group("why"))


def not_written_fields(line: str) -> tuple[str, str, str, str] | None:
    """A `not written:` entry's four fields, `<where> | <what> | <row or no row> | <why>`, or None."""
    parts = [part.strip() for part in line.split(" | ")]
    if len(parts) < 4:
        return None
    return parts[0], parts[1], parts[2], " | ".join(parts[3:])


def not_written_shape(line: str) -> str:
    """The shape of a `not written:` entry, read off its third and fourth fields, or LEFT_OUTSIDE."""
    fields = not_written_fields(line)
    if fields is None:
        return LEFT_OUTSIDE
    row = fields[2]
    if row != "no row" and re.fullmatch(r"scopeItem:[^\s,;()]+", row) is None:
        return LEFT_OUTSIDE
    return left_shape(row, fields[3])


def left_reason_findings(found: dict[str, list[str]]) -> list[tuple[str, str]]:
    """
    A manual part's left items read against the five shapes: each item of a section line's `left:`
    field and each `not written:` entry outside them is a wording finding `(left reasons, <the item,
    140 characters>)`. It never fails a read, and nothing is sent back for it.
    """
    out: list[tuple[str, str]] = []
    for line in _section_lines(found):
        match = _SECTION_LINE_RE.match(line)
        if match is None:
            continue
        for item in left_items(match.group(4)):
            if left_item_shape(item) == LEFT_OUTSIDE:
                out.append((LEFT_REASONS_CHECK, item[:140]))
    for line in _report_items(found.get("not written", [])):
        if not_written_shape(line) == LEFT_OUTSIDE:
            out.append((LEFT_REASONS_CHECK, line[:140]))
    return out


# A window 1 report's `code lists:` entries, one per line or `; ` between them: one entry per kind
# the page's lists print, `<kind> printed <n> recorded <n>`, `<n>` counting each code once however
# many of the page's lists print it, then `, columns not read: <headers>` where cells were left
# blank, `, <k> already recorded on <sheet>` for codes of the same meaning the page adds no column
# to, and `, <k> not readable: <codes>` for codes whose every other cell is blank or unreadable; a
# legend of drawn symbols only, `<what the list is> none printed`; or the whole line `none` where
# the page prints no list.
_CODE_LIST_RE = re.compile(r"^([a-z][A-Za-z0-9]*) printed ([0-9]+) recorded ([0-9]+)((?:, .+)?)$")
_CODE_LIST_COLUMNS_RE = re.compile(r"^columns not read: \S.*$")
_CODE_LIST_ALREADY_RE = re.compile(r"^([0-9]+) already recorded on \S.*$")
_CODE_LIST_UNREADABLE_RE = re.compile(r"^([1-9][0-9]*) not readable: (\S.*)$")
_CODE_LIST_ENDING_RE = re.compile(r", (?=[0-9]+ already recorded on |[0-9]+ not readable: |columns not read: )")
_NONE_PRINTED_RE = re.compile(r"^\S.*? none printed(\W.*)?$")
# Words in parentheses that hold one of an entry's own endings, which a count of the entry's codes
# depends on: a figure printed or recorded, written before or after its word and with or without a
# colon or an equals sign, a count of codes, `already recorded on`, `not readable` or `columns not
# read`, `except`, or a code (`<kind>:<code>`) (`_ASIDE_FACT_RE`); or a bare number, which may be
# part of a code as printed, such as `L(1)`. Such words are never set aside; they stay in their
# place, and an entry that holds one of the first kind in parentheses is out of its shape
# (`code_list_entry`), whichever of its endings the words sit in.
#
# Any other words in parentheses are wording, and are printed as set aside. The check takes a
# kind's printed count on the reader's word and cannot hold it to the page, so words in
# parentheses that restate or qualify that count in some other form are trusted no more and no
# less than the count itself.
_ASIDE_FACT_RE = re.compile(
    r"\b(?:printed|recorded)\s*[:=]?\s*[0-9]|\b[0-9]+\s+(?:printed\b|recorded\b|codes?\b|already recorded\b|not readable\b)|"
    r"\balready recorded on\b|\bnot readable\b|\bcolumns not read\b|"
    r"\bexcept\b|\b[A-Za-z][A-Za-z0-9]*:[^\s:)]",
    re.IGNORECASE,
)
_ASIDE_ENDING_RE = re.compile(_ASIDE_FACT_RE.pattern + r"|^\(\s*[0-9]+\s*\)$", re.IGNORECASE)


def _holds_fact_in_parentheses(text: str) -> bool:
    """Whether words in parentheses left in `text` hold a fact of a `code lists:` entry (`_ASIDE_FACT_RE`).

    Each outermost pair is read whole, with any parentheses inside it, so a code written
    `(doorType:(1))` is a fact; a pair left open runs to the end of the text.
    """
    depth, start = 0, 0
    for at, char in enumerate(text):
        if char == "(":
            if not depth:
                start = at
            depth += 1
        elif char == ")" and depth:
            depth -= 1
            if not depth and _ASIDE_FACT_RE.search(text[start:at + 1]):
                return True
    return bool(depth) and bool(_ASIDE_FACT_RE.search(text[start:]))


def set_aside(text: str) -> tuple[str, list[str]]:
    """
    `text` with each part in parentheses taken out, and those parts as written: a parenthesis
    opened and never closed runs to the end of its line. A closing parenthesis with none open
    stays. Spaces left doubled by a part taken out are made one. A part that holds one of an
    entry's own endings (`_ASIDE_ENDING_RE`) is left in its place, so its entry is read with it.
    """
    kept: list[str] = []
    asides: list[str] = []
    depth = 0
    aside: list[str] = []

    def close() -> None:
        part = "".join(aside).strip()
        if _ASIDE_ENDING_RE.search(part):
            kept.append(f" {part} ")
        elif part:
            asides.append(part)

    for char in text:
        if char == "(":
            depth += 1
            aside.append(char)
        elif char == ")" and depth:
            aside.append(char)
            depth -= 1
            if not depth:
                close()
                aside = []
        elif char == "\n" and depth:
            close()
            aside, depth = [], 0
            kept.append(char)
        elif depth:
            aside.append(char)
        else:
            kept.append(char)
    if aside:
        close()
    lines = [re.sub(r"\s+([,;.])", r"\1", " ".join(line.split())) for line in "".join(kept).split("\n")]
    return "\n".join(lines), [a for a in asides if a]


def code_list_entry(entry: str) -> dict | None:
    """
    One `code lists:` entry read: `{kind, printed, recorded, already, unreadable}` for a kind's
    codes, `{none: True}` for a legend of drawn symbols only, or None where the entry is in neither
    shape, a `not readable` count that is not the number of codes it names among them, or a code
    named not readable twice. Words after `none printed` are read past as words after `none` are
    (`_is_none`): only where they hold no subject, id, code, number, `except` or `but`. An entry
    that still holds a fact in parentheses (`_holds_fact_in_parentheses`) is in neither shape,
    whichever ending the words sit in; a bare number in parentheses is read as part of a code.
    """
    if _holds_fact_in_parentheses(entry):
        return None
    printed_none = _NONE_PRINTED_RE.match(entry)
    if printed_none:
        return {"none": True} if _ENTRY_AFTER_NONE_RE.search(printed_none.group(1) or "") is None else None
    shaped = _CODE_LIST_RE.match(entry)
    if shaped is None:
        return None
    already = 0
    unreadable: set[str] = set()
    rest = shaped.group(4)
    if rest:
        # The endings, in any order: `columns not read:` and `not readable:` run to the next ending
        # or the end.
        for part in _CODE_LIST_ENDING_RE.split(rest[2:]):
            if _CODE_LIST_COLUMNS_RE.match(part):
                continue
            already_part = _CODE_LIST_ALREADY_RE.match(part)
            if already_part is not None:
                already += int(already_part.group(1))
                continue
            unreadable_part = _CODE_LIST_UNREADABLE_RE.match(part)
            if unreadable_part is None:
                return None
            named = [code for code in re.split(r",\s*", unreadable_part.group(2).strip()) if code]
            if len(named) != int(unreadable_part.group(1)) or len(set(named)) != len(named) or unreadable & set(named):
                return None
            unreadable |= set(named)
    return {"kind": shaped.group(1), "printed": int(shaped.group(2)), "recorded": int(shaped.group(3)),
            "already": already, "unreadable": len(unreadable)}


def code_list_entries(lines: list[str]) -> tuple[list[dict], list[str], list[str]]:
    """
    The `code lists:` line's entries read, each entry no kind and printed count can be read from,
    copied whole, and each kind named
    on more than one entry that differ, where the page's lists of one kind take one entry between
    them. The same entry given twice is read once. Words in parentheses are set aside before the
    line is split at `; ` (`set_aside`, which leaves in place a part holding one of an entry's own
    endings), and a line that reads `none` as `_is_none` reads it names no list.
    """
    entries = code_list_texts(lines)
    if entries is None:
        return [], [], []
    if not entries:
        return [], ["no entry, and not none"], []
    read, unshaped, repeated = [], [], []
    seen: list[str] = []
    for entry in entries:
        if entry in seen:
            continue
        seen.append(entry)
        shaped = code_list_entry(entry)
        if shaped is None:
            unshaped.append(entry)
            continue
        if "kind" in shaped and any(e.get("kind") == shaped["kind"] for e in read):
            if shaped["kind"] not in repeated:
                repeated.append(shaped["kind"])
            continue
        read.append(shaped)
    return read, unshaped, repeated


def code_list_texts(lines: list[str]) -> list[str] | None:
    """
    The `code lists:` line's entries as written, its words in parentheses set aside as
    `set_aside` sets them aside, split at `;`, a list marker and a closing stop read past; None
    where the line reads `none`. Words in parentheses that hold a fact stay in their place
    (`set_aside`), so `none (except doorType:A)` and `none (columns not read: Finish)` are each an
    entry, in no shape, and `none (read 1's definitions stand)` reads none.
    """
    text, _asides = set_aside("\n".join(_LIST_MARKER_RE.sub("", line.strip(), count=1) for line in lines))
    lines = [line for line in text.split("\n") if line.strip()]
    if not lines:
        return []
    if _is_none(lines) and not _holds_fact_in_parentheses(text):
        return None
    entries: list[str] = []
    for line in lines:
        entries.extend(part.strip().rstrip(".").strip() for part in re.split(r";\s*", line) if part.strip())
    return entries


def code_list_asides(lines: list[str]) -> list[str]:
    """The words in parentheses on the `code lists:` line, set aside before its entries are read."""
    return set_aside("\n".join(lines))[1]


def code_list_findings(lines: list[str]) -> tuple[list[str], list[tuple[str, str]]]:
    """
    A `code lists:` line held to its entries. Strict, each a mismatch named `code lists`, since the
    codes check counts a kind's codes only off an entry it can read a kind and a printed count from:
    an entry it cannot read them from, and a kind named on two entries that differ. Wording, each
    `(check, value)`: the words set aside in parentheses, and the same entry given twice.
    """
    _read, unshaped, repeated = code_list_entries(lines)
    strict = [f"code lists {entry[:120]}, from which no kind and printed count can be read, so its codes are not counted"
              for entry in unshaped]
    strict += [f"code lists {kind} named on two entries that differ, so its codes are not counted" for kind in repeated]
    wording = [("code lists", f"set aside {aside[:120]}") for aside in code_list_asides(lines)]
    texts = code_list_texts(lines) or []
    wording += [("code lists", f"{entry[:120]}, given twice") for entry in dict.fromkeys(texts) if texts.count(entry) > 1]
    return strict, wording


# --------------------------------------------------------------------------- #
# exclusions
# --------------------------------------------------------------------------- #

# An entry of a report's `exclusions:` line, read after its list marker, backticks and quotes.
EXCLUSION_ENTRY_RE = re.compile(r"^(scopeItem:\S+) \| (?:carried on (scopeItem:\S+), (created|cited)|(taken off))$")
# An exclusion row's name: the work, then ` - by <party>` or ` - Not in Contract`. The greedy work
# takes the last ` - `, so a place inside the work's words (`Unit A - by area - by Tenant`) stays
# in the work.
EXCLUSION_ENDING_RE = re.compile(r"^(?P<work>.+) - (?:[Bb]y (?P<party>.+)|(?P<nic>[Nn]ot in [Cc]ontract))$")
# A party ending this way names who supplies or installs one half of the work, as a supply or
# install row's name does, and makes no exclusion row. The party named there may itself hold
# parentheses, as a package named `Mechanical (HVAC)` does.
SUPPLY_FORM_RE = re.compile(r"\((?:supplied|installed) by (?:[^()]|\([^()]*\))*\)$", re.IGNORECASE)
# The endings no package or trade carries, compared folded; ` - Not in Contract` is one too.
FIXED_ENDINGS = ("owner", "tenant", "utility", "separate contract")
FIXED = "fixed"
NOT_ON_RECORD = "not on the record"
EXCLUSION_SHAPE = "<subject> | carried on <subject>, created or cited, or <subject> | taken off"


def exclusion_party(name: str) -> str | None:
    """None where a name has no exclusion ending, FIXED for a fixed ending, otherwise the party it names."""
    match = EXCLUSION_ENDING_RE.match(" ".join(name.split()))
    if match is None:
        return None
    if match.group("nic"):
        return FIXED
    party = match.group("party").strip()
    if SUPPLY_FORM_RE.search(party):
        return None
    return FIXED if party.casefold() in FIXED_ENDINGS else party


def _exclusion_text(line: str) -> str:
    """An `exclusions:` entry as it is compared: no list marker, backticks or outer quotes."""
    text = _LIST_MARKER_RE.sub("", line.strip(), count=1).replace("`", "").strip().strip('"\'').strip()
    return " ".join(text.split())


def exclusion_entries(lines: list[str]) -> tuple[list[tuple[str, str | None, str]], list[str], list[str]]:
    """
    The `exclusions:` line's entries, each `(subject, carrier or None, created, cited or taken off)`,
    then the entries out of that shape and the entries given twice. A `none` line has none.
    """
    if _is_none(lines):
        return [], [], []
    texts = [_exclusion_text(line) for line in lines]
    texts = [text for text in texts if text]
    entries: list[tuple[str, str | None, str]] = []
    unshaped: list[str] = []
    for text in dict.fromkeys(texts):
        match = EXCLUSION_ENTRY_RE.match(text)
        if match is None:
            unshaped.append(text)
        elif match.group(4):
            entries.append((match.group(1), None, "taken off"))
        else:
            entries.append((match.group(1), match.group(2), match.group(3)))
    repeated = [text for text in dict.fromkeys(texts) if texts.count(text) > 1]
    return entries, unshaped, repeated


def exclusion_entry_findings(lines: list[str]) -> tuple[list[str], list[tuple[str, str]]]:
    """
    A report's `exclusions:` line held to its shape. Strict, a mismatch named `exclusions`: an
    entry out of shape, since the line is the runner's only source for which rows to ask about.
    Wording: the same entry given twice.
    """
    _entries, unshaped, repeated = exclusion_entries(lines)
    strict = [f"exclusions {text[:160]}, not in the shape {EXCLUSION_SHAPE}" for text in unshaped]
    wording = [("exclusions", f"{text[:160]}, given twice") for text in repeated]
    return strict, wording


def record_rows(lines: list[str]) -> dict[str, tuple[str, str | None]]:
    """
    Rows as the runner copies them off `verify_unit`, `<subject> | <name> | <trade or none>`, each
    subject's name and trade, `None` for `none`: the subject before the first ` | `, the trade after
    the last and the name between, so a name holding ` | ` is read whole. `<subject> | not on the
    record` reads as NOT_ON_RECORD.
    """
    rows: dict[str, tuple[str, str | None]] = {}
    for raw in lines:
        line = _LIST_MARKER_RE.sub("", raw.strip(), count=1).replace("`", "").strip()
        if not line:
            continue
        subject, bar, rest = line.partition(" | ")
        subject = subject.strip()
        if not bar or not subject:
            raise ReportError(f"the row {line[:120]!r} is not `<subject> | <name> | <trade or none>`")
        if rest.strip() == NOT_ON_RECORD:
            rows[subject] = (NOT_ON_RECORD, None)
            continue
        name, bar, trade = rest.rpartition(" | ")
        if not bar or not name.strip():
            raise ReportError(f"the row {line[:120]!r} is not `<subject> | <name> | <trade or none>`")
        trade = trade.strip()
        rows[subject] = (name.strip(), None if trade.lower() in ("none", "null", "") else trade)
    return rows


def _stdin_block(lines: list[str], label: str) -> int | None:
    return next((i for i, line in enumerate(lines) if line == f"{label}:" or line.startswith(f"{label}: ")), None)


def exclusions_findings(text: str) -> tuple[list[str], list[tuple[str, str]]]:
    """
    A report's `exclusions:` line held to the record, off the runner's copy of the unit's
    `verify_unit` answer and of each `cited` carrier's: the mismatches, each `exclusions <value>`,
    and the wording findings, as the `exclusions` mode says.
    """
    lines = [raw.strip() for raw in text.splitlines()]
    at_subjects = _stdin_block(lines, "subjects")
    if at_subjects is None:
        raise ReportError("stdin carries no `subjects:` line")
    at_cited = _stdin_block(lines, "cited")
    if at_cited is not None and at_cited < at_subjects:
        raise ReportError("stdin carries its `cited:` line before its `subjects:` line")
    found = sections("\n".join(lines[:at_subjects]), ("exclusions",))
    if "exclusions" not in found:
        # A report with no `exclusions:` line names no exclusion row (OPTIONAL_LABELS): every
        # exclusion row the record shows under the unit's prefix is then a row not named.
        found = {"exclusions": ["none"]}
    end = at_cited if at_cited is not None else len(lines)
    subjects = record_rows([lines[at_subjects][len("subjects:"):]] + lines[at_subjects + 1:end])
    cited = record_rows([lines[at_cited][len("cited:"):]] + lines[at_cited + 1:]) if at_cited is not None else {}
    entries, _unshaped, repeated = exclusion_entries(found["exclusions"])
    mismatches: list[str] = []
    wording: list[tuple[str, str]] = [("exclusions", f"{entry[:160]}, given twice") for entry in repeated]

    named: set[str] = set()
    for subject, carrier, how in entries:
        if subject not in subjects:
            mismatches.append(f"exclusions {subject} is named and is not a row under the unit's prefix")
            continue
        name, trade = subjects[subject]
        if how == "taken off":
            if trade is not None:
                wording.append(("exclusions", f"{subject} is named taken off, and it is on the list with trade {trade}"))
            continue
        party = exclusion_party(name)
        if party is None:
            mismatches.append(f"exclusions {subject} is named, and its name {name[:80]!r} has no exclusion ending")
            continue
        named.add(subject)
        if party == FIXED or trade is None:
            wording.append(("exclusions", f"{subject} is named, and it now ends with a fixed ending or is off the "
                                          f"list, so its carrier is not checked"))
            continue
        if how == "created":
            if carrier not in subjects:
                mismatches.append(f"exclusions {carrier}, named as created for {subject}, is not a row under the unit's prefix")
                continue
            carrier_name, carrier_trade = subjects[carrier]
        else:
            if carrier not in cited:
                raise ReportError(f"the cited row {carrier} is not on stdin")
            carrier_name, carrier_trade = cited[carrier]
            if carrier_name == NOT_ON_RECORD:
                mismatches.append(f"exclusions {carrier}, named as cited for {subject}, is not on the record")
                continue
        if exclusion_party(carrier_name) is not None:
            mismatches.append(f"exclusions {carrier}, named as carrying {subject}, is itself an exclusion row")
        elif carrier_trade is None:
            mismatches.append(f"exclusions {carrier}, named as carrying {subject}, is off the list or has no trade")

    for subject, (name, trade) in subjects.items():
        party = exclusion_party(name)
        if party in (None, FIXED) or trade is None or subject in named:
            continue
        mismatches.append(f"exclusions {subject} ends with {party} and is not named")
    return mismatches, wording


# A failed check of an earlier read that a printed note was named nowhere, as the owed file copies
# the runner's note of it: the note was sent back once already.
_NOTE_SENT_BACK_RE = re.compile(r"\bnote ([1-9][0-9]*) printed for this unit is named 0 times\b")


# What the check prints for a printed general note that a read named nowhere after the note was
# sent back once: the runner appends it as an `anomaly` note, and the closing report names the
# note's sheet and standard as it names a note whose outcome is `not reached` (close_report's
# GENERAL_NOTE_NOT_REACHED_RE reads it).
GENERAL_NOTE_NOT_REACHED = "general note not reached: {sheet} p{page} | standard: {standard}"


def general_note_findings(found: dict[str, list[str]], kind: str, notes: list[int] | None,
                          owed: dict | None = None,
                          said: dict[int, dict] | None = None) -> tuple[list[str], list[tuple[str, str]], list[str]]:
    """
    A standard lines unit's `general notes:` line and a manual part's `general notes compared:`
    line. Each entry opens with `note <n>` and the note's sheet and page; every subject after
    `cited:` is on `updated subjects:`; a Question after `Question` is on `questions raised ids:`
    and one after `reply` on `questions replied ids:`. A note with rows left, or not reached, needs
    no other line: the closing report reads these entries off the report itself.

    Strict, each a mismatch, since the runner checks on the record only the rows and ids the
    report's lists name: a subject after `cited:` missing from `updated subjects:`, a Question or a
    reply missing from its id list; and, with `notes`, the numbers the notes script printed for the
    unit, a printed note no entry in its shape names. An entry out of its shape names no note,
    whatever number it opens with. Where `owed`, the read's owed file, names a failed check of an
    earlier read for that same note, the note was sent back once already: the read passes, and the
    third list carries the note as `GENERAL_NOTE_NOT_REACHED` gives it, off `said` (each printed
    note's `sheet`, `page` and `standard`), for the runner to append as an `anomaly` note. Wording,
    each `(check, value)`: an entry out of its shape, a note named twice, and a note named that was
    not printed.
    """
    label = {"standard": "general notes", "manual": "general notes compared"}.get(kind)
    if label is None:
        return [], [], []
    strict: list[str] = []
    wording: list[tuple[str, str]] = []
    not_reached: list[str] = []
    updated = set(_distinct(_SUBJECT_RE, found.get("updated subjects", [])))
    raised = set(_distinct(_QUESTION_RE, found.get("questions raised ids", [])))
    replied = set(_distinct(_REPLY_RE, found.get("questions replied ids", [])))
    named: dict[int, int] = {}
    for entry in _report_items(found.get(label, [])):
        shaped = (GENERAL_NOTE_RE if kind == "standard" else COMPARED_NOTE_RE).match(entry)
        outcome = _COMPARED_OUTCOME_RE.match(shaped.group(6).strip()) if shaped and kind == "manual" else None
        if shaped is None or (kind == "manual" and outcome is None):
            wording.append((label, f"not in its shape: {entry[:120]}"))
            continue
        number = int(shaped.group(1))
        named[number] = named.get(number, 0) + 1
        if kind == "standard":
            for subject in _distinct(_SUBJECT_RE, [shaped.group(4)]):
                if subject not in updated:
                    strict.append(f"{label} note {number} cited {subject}, which is not on updated subjects")
            continue
        asked, answered = outcome.group(1), outcome.group(2)
        if asked is not None and asked.rstrip(".") not in raised:
            strict.append(f"{label} note {number} names Question {asked}, which is not on questions raised ids")
        if answered is not None and answered.rstrip(".") not in replied:
            strict.append(f"{label} note {number} names reply {answered}, which is not on questions replied ids")
    if notes is not None:
        sent_back = {int(n) for entry in (owed or {}).get("entries", [])
                     for n in _NOTE_SENT_BACK_RE.findall(entry["line"])}
        for number in notes:
            count = named.get(number, 0)
            if count == 0 and number in sent_back:
                note = (said or {}).get(number)
                not_reached.append(GENERAL_NOTE_NOT_REACHED.format(
                    sheet=note["sheet"], page=note["page"], standard=note["standard"]) if note else
                    GENERAL_NOTE_NOT_REACHED.format(sheet=f"note-{number}", page=1, standard="not known"))
            elif count == 0:
                strict.append(f"{label} note {number} printed for this unit is named 0 times")
            elif count > 1:
                wording.append((label, f"note {number} named {count} times"))
        for number in sorted(set(named) - set(notes)):
            wording.append((label, f"note {number} is named and was not printed for this unit"))
    return strict, wording, not_reached


def general_note_mismatches(found: dict[str, list[str]], kind: str, notes: list[int] | None) -> list[str]:
    """The strict half of `general_note_findings`: what fails a read on its general notes."""
    return general_note_findings(found, kind, notes)[0]


def printed_notes(run_folder: Path, unit: str) -> list[int] | None:
    """
    The numbers of the general notes the notes script prints for a window 3 unit, or None where the
    run folder cannot tell (no window 3 plan, a unit it does not carry, no ledger), so none is held.
    """
    import general_notes

    try:
        return general_notes.printed(run_folder, unit)
    except Exception:  # noqa: BLE001 - a run folder that cannot tell holds nothing
        return None


def printed_notes_said(run_folder: Path, unit: str) -> dict[int, dict] | None:
    """
    Each general note the notes script prints for a window 3 unit, by its number, with its `sheet`,
    `page` and `standard`; None where the run folder cannot tell, as `printed_notes` says.
    """
    import general_notes

    try:
        return general_notes.printed_said(run_folder, unit)
    except Exception:  # noqa: BLE001 - a run folder that cannot tell holds nothing
        return None


def sheet_page_of(run_folder: Path, kind: str, unit: str) -> tuple[str, int] | None:
    """
    The sheet number and 1-based page of a window 1 or window 2 unit's sheet, off its plan and the
    inventory; None for a repeated lines unit or where the run folder cannot tell.
    """
    if kind not in SHEET_KIND_WINDOWS:
        return None
    try:
        plan = _json_file(run_folder / "plan" / f"window-{SHEET_KIND_WINDOWS[kind]}.json")
        key = next((u.get("unitKey") for u in plan.get("units") or [] if isinstance(u, dict) and u.get("id") == unit), None)
        inventory = _json_file(run_folder / "inventory.json")
        row = next((s for s in inventory.get("sheets") or [] if isinstance(s, dict) and s.get("unitKey") == key), None)
    except ReportError:
        return None
    if key is None or row is None:
        return None
    number, page = str(row.get("sheetNumber") or "").strip(), row.get("pageInPdf")
    return (number, page) if number and isinstance(page, int) and page >= 1 else None


def problems(text: str, kind: str, owed: dict | None = None, owed_given: bool = False,
             spans: list[str] | None = None,
             sheet_type: tuple[str | None, str | None] | None = None,
             notes: list[int] | None = None,
             run_folder: Path | None = None, unit: str | None = None) -> tuple[list[str], list[str]]:
    """
    What keeps a report from being read, and the mismatches that fail its read, `<check> <value>`
    each: `findings`, less its wording findings and its repairs.
    """
    found = findings(text, kind, owed, owed_given, spans, sheet_type, notes, run_folder, unit)
    return found["broken"], found["strict"]


def findings(text: str, kind: str, owed: dict | None = None, owed_given: bool = False,
             spans: list[str] | None = None,
             sheet_type: tuple[str | None, str | None] | None = None,
             notes: list[int] | None = None,
             run_folder: Path | None = None, unit: str | None = None,
             notes_said: dict[int, dict] | None = None,
             sheet: tuple[str, int] | None = None) -> dict:
    """
    The check's reading of a report. Returns `broken`, what keeps the report from being read at all
    (empty where it can be read); `strict`, the mismatches that fail the read, `<check> <value>`
    each; `wording`, the rest of what the report wrote out of the form asked for, `(check, value)`
    each, which fails nothing and goes on the ledger as a note; `not_written`, the owed entries this
    read answered `not written, <why>` that its own `not written:` line does not carry, each copied
    whole for the runner's note; and `anomalies`, the lines the runner appends as this read's
    `anomaly` notes so the closing report names what the read left: a page the report says was not
    read from its picture, in close_report's PICTURE_RE shape, where its `anomalies:` line does not
    already carry it so; and a general note named nowhere after it was sent back
    (`GENERAL_NOTE_NOT_REACHED`).

    `owed` is the owed file read, or None with `owed_given` for `--owed none`. `spans` are a
    manual part's dispatched spans. `sheet_type` is what `scan_sheet_type` found for a sheet
    reader's unit, its type and why it is not held; None where no run folder was given. `notes`
    are the general notes the notes script prints for a standard lines unit or a manual part, and
    `notes_said` each one's sheet, page and standard; None where no run folder was given or it
    cannot tell. `sheet` is a sheet reader's sheet number and page (`sheet_page_of`). `run_folder`
    and `unit`, given together, hold a package review to its role, its allowance, its search list
    and what it left, as `review_mismatches` says.

    A package review keeps every check it had: on a review every finding is strict.

    A report that is not whole as written is held as `loose_text` gives it where that reads whole,
    as `chosen_text` says, and every other reading of the report takes the same text.
    """
    chosen = chosen_text(text, (kind,))
    held_to = owed
    if kind == "review" and run_folder is not None and unit is not None and is_second_review(unit):
        held_to = with_handoff_owed(owed, handoff(run_folder, unit))
    out = _findings(chosen, kind, held_to, owed_given or held_to is not None, spans, sheet_type, notes,
                    notes_said, sheet)
    if not out["broken"] and kind == "review" and run_folder is not None and unit is not None:
        out["strict"].extend(review_mismatches(_sections(chosen, LABELS[kind]), run_folder, unit, owed))
    return out


def with_handoff_owed(owed: dict | None, state: dict) -> dict | None:
    """
    The owed file a second review's read is held to: the runner's, with the checks the handoff
    hands on from the first review in mode whole added, those this read still owes as `still_owed`
    gives them, which the second review answers on its `owed:` line as a read of the first would.
    Any other mode hands nothing on.
    """
    if state["mode"] != "whole" or not state["owed"]:
        return owed
    handed = parse_owed("\n".join(state["owed"]))
    if owed is None:
        return handed
    lines = {entry["line"] for entry in owed["entries"]}
    return {**owed, "entries": owed["entries"] + [e for e in handed["entries"] if e["line"] not in lines],
            "others": owed.get("others", []) + [o for o in handed["others"] if o not in owed.get("others", [])]}


# The labels a report may leave out and still be read, by kind, each a wording finding where it
# is missing: a manual part's `carried:` line, which no script reads (the carry file is on disk),
# and the `exclusions:` line. A report written before that line existed is read as it always was,
# and a report that leaves it out names no exclusion row: the `exclusions` mode then holds every
# exclusion row the record shows under the unit's prefix as not named.
OPTIONAL_LABELS = {"manual": ("carried", "exclusions"), "sheet": ("exclusions",), "vocabulary": ("exclusions",)}

# A range of rows on a list, as a reader writes one: `<prefix><a> to <prefix><b>`, `through` or
# `thru` in place of `to`, the second subject written whole or as `-<b>` or `<b>` alone; or a long
# dash, or a hyphen with a space on each side, between two subjects written whole, since a subject
# holds hyphens of its own and a reader may write a row's name after a dash. The long dashes and
# the ellipsis character are named by their code points.
_RANGE_DASHES = "".join(chr(point) for point in (0x2013, 0x2014))
_RANGE_MARKS = _RANGE_DASHES + chr(0x2026)
_SUBJECT_RANGE_RE = re.compile(
    r"(scope[A-Za-z]*:[^\s,;()]*?-)([0-9]+)"
    r"(?: (?:to|through|thru) (?:\1|-)?|(?: - |\s*[" + _RANGE_DASHES + r"]\s*)\1)"
    r"([0-9]+)(?![^\s,;()])"
)
# The most rows one range is read as.
MAX_RANGE = 2000
# Text on a list that reads as a range of rows the check did not expand: a subject, then `to`,
# `through`, `thru`, a long dash or an ellipsis and a word carrying a number, or a hyphen with a
# space on each side and a second subject. It is never read as its two ends.
_RANGE_LEFT_RE = re.compile(
    r"scope[A-Za-z]*:[^\s,;()]+(?:\s*(?:\bto\b|\bthrough\b|\bthru\b|[" + _RANGE_MARKS + r"]|\.\.\.)\s*"
    r"|\s+-\s+(?=scope[A-Za-z]*:))[^\s,;()]*[0-9][^\s,;()]*",
    re.IGNORECASE,
)


def subject_ranges(lines: list[str]) -> tuple[list[str], list[str]]:
    """
    The subjects a list names, each once in order, a range of rows (`_SUBJECT_RANGE_RE`) read as
    every row in it, `none` (`_is_none`) naming none; and each range it does not read as rows, as
    written with why: one written last row first, one of more than MAX_RANGE rows, and any other
    text `_RANGE_LEFT_RE` finds, such as two ends of different numberings. The subjects leave out
    each range not read, ends and all.
    """
    if _is_none(lines):
        return [], []
    out: list[str] = []
    left: list[str] = []
    for line in lines:
        def expand(match: re.Match) -> str:
            first, last = int(match.group(2)), int(match.group(3))
            if last < first:
                left.append(f"{match.group(0)}, written last row first")
                return " "
            if last - first > MAX_RANGE:
                left.append(f"{match.group(0)}, more than {MAX_RANGE} rows")
                return " "
            return " ".join(f"{match.group(1)}{n}" for n in range(first, last + 1))
        expanded = _SUBJECT_RANGE_RE.sub(expand, line)
        for match in _RANGE_LEFT_RE.finditer(expanded):
            left.append(f"{match.group(0)}, whose two ends are not rows of one numbering to count between")
        expanded = _RANGE_LEFT_RE.sub(" ", expanded)
        out.extend(_distinct(_SUBJECT_RE, [expanded]))
    return list(dict.fromkeys(out)), left


def subjects_of(lines: list[str]) -> list[str]:
    """The subjects a list names, as `subject_ranges` reads them, each range not read left out."""
    return subject_ranges(lines)[0]


_FIRST_NUMBER_RE = re.compile(r"[0-9]+")


def sent_figures(found: dict[str, list[str]]) -> tuple[int, int] | None:
    """
    The `sent:` and `landed:` figures: the first whole number after each, whatever words follow
    it, or None where either has none.
    """
    text = " ".join(found.get("sent", []))
    before, at, after = text.partition("landed:")
    sent = _FIRST_NUMBER_RE.search(before)
    landed = _FIRST_NUMBER_RE.search(after.split("conflicts:")[0]) if at else None
    if sent is None or landed is None:
        return None
    return int(sent.group(0)), int(landed.group(0))


def _findings(text: str, kind: str, owed: dict | None, owed_given: bool, spans: list[str] | None,
              sheet_type: tuple[str | None, str | None] | None,
              notes: list[int] | None, notes_said: dict[int, dict] | None = None,
              sheet: tuple[str, int] | None = None) -> dict:
    out: dict = {"broken": [], "strict": [], "wording": [], "not_written": [], "anomalies": []}
    labels = LABELS[kind]
    found = _sections(text, labels)
    optional = OPTIONAL_LABELS.get(kind, ()) + (REVIEW_LATER_LABELS if kind == "review" else ())
    missing = [label for label in labels if label not in found and label not in optional]
    if missing:
        # A few labels and a count, so the runner's note on it stays one short clause.
        named = ", ".join(missing[:4]) + (f" and {len(missing) - 4} more" if len(missing) > 4 else "")
        out["broken"] = [f"not whole: no {named}"]
        return out
    created_line = _CREATED_LINE_RE.match("created: " + " ".join(found["created"][:1]))
    if created_line is None:
        out["broken"] = ["not whole: the created line is not `created: <n>   updated: <n>   questions raised: <n>   questions replied: <n>`"]
        return out
    counts = [_whole_number(value) for value in created_line.groups()]
    if None in counts:
        out["broken"] = ["not whole: a count on the created line is not a whole number"]
        return out
    created, _updated, raised, replied = counts
    if sent_figures(found) is None:
        out["broken"] = ["not whole: the sent line carries no whole `sent:` and `landed:` numbers"]
        return out
    if kind in WINDOW_3_KINDS and re.search(r"\d+", " ".join(found["searches"][:1])) is None:
        out["broken"] = ["not whole: the `searches:` line carries no whole number"]
        return out

    wording: list[tuple[str, str]] = out["wording"]
    strict: list[str] = out["strict"]
    for label in OPTIONAL_LABELS.get(kind, ()):
        if label not in found:
            wording.append((label, f"no `{label}:` line"))
    sent_line = _SENT_LINE_RE.match("sent: " + " ".join(found["sent"][:1]))
    if sent_line is None or None in (_whole_number(sent_line.group(1)), _whole_number(sent_line.group(2))):
        sent, landed = sent_figures(found)
        wording.append(("sent", f"{' '.join(found['sent'])[:120]}, read as sent {sent} landed {landed}"))

    # A count every report shape makes equal to its list is compared with it: each scope item
    # created has one subject on `created subjects:`, a range of rows read as every row in it, and
    # each Question raised one id on `questions raised ids:`. `questions replied:` counts replies
    # while its list names the Questions replied to, so two replies to one Question count 2 and
    # list 1: the count is held to at least one id where it is above 0, and to the ids listed.
    # `updated:` counts rows its list leaves off (a heading-only row, a retired row) and leaves off
    # rows a list names (a citation the door answered duplicate), so it is compared with no list.
    #
    # The runner checks on the record each subject and id a report names, and holds the `created:`
    # figure to the rows the record gained, so a created figure that disagrees with its list is a
    # wording finding. A range of rows the check cannot read as rows fails the read: the runner
    # would check its two ends alone. A Question or reply figure above what the ids name fails the
    # read, since the runner checks only the ids named; ids beyond the figure are each checked, so
    # that is a wording finding that names them.
    count_findings: list[tuple[str, str]] = []
    created_subjects, ranges_left = subject_ranges(found["created subjects"])
    strict.extend(f"created subjects {left[:160]}, so its rows are not read" for left in ranges_left)
    if len(created_subjects) != created and not ranges_left:
        count_findings.append(("report", f"created {created} and created subjects {len(created_subjects)}"))
    raised_ids = [] if _is_none(found["questions raised ids"]) else _distinct(_QUESTION_RE, found["questions raised ids"])
    if raised > len(raised_ids):
        strict.append(f"report questions raised {raised} and questions raised ids {len(raised_ids)}: "
                      f"the ids name fewer Questions than the figure claims")
    elif raised < len(raised_ids):
        count_findings.append(("report", f"questions raised {raised} and questions raised ids {len(raised_ids)}, "
                                         f"naming {', '.join(raised_ids)[:120]}"))
    replied_ids = [] if _is_none(found["questions replied ids"]) else _distinct(_REPLY_RE, found["questions replied ids"])
    if replied > 0 and not replied_ids:
        strict.append(f"report questions replied {replied} and questions replied ids 0: no id names a reply the figure claims")
    elif replied < len(replied_ids):
        count_findings.append(("report", f"questions replied {replied} and questions replied ids {len(replied_ids)}, "
                                         f"naming {', '.join(replied_ids)[:120]}"))
    wording.extend(count_findings)

    if kind == "vocabulary":
        code_strict, code_wording = code_list_findings(found["code lists"])
        strict.extend(code_strict)
        wording.extend(code_wording)

    if kind in EXCLUSION_KINDS:
        exclusion_strict, exclusion_wording = exclusion_entry_findings(found.get("exclusions", ["none"]))
        strict.extend(exclusion_strict)
        wording.extend(exclusion_wording)

    if kind in SHEET_KIND_WINDOWS:
        scan_strict, scan_wording = scan_findings(found, sheet_type)
        strict.extend(scan_strict)
        wording.extend(scan_wording)
        if sheet_type is None or sheet_type[1] != REPEATED_NOT_HELD:
            out["anomalies"].extend(picture_anomalies(found, sheet))

    owed_notes: list[tuple[str, str]] = []
    if owed is not None or owed_given:
        owed_strict, owed_wording, not_written = _owed_findings(found, kind, owed, created_subjects)
        strict.extend(owed_strict)
        # A package review's `_owed_findings` wording is only its notes, which stay notes below.
        (owed_notes if kind == "review" else wording).extend(owed_wording)
        out["not_written"] = not_written
    if spans is not None and kind == "manual":
        span_strict, span_wording = span_findings(found, spans)
        strict.extend(span_strict)
        wording.extend(span_wording)
    if kind == "manual":
        # A part's left items outside the five shapes are wording only: never strict, never sent back.
        wording.extend(left_reason_findings(found))
    note_strict, note_wording, not_reached = general_note_findings(found, kind, notes, owed, notes_said)
    strict.extend(note_strict)
    wording.extend(note_wording)
    out["anomalies"].extend(not_reached)

    if kind == "review":
        # A package review keeps every check it had: what is wording on another kind fails its read,
        # an `owed:` answer that matches no entry aside.
        strict[:0] = [f"{check} {value}" for check, value in wording]
        wording[:] = owed_notes
    return out


def _problems(text: str, kind: str, owed: dict | None, owed_given: bool, spans: list[str] | None,
              sheet_type: tuple[str | None, str | None] | None,
              notes: list[int] | None) -> tuple[list[str], list[str]]:
    found = _findings(text, kind, owed, owed_given, spans, sheet_type, notes)
    return found["broken"], found["strict"]


def wording_line(check: str, value: str) -> str:
    """
    A wording finding as the check prints it, ready for the runner's note: `wording <check>: <value>`.
    A value copied from an owed entry can end `, read <k>`, the ending every later step counts as a
    failed check: it is written `of read <k>` instead, so the note never ends in a read number.
    """
    import ledger as ledger_script

    line = " ".join(ledger_script.one_line(f"wording {check}: {value}").split())[:180].rstrip(" ,")
    return re.sub(r", read ([1-9][0-9]*)$", r" of read \1", line)


# The text sources a `text read:` line names, longest first so `textLayerAndOcr` is not read as
# `textLayer`.
_TEXT_SOURCE_RE = re.compile(r"\b(textlayerandocr|textlayer|ocr|none|repeated lines)\b", re.IGNORECASE)


def text_read_of(found: dict[str, list[str]]) -> str:
    """The `text read:` value as the reader wrote it, its first clause, without quotes or backticks."""
    value = " ".join(found.get("text read") or []).split(",")[0]
    return value.strip().strip("`\"'").strip()


# Where on a `text read:` line a source word stands after words that say it was not there (`no
# textLayer available`): that word is not the source.
_SOURCE_NEGATED_RE = re.compile(r"\b(?:no|not|never|without|none|lacks?|lacking|missing)\s+(?:\w+\s+)?$", re.IGNORECASE)


def text_source_of(whole: str) -> re.Match | None:
    """
    The first source word on a `text read:` value (`_TEXT_SOURCE_RE`) that no word before it says
    was not there, as `_SOURCE_NEGATED_RE` reads it; None where the line names none so.
    """
    for named in _TEXT_SOURCE_RE.finditer(whole):
        if named.group(1).lower() != "none" and _SOURCE_NEGATED_RE.search(whole[: named.start()]):
            continue
        return named
    return None


# The words of the check's own failure, which a later read copies onto its `owed:` line, and which
# say nothing of that read's page.
_PICTURE_FAILED = "neither read from the picture nor not read from the picture"
# A sheet reader is told to name a page `read from the picture` where it read the page from a
# render. That statement is the picture read: a render named without it is none, so whether a
# render failed, came back blank or was never looked at needs no reading of the words around it.
# The words of its own clause can take the statement back: a word that denies before it (`not read
# from the picture`, `failed to read from the picture`), read back to the last `and` or `so`,
# since what comes before those speaks of something else (`no text layer so read from the
# picture`); or a denial right after it (`read from the picture was not possible`), unless the
# words after it open a reason or a place (`read from the picture since the text failed`). The
# check and the closing report both judge the statement here, so they take the same words the
# same way.
_PICTURE_STATEMENT_RE = re.compile(r"\bread from (?:the|its) picture\b", re.IGNORECASE)
_CLAUSE_START_RE = re.compile(r"\b(?:and|so|then|instead|therefore)\b", re.IGNORECASE)
_DENIED_BEFORE_RE = re.compile(
    r"\b(?:not|never|cannot|unable|none|nothing|neither|nor|without|fail\w*)\b|n't\b", re.IGNORECASE)
_DENIED_AFTER_RE = re.compile(
    r"^\s*(?!(?:since|because|as|after|when|where|while|to|for|with|at|on|in|of)\b)"
    r"(?:\w+\s+){0,2}(?:not|never|impossible|unsuccessful|fail\w*|\w+n't)\b",
    re.IGNORECASE,
)
_PIECE_SPLIT_RE = re.compile(r"[;,()\n]|\.(?![0-9])|\bbut\b|\bthough\b", re.IGNORECASE)


def picture_statements_in(text: str) -> tuple[bool, bool]:
    """
    What a line says of its page's picture: whether a statement on it stands (`read from the
    picture`, `read from its picture`, in any capitals, its own clause not taking it back), and
    whether one is taken back (`not read from the picture`, `could not be read from its picture`,
    `read from the picture failed`).
    """
    read = unread = False
    for piece in _PIECE_SPLIT_RE.split(text):
        for said in _PICTURE_STATEMENT_RE.finditer(piece):
            clause = _CLAUSE_START_RE.split(piece[:said.start()])[-1]
            if _DENIED_BEFORE_RE.search(clause) or _DENIED_AFTER_RE.match(piece[said.end():]):
                unread = True
            else:
                read = True
    return read, unread


def picture_statements(found: dict[str, list[str]]) -> tuple[bool, list[str]]:
    """
    What a report says of its picture, on any line but `owed:` (where a read answers an earlier
    read's failed check in that check's words, which are read past wherever they are copied):
    whether any line says the page was read from the picture, and each line that says, in words
    that take the statement back, that it was not (`not read from the picture`, `could not be read
    from the picture`, `never read from its picture`), as `picture_statements_in` reads them.
    """
    read = False
    unread: list[str] = []
    for label, lines in found.items():
        if label == "owed":
            continue
        for line in lines:
            text = line.replace(_PICTURE_FAILED, "")
            said_read, said_unread = picture_statements_in(text)
            read = read or said_read
            if said_unread and text not in unread:
                unread.append(text)
    return read, unread


def picture_said(found: dict[str, list[str]]) -> bool:
    """Whether a report says on any line that its page was read, or was not read, from the picture."""
    read, unread = picture_statements(found)
    return read or bool(unread)


# A page or part of one not read from the picture, as a reader writes it on `pages unread:` and,
# ending `, run only`, on `anomalies:`; close_report.py reads the second as its PICTURE_RE.
_PICTURE_LINE_RE = re.compile(r"^(\S+) p([1-9][0-9]*) not read from the picture: (.+?)(?:, run only)?$")


def picture_anomalies(found: dict[str, list[str]], sheet: tuple[str, int] | None) -> list[str]:
    """
    The lines the runner appends as `anomaly` notes so the closing report lists and counts the page
    as not read from its picture, where the report says so in any words and its `anomalies:` line
    does not already carry it in close_report's PICTURE_RE shape (`<sheet> p<n> not read from the
    picture: <what>, run only`). A statement already in that shape on another line is copied with
    `, run only`; any other is written for `sheet`, the unit's sheet number and page, with the
    reader's own words as what was left. Without `sheet`, a statement in other words names its page
    off its own line where it opens `<sheet> p<n>`, and is otherwise left out.
    """
    _read, unread = picture_statements(found)
    if not unread:
        return []

    def bare(line: str) -> str:
        line = " ".join(_LIST_MARKER_RE.sub("", line.strip(), count=1).split()).rstrip(" ,.;")
        return line.removesuffix(", run only").rstrip(" ,.;")

    # The pages the `anomalies:` line already names in PICTURE_RE's shape, `, run only` and all, by
    # sheet and page: the closing report reads those as written.
    named = {(m.group(1), m.group(2)) for line in _report_items(found.get("anomalies", []))
             if (flat := " ".join(_LIST_MARKER_RE.sub("", line.strip(), count=1).split()).rstrip(" .;")).endswith(", run only")
             and (m := _PICTURE_LINE_RE.match(flat))}
    out: list[str] = []
    for line in unread:
        flat = bare(line)
        shaped = _PICTURE_LINE_RE.match(flat)
        if shaped:
            where = (shaped.group(1), shaped.group(2))
            words = shaped.group(3)
        else:
            if named:
                continue
            if sheet is not None:
                where = ("-".join(sheet[0].split()), str(sheet[1]))
            else:
                opening = re.match(r"^(\S+) p([1-9][0-9]*)\b", flat)
                if opening is None:
                    continue
                where = (opening.group(1), opening.group(2))
            words = re.sub(rf"^{re.escape(where[0])} p{where[1]}\b[\s:,;.-]*", "", flat)
        if where in named:
            continue
        named.add(where)
        out.append(f"{where[0]} p{where[1]} not read from the picture: {words[:160].rstrip(' ,.;')}, run only")
    return out


def scan_findings(found: dict[str, list[str]],
                  sheet_type: tuple[str | None, str | None] | None) -> tuple[list[str], list[tuple[str, str]]]:
    """
    A sheet reader's `text read:` line and its picture statement. The source is the first of
    `textLayer`, `ocr`, `textLayerAndOcr`, `none` or `repeated lines` the line names with no word
    before it saying it was not there (`text_source_of`: `no textLayer available` names no
    source); any other words on it, a source it does not name, and `repeated lines` on a sheet with
    a type, are wording findings named `scan`. Where the unit's sheet is of a type
    PICTURE_SHEET_TYPES names and its text was not its own text layer, the report says on any line,
    `anomalies:` and `text read:` among them, that the page was read from the picture or, in any
    words that negate the read, not read from it (`picture_statements`): a report that says neither
    anywhere fails its read, a mismatch named `scan`. A page said not to be read from its picture
    is handed to the closing report by `picture_anomalies`. `sheet_type` is None where no run
    folder was given, and otherwise the type and why it is not held.
    """
    said = text_read_of(found)
    whole = " ".join(found.get("text read") or []).strip()
    named = text_source_of(whole)
    source = named.group(1).lower() if named else None
    wording: list[tuple[str, str]] = []
    if source is None:
        wording.append(("scan", f"text read {whole[:100] or 'empty'}, which names none of textLayer, ocr, "
                                f"textLayerAndOcr, none or repeated lines"))
    elif said.lower() != source:
        wording.append(("scan", f"text read {whole[:100]}, read as {named.group(1)}"))
    if source == REPEATED_TEXT_READ:
        # Only a repeated lines unit reads no one page of its own. A sheet that says it read repeated
        # lines is held to its picture as any sheet whose text was not its own text layer.
        repeated_unit = sheet_type is not None and sheet_type[1] == REPEATED_NOT_HELD
        if sheet_type is None or sheet_type[0] is None or repeated_unit:
            return [], wording
        wording.append(("scan", "text read repeated lines on a sheet, which is no file's repeated lines"))
    if sheet_type is None or sheet_type[0] not in PICTURE_SHEET_TYPES or source == "textlayer":
        return [], wording
    if picture_said(found):
        return [], wording
    return [f"scan text read {said} on a {sheet_type[0]} sheet, and the report names the page neither "
            f"read from the picture nor not read from the picture"], wording


def scan_mismatches(found: dict[str, list[str]], sheet_type: tuple[str | None, str | None] | None) -> list[str]:
    """The strict half of `scan_findings`: what fails a sheet reader's read on its picture."""
    return scan_findings(found, sheet_type)[0]


def scan_sheet_type(run_folder: Path, kind: str, unit: str) -> tuple[str | None, str | None]:
    """
    The sheet type a sheet reader's unit is held to, and why it is not held where it is not: a
    repeated lines unit, a unit or sheet the run folder does not carry, a sheet with no type, or a
    plan or inventory that cannot be read. A unit with nothing to hold it to is never refused for it.
    """
    try:
        return sheet_type_of(run_folder, unit, SHEET_KIND_WINDOWS[kind])
    except ReportError as e:
        return None, str(e)


def _owed_findings(found: dict[str, list[str]], kind: str, owed: dict | None,
                   created_subjects: list[str]) -> tuple[list[str], list[tuple[str, str]], list[str]]:
    """
    The `owed:` line held to the owed file. An answer is the only place a read says what became of
    a write an earlier read owed, and the runner checks on the record only what the report's own
    lists name, so every answer that could settle an entry without a write the lists name fails the
    read. Strict, each a mismatch named `owed`: an entry the file requires (`required`) that no
    `owed:` line names; an answer with no outcome the entry takes; `written <row>` naming another
    row than the failed check names, a row this report's list for that write does not name, a
    field update without its predicate, or a Question link without its Question; on an ordinary
    entry, `written <row>` naming neither a row this read created nor one it wrote a field on;
    `read, nothing to write` on a window 3 unit; and two answers to one entry that differ. Wording,
    each `(check, value)`: a line that answers nothing on the file, an `owed:` line where the read
    was handed no owed file, and the same answer given twice. The third list: each entry this read
    answered `not written, <why>` that a window 3 report's own `not written:` line does not carry,
    copied whole, which the runner notes as this read's own `not written:` entry. On a package
    review every one of these fails its read but a line that answers nothing on the file, which
    stays a note.
    """
    strict: list[str] = []
    wording: list[tuple[str, str]] = []
    repairs: list[str] = []
    review = kind == "review"

    def finding(value: str) -> None:
        if review:
            strict.append(f"owed {value}")
        else:
            wording.append(("owed", value))

    def fails(value: str) -> None:
        strict.append(f"owed {value}")

    # A list marker before an entry is read past, as on `field updates:`, and each line is read as
    # the ledger holds it, a control character a space, as the owed file was written off it.
    lines = [] if _is_none(found["owed"]) else [_flat(_LIST_MARKER_RE.sub("", line, count=1)) for line in found["owed"]]
    if owed is None:
        if lines:
            finding(f"{lines[0][:120]}, and this read was handed nothing owed")
        return strict, wording, repairs
    held = set(owed["held"])
    own = [subject for subject in created_subjects if subject not in held]
    field_subjects = listed_rows(found, "field updates")
    not_written = _flat(" ".join(found.get("not written", [])))
    answers: dict[int, str] = {}
    for line in lines:
        at = next(
            (i for i, entry in enumerate(owed["entries"])
             if line == entry["line"] or line.startswith(f"{entry['line']} |")), None,
        )
        if at is None:
            if any(line == other or line.startswith(f"{other} |") for other in owed.get("others", [])):
                continue
            # A note on every unit kind, a package review's among them: each entry the file requires
            # is still held below, so an answer that matches none leaves nothing owed unanswered.
            wording.append(("owed", f"{line[:120]}, which answers no entry of the Owed file"))
            continue
        if not owed["entries"][at]["required"]:
            # A failed check that held no claimed write: put right in this read, and the runner's
            # check of that kind holds this read to it again, so any answer, or none, is taken.
            continue
        claim = owed["entries"][at]["claim"]
        entry = owed["entries"][at]["line"]
        answer = line[len(entry):].strip().removeprefix("|").strip()
        if at in answers:
            if " ".join(answer.split()) == " ".join(answers[at].split()):
                finding(f"{entry[:120]}, given the same answer twice")
            else:
                fails(f"{entry[:120]}, given two answers that differ")
            continue
        answers[at] = answer
        if claim is not None:
            # A write an earlier read claimed and its check did not find: written now, the row named
            # on this read's own list for that write, which the runner's check holds to the record
            # again, or said not to be needed. The row need not be one this read created. Where
            # the failed claim names the predicate or the Question, this read's line names it too.
            outcome = _CLAIM_OUTCOME_RE.match(answer)
            label = CLAIM_LISTS[owed["entries"][at]["check"]]
            if outcome is None:
                fails(f"{entry[:120]}, answered with neither `written <row>` nor `not needed, <why>`")
            elif outcome.group(1) is not None:
                subject = outcome.group(1).rstrip(".,")
                predicate = owed["entries"][at].get("predicate")
                question = owed["entries"][at].get("question")
                if subject not in claim:
                    fails(f"{entry[:120]}, written {subject}, which is not the row the failed check names")
                elif subject not in listed_rows(found, label):
                    fails(f"{entry[:120]}, written {subject}, which this report's `{label}:` line does not name")
                elif predicate and predicate not in field_predicates(found, subject):
                    fails(
                        f"{entry[:120]}, written {subject}, which no line of this report's "
                        f"`field updates:` names with the predicate {predicate}"
                    )
                elif question and subject not in linked_rows(found, question):
                    fails(
                        f"{entry[:120]}, written {subject}, which this report's `questions linked:` "
                        f"line for {question} does not name"
                    )
            continue
        outcome = _OUTCOME_RE.match(answer)
        if outcome is None:
            fails(f"{entry[:120]}, answered with none of `written <row>`, `read, nothing to write` "
                  f"or `not written, <why>`")
        elif outcome.group(1) is not None:
            subject = outcome.group(1).rstrip(".,")
            if subject not in own and subject not in field_subjects:
                fails(f"{entry[:120]}, written {subject}, which this read neither created nor named on "
                      f"`field updates:`")
        elif outcome.group(0).startswith("read, nothing"):
            if kind in WINDOW_3_KINDS:
                fails(f"{entry[:120]}, read with nothing to write, which only a sheet's unread part may say")
        else:
            body = _OWED_ENTRY_RE.match(entry).group(2)
            if kind in WINDOW_3_KINDS and body not in not_written:
                if review:
                    strict.append(f"owed {entry[:120]}, not written and not on this report's `not written:` line")
                elif body not in repairs:
                    repairs.append(body)
    for i, entry in enumerate(owed["entries"]):
        if entry["required"] and i not in answers:
            strict.append(f"owed {entry['line'][:120]}, not named on the `owed:` line")
    return strict, wording, repairs


def _owed_mismatches(found: dict[str, list[str]], kind: str, owed: dict | None, created_subjects: list[str]) -> list[str]:
    """The strict half of `_owed_findings`: what fails a read on its `owed:` line."""
    return _owed_findings(found, kind, owed, created_subjects)[0]


def report_text(data: bytes) -> str | None:
    """
    A report's bytes as text, strictly UTF-8, or None where they are not: one decoding for a report
    file and for a returned message on stdin, so the two are held alike. A file that opens with a
    byte order mark is read in the encoding the mark names, its mark dropped: a shell on Windows
    writes a file as UTF-16 with a mark unless it is told otherwise, and a model writing its report
    through one leaves the same report.
    """
    for mark, encoding in ((codecs.BOM_UTF8, "utf-8"), (codecs.BOM_UTF16_LE, "utf-16-le"),
                           (codecs.BOM_UTF16_BE, "utf-16-be")):
        if data.startswith(mark):
            data, chosen = data[len(mark):], encoding
            break
    else:
        chosen = "utf-8"
    try:
        return data.decode(chosen)
    except UnicodeDecodeError:
        return None


def problems_of_file(path: Path, kind: str) -> list[str]:
    """Why the report at `path` is no usable report, or nothing where it is whole and agrees."""
    if not path.is_file():
        return ["missing"]
    try:
        data = path.read_bytes()
    except OSError as e:
        return [f"not whole: cannot be read ({e})"]
    text = report_text(data)
    if text is None:
        return [NOT_UTF8]
    broken, mismatches = problems(text, kind)
    return broken or mismatches


# --------------------------------------------------------------------------- #
# The ledger, as this script reads it
# --------------------------------------------------------------------------- #

def unit_history(ledger: Path, window: str, unit: str) -> dict:
    """
    One unit's lines of one window, by read: each read's notes and its `verified` line, a read
    being the unit's `dispatch` lines above. Only whole lines are read.
    """
    import ledger as ledger_script

    try:
        data = ledger.read_bytes()
    except OSError as e:
        raise ReportError(f"cannot read the ledger at {ledger}: {e}") from e
    text = data[: data.rfind(b"\n") + 1].decode("utf-8", "replace")
    dispatches = 0
    reads: dict[int, dict] = {}
    latest = None
    for number, raw in enumerate(ledger_script.lines_of(text), 1):
        parts = raw.strip().split()
        if len(parts) < 4 or parts[0] not in ("dispatch", "verified", "note"):
            continue
        if parts[1] != window or parts[3] != unit:
            continue
        if parts[0] == "dispatch":
            dispatches += 1
            latest = None
            continue
        read = reads.setdefault(dispatches, {"notes": [], "verified": None})
        if parts[0] == "verified":
            result = parts[parts.index("result") + 1] if "result" in parts[:-1] else None
            read["verified"] = {"line": number, "pass": parts[2], "result": result, "text": raw.strip()}
            latest = (dispatches, read["verified"])
        else:
            read["notes"].append({"pass": parts[2], "kind": parts[4] if len(parts) > 4 else "", "clause": " ".join(parts[5:]), "text": raw.strip()})
    return {"dispatches": dispatches, "reads": reads, "latest": latest}


def check_note_place(run_folder: Path, kind: str, unit: str, read: int) -> tuple[str, str, int]:
    """
    Where `check --read` puts its lines on the ledger: `note <window> <pass> <unit>`, the sheet the
    closing report reads after the unit, and the read. Checked off the ledger and the read plan
    alone, before the report is read.
    """
    import close_report
    import ledger as ledger_script

    window = SHEET_KIND_WINDOWS.get(kind, "3")
    ledger = run_folder / "ledger.md"
    dispatches, pass_id, sheet = 0, None, None
    try:
        data = ledger.read_bytes()
    except OSError as e:
        raise ReportError(f"cannot read the ledger at {ledger}: {e}") from e
    for raw in ledger_script.lines_of(data[: data.rfind(b"\n") + 1].decode("utf-8", "replace")):
        parts = raw.strip().split()
        if len(parts) >= 4 and parts[:2] == ["dispatch", window] and parts[3] == unit:
            dispatches += 1
            pass_id = parts[2]
            rest = parts[5:] if len(parts) > 4 and parts[4] == "sheets" else []
            listed = [s.strip() for s in " ".join(rest[: rest.index("purpose")] if "purpose" in rest else rest).split(",")]
            sheet = next((s for s in listed if s and s != "none"), None)
    if read < 1 or read != dispatches:
        raise ReportError(
            f"unit {unit} carries {dispatches} dispatch lines in window {window}, so read {read} is not "
            f"the read to check; give --read the count of its dispatch lines"
        )
    if window == "3":
        planned = close_report.read_plan_3(run_folder)["units"].get(unit)
        sheet = planned["package"] if planned else None
        if sheet is None:
            raise ReportError(f"the read plan at {run_folder / 'read-plan.md'} carries no unit {unit}")
    return f"note {window} {pass_id} {unit}", sheet or "repeated lines", read


def check_lines(found: dict, place: tuple[str, str, int] | None) -> list[str]:
    """
    What `check` prints on exit 0 and 3: its mismatches or `report whole`, then its wording and
    anomaly lines, each as the ledger line the runner appends where `--read` gave `place`.
    """
    head, sheet, read = place if place else ("", "", 0)
    out = [f"{head} deviation {sheet} {line}, read {read}" if place else line for line in found["strict"]]
    out = out or ["report whole"]
    out += [f"{head} deviation {sheet} {wording_line(c, v)}" if place else wording_line(c, v) for c, v in found["wording"]]
    anomalies = [f"not written: {entry}" for entry in found["not_written"]] + list(found["anomalies"])
    out += [f"{head} anomaly {line}" if place else f"anomaly {line}" for line in anomalies]
    return out


# --------------------------------------------------------------------------- #
# owed
# --------------------------------------------------------------------------- #

def owed_lines(history: dict, unit: str, read: int, held: list[str]) -> list[str]:
    reads = history["reads"]
    passed = [j for j in range(1, read) if (reads.get(j) or {}).get("verified") and reads[j]["verified"]["result"] == "ok"]
    since = passed[-1] if passed else 1
    entries: list[str] = []
    seen: set[str] = set()
    for j in range(since, read):
        for note in (reads.get(j) or {}).get("notes", []):
            if note["kind"] == "anomaly" and note["clause"].startswith(_NOT_WRITTEN_NOTE):
                body = note["clause"][len(_NOT_WRITTEN_NOTE):].strip()
                if body and body not in seen:
                    seen.add(body)
                    entries.append(f"not written by read {j}: {body}")
    ended: list[str] = []
    for j in range(since + 1 if passed else 1, read):
        here = reads.get(j) or {}
        if here.get("verified") and here["verified"]["result"] == "ok":
            continue
        # Each note of a read that did not pass, ending `, read <j>`, says how that read ended.
        for note in here.get("notes", []):
            if note["kind"] != "deviation":
                continue
            end = _READ_END_RE.search(note["clause"])
            if end is None or int(end.group(1)) != j:
                continue
            if _NO_REPORT_RE.search(note["clause"]):
                line = f"no report from read {j}"
            else:
                line = f"check read {j} failed: {note['clause']}"
            if line not in ended:
                ended.append(line)
    out = [f"owed: {unit} read {read}"]
    out += [f"held: {subject}" for subject in held] or ["held: none"]
    out += entries + ended or ["none"]
    return out


def repairs_only(entries: list[dict]) -> bool:
    """
    Whether owed entries, as `parse_owed` reads them, name only a failed `headings` or `rows
    ordered` check of a package review: a read held to them repairs its headings or the rows' order
    alone and harvests nothing.
    """
    return bool(entries) and all(
        entry["check"] is None and _FAILED_RE.match(entry["line"]) and _REPAIR_CHECK_RE.search(entry["line"])
        and not any(name in entry["line"] for name in _NOT_REPAIR_CHECKS)
        for entry in entries
    )


def repair_start(history: dict, unit: str) -> int | None:
    """
    The read whose report says what a review harvested, left and handed on, off the ledger alone:
    the unit's latest verified read, or, where that read was a repair (its owed lines, as
    `owed_lines` builds them, name only failed `headings` or `rows ordered` checks), the read the
    run of repairs ending there started from, whose own failed checks were those alone. A repair
    reports every line but its headings and order as `none` or 0, so that read's `left:`, `terms:`,
    `left by the parts:` and other lines stand. None where no read verified, or where the read the
    repairs started from has no `verified` line reading mismatch, so the ledger cannot tell.
    """
    latest = history["latest"]
    if latest is None:
        return None
    read = latest[0]
    while read > 1 and repairs_only(parse_owed("\n".join(owed_lines(history, unit, read, [])))["entries"]):
        read -= 1
    if read == latest[0]:
        return read
    verified = (history["reads"].get(read) or {}).get("verified")
    if not verified or verified["result"] != "mismatch":
        return None
    return read


def owed_read_is_first(run_folder: Path, window: str, unit: str, read: int) -> bool:
    """
    Whether `read` is the unit's first read, which is handed `Owed: none` and owes nothing; a read
    that is neither the first nor the unit's next read is refused. Checked off the ledger alone,
    before anything is read on stdin.
    """
    if window not in ("1", "2", "3"):
        raise ReportError(f"window {window!r}: owed work is handed on in windows 1, 2 and 3")
    history = unit_history(run_folder / "ledger.md", window, unit)
    if read == 1 and history["dispatches"] <= 1:
        return True
    if read < 2 or read - 1 > history["dispatches"] or read < history["dispatches"]:
        raise ReportError(
            f"unit {unit} carries {history['dispatches']} dispatch lines in window {window}, so read "
            f"{read} is not its next read; a first read is handed `Owed: none`"
        )
    return False


def write_owed(run_folder: Path, window: str, unit: str, read: int, held_text: str) -> Path:
    if owed_read_is_first(run_folder, window, unit, read):
        raise ReportError(f"read {read} is unit {unit}'s first read, which is handed `Owed: none`")
    ledger = run_folder / "ledger.md"
    history = unit_history(ledger, window, unit)
    held = [line.strip() for line in held_text.splitlines() if line.strip() and line.strip() != "none"]
    path = run_folder / OWED_FOLDER / f"{unit}.read-{read}.md"
    _publish(path, "".join(f"{line}\n" for line in owed_lines(history, unit, read, held)).encode("utf-8"))
    return path


# --------------------------------------------------------------------------- #
# trades
# --------------------------------------------------------------------------- #

TRADES_FOLDER = "trades"
TRADES_WRITTEN_SUFFIX = ".written"


def _publish(path: Path, data: bytes) -> None:
    import ledger as ledger_script

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        ledger_script.publish(path, data)
    except (OSError, ledger_script.LedgerError) as e:
        raise ReportError(str(e)) from None


def _trade_lines(unit: str, text: str) -> list[str]:
    """
    A unit's set of trades lines off stdin, each in one of the file's two shapes, or none: `none`
    alone, or `<unit id> none`.
    """
    lines = [" ".join(raw.split()) for raw in text.splitlines() if raw.strip()]
    if lines in (["none"], [f"{unit} none"]):
        return []
    if not lines:
        raise ReportError("no line on stdin; give the unit's trade and touched lines, or none")
    out: list[str] = []
    counts: dict[str, str] = {}
    for line in lines:
        parts = line.split(" ")
        if parts[0] != unit:
            raise ReportError(f"the line {line!r} names unit {parts[0]}, and this call writes unit {unit}'s set alone")
        if len(parts) >= 4 and parts[1] == "trade" and parts[-1].isdigit():
            code = " ".join(parts[2:-1])
            if counts.get(code, parts[-1]) != parts[-1]:
                raise ReportError(f"catalog id {code} carries two counts, {counts[code]} and {parts[-1]}; a set names each once")
            counts[code] = parts[-1]
        elif not (len(parts) >= 3 and parts[1] == "touched"):
            raise ReportError(
                f"the line {line!r} is neither `<unit id> trade <catalog id> <count>` nor "
                f"`<unit id> touched <catalog id>`"
            )
        if line not in out:
            out.append(line)
    return out


def trades_read(run_folder: Path, pass_id: str, unit: str) -> int:
    """
    The read whose set a trades write is: the read the unit's last `verified` line naming the pass
    closed, counted by the unit's `dispatch` lines of that window above it.
    """
    import ledger as ledger_script

    ledger = run_folder / "ledger.md"
    try:
        data = ledger.read_bytes()
    except OSError as e:
        raise ReportError(f"cannot read the ledger at {ledger}: {e}; a unit's trades are written after its verified line") from e
    dispatches: dict[str, int] = {}
    read = None
    for raw in ledger_script.lines_of(data[: data.rfind(b"\n") + 1].decode("utf-8", "replace")):
        parts = raw.split()
        if len(parts) < 4 or parts[3] != unit:
            continue
        if parts[0] == "dispatch":
            dispatches[parts[1]] = dispatches.get(parts[1], 0) + 1
        elif parts[0] == "verified" and parts[2] == pass_id:
            read = dispatches.get(parts[1], 0)
    if read is None:
        raise ReportError(
            f"the ledger carries no verified line of unit {unit} naming pass {pass_id}; a unit's "
            f"trades are written after its read is verified, under the pass that line names"
        )
    return read


def written_read(run_folder: Path, pass_id: str, unit: str) -> int | None:
    """The read whose trades set the marker `<pass id>.written` says was written for the unit."""
    written = run_folder / TRADES_FOLDER / f"{pass_id}{TRADES_WRITTEN_SUFFIX}"
    try:
        lines = written.read_bytes().decode("utf-8").splitlines() if written.is_file() else []
    except (OSError, UnicodeDecodeError) as e:
        raise ReportError(f"cannot read {written}: {e}") from e
    for line in lines:
        parts = line.split()
        if len(parts) == 3 and parts[0] == unit and parts[1] == "read" and parts[2].isdigit():
            return int(parts[2])
    return None


def write_trades(run_folder: Path, pass_id: str, unit: str, text: str) -> list[str]:
    """
    Make the pass's trades file hold exactly the unit's set on stdin: the unit's earlier lines taken
    out, the new ones put where the first of them stood or at the end, every other line as it was,
    published whole. Then the unit's line on `<pass id>.written` beside it becomes `<unit id> read
    <k>`, `<k>` the read the unit's last `verified` line naming the pass closed, which says that
    read's set was written, an empty set included. The same set written twice changes nothing.
    """
    read = trades_read(run_folder, pass_id, unit)
    new = _trade_lines(unit, text)
    path = run_folder / TRADES_FOLDER / f"{pass_id}.txt"
    try:
        old = path.read_bytes().decode("utf-8") if path.is_file() else ""
    except (OSError, UnicodeDecodeError) as e:
        raise ReportError(f"cannot read the trades file {path}: {e}") from e
    kept: list[str] = []
    at = None
    for raw in old.splitlines():
        if raw.split()[:1] == [unit]:
            at = len(kept) if at is None else at
            continue
        kept.append(raw)
    at = len(kept) if at is None else at
    lines = kept[:at] + new + kept[at:]
    data = "".join(f"{line}\n" for line in lines).encode("utf-8")
    out = []
    if not path.is_file() or path.read_bytes() != data:
        _publish(path, data)
        out.append(f"unit_report: wrote unit {unit}'s {len(new)} trades lines to {path}")
    else:
        out.append(f"unit_report: {path} already holds unit {unit}'s {len(new)} trades lines")
    written = path.parent / f"{pass_id}{TRADES_WRITTEN_SUFFIX}"
    try:
        marks = written.read_bytes().decode("utf-8").splitlines() if written.is_file() else []
    except (OSError, UnicodeDecodeError) as e:
        raise ReportError(f"cannot read {written}: {e}") from e
    mark = f"{unit} read {read}"
    if mark not in marks:
        kept_marks = [line for line in marks if line.split()[:1] != [unit]]
        _publish(written, "".join(f"{line}\n" for line in [*kept_marks, mark]).encode("utf-8"))
    out.append(f"unit_report: {written} names unit {unit}'s set of read {read}")
    return out


def touched_of_reads(run_folder: Path, window: str, unit: str, kind: str) -> tuple[list[str], list[int]]:
    """
    The catalog ids every read of the unit that carries a `verified` line, ok or mismatch, named on
    its `trades touched:` line, each once in read order: off the read's own report where the report
    check holds it whole, and otherwise off the confirmed file the runner wrote for that read. A
    failed read's writes stay on the record, so its trades count. Returns the ids and the reads
    whose trades are not known, neither file being on file.
    """
    import pass_summary

    if window not in ("1", "2", "3"):
        raise ReportError(f"window {window!r}: a unit's touched trades are gathered in windows 1, 2 and 3")
    history = unit_history(run_folder / "ledger.md", window, unit)
    ids: list[str] = []
    unknown: list[int] = []
    for read in sorted(j for j in history["reads"] if j >= 1):
        if history["reads"][read].get("verified") is None:
            continue
        report = pass_summary.unit_report(run_folder / REPORTS_FOLDER, unit, read, history["dispatches"])
        text = None
        if report.is_file():
            try:
                text = report_text(report.read_bytes())
            except OSError:
                text = None
        if text is not None and not problems(text, kind)[0]:
            lines = sections(text, LABELS[kind]).get("trades touched", [])
            codes = [] if _is_none(lines) else _catalog_ids(lines)
        elif (run_folder / CONFIRMED_FOLDER / confirmed_name(unit, read)).is_file():
            codes = confirmed_touched(run_folder / CONFIRMED_FOLDER / confirmed_name(unit, read))
        else:
            unknown.append(read)
            continue
        ids.extend(code for code in codes if code not in ids)
    return ids, unknown


def unknown_touched_note(unit: str, read: int) -> str:
    """The clause of the anomaly note that says a read's touched trades are not known."""
    return (
        f"the trades read {read} of {unit} wrote to are not known, since neither a whole report of "
        f"that read nor the runner's record of its check is on file, run only"
    )


def note_unknown_touched(run_folder: Path, window: str, unit: str, unknown: list[int]) -> list[str]:
    """
    Append one anomaly note through the ledger script for each read whose touched trades are not
    known, under the pass of the unit's latest `verified` line, so the check-in names it. A read the
    ledger already carries that note for is left alone, so a second run appends nothing.
    """
    import ledger as ledger_script

    if not unknown:
        return []
    history = unit_history(run_folder / "ledger.md", window, unit)
    said = {note["clause"] for read in history["reads"].values() for note in read["notes"] if note["kind"] == "anomaly"}
    last = max(j for j, read in history["reads"].items() if read.get("verified"))
    pass_id = history["reads"][last]["verified"]["pass"]
    notes = [
        f"note {window} {pass_id} {unit} anomaly {unknown_touched_note(unit, read)}"
        for read in unknown if unknown_touched_note(unit, read) not in said
    ]
    if not notes:
        return []
    try:
        return ledger_script.append_lines(run_folder / "ledger.md", notes)
    except ledger_script.LedgerError as e:
        raise ReportError(str(e)) from None


# --------------------------------------------------------------------------- #
# confirmed
# --------------------------------------------------------------------------- #

CONFIRMED_FOLDER = "confirmed"
CONFIRMED_LABELS = ("updated subjects", "questions raised ids", "questions replied ids", "trades touched", "standards")
# The list a runner may leave out, as a runner before it was added did: a confirmed file without it
# leaves that read's general notes not known to the notes script.
CONFIRMED_OPTIONAL = ("standards",)
_CONFIRMED_TOKENS = {
    "updated subjects": _SUBJECT_RE, "questions raised ids": _QUESTION_RE,
    "questions replied ids": _REPLY_RE,
}


def _catalog_ids(lines: list[str]) -> list[str]:
    """The catalog ids of a `trades touched:` list, one per line or comma separated, each once."""
    ids: list[str] = []
    for line in lines:
        for part in _LIST_MARKER_RE.sub("", line, count=1).split(","):
            code = " ".join(part.split())
            if code and code not in ids:
                ids.append(code)
    return ids


def confirmed_touched(path: Path) -> list[str]:
    """The catalog ids on a confirmed file's `trades touched:` line, for the unit's `touched` lines."""
    try:
        found = sections(path.read_bytes().decode("utf-8"), CONFIRMED_LABELS)
    except (OSError, UnicodeDecodeError) as e:
        raise ReportError(f"cannot read the confirmed file {path}: {e}") from e
    lines = found.get("trades touched", [])
    return [] if _is_none(lines) else _catalog_ids(lines)


def confirmed_name(unit: str, read: int) -> str:
    return f"{unit}.read-{read}.md"


def check_confirmed_read(window: str, read: int) -> None:
    """The window and read a confirmed file is written for, checked before anything is read on stdin."""
    if window not in ("1", "2", "3"):
        raise ReportError(f"window {window!r}: a check's lists are kept in windows 1, 2 and 3")
    if read < 1:
        raise ReportError(f"read {read} is no read; reads count from 1")


def write_confirmed(run_folder: Path, window: str, unit: str, read: int, text: str) -> Path:
    """
    The lists a runner's check confirmed for one read verified off the reader's returned message,
    the catalog ids on its `trades touched:` line and the notes on its `standards:` line as the
    reader reported them, written to
    `<run folder>/confirmed/<unit id>.read-<k>.md` before that read's closing append, so a later
    runner merges the lists, and writes the unit's whole trades set, `touched` lines included,
    where no whole report of the read is on file.
    """
    check_confirmed_read(window, read)
    found = sections(text, CONFIRMED_LABELS)
    missing = [label for label in CONFIRMED_LABELS if label not in found and label not in CONFIRMED_OPTIONAL]
    if missing:
        raise ReportError(
            f"no {', '.join(f'`{label}:`' for label in missing)} line on stdin; give the five "
            f"lists, each `none` where it names none"
        )
    body = [
        f"confirmed: {unit} read {read}, the lists the runner's check confirmed off the reader's "
        f"returned message; no line below says a page was read or a search was run",
    ]
    for label in CONFIRMED_LABELS:
        if label not in found:
            continue
        if _is_none(found[label]):
            body.append(f"{label}: none")
            continue
        if label == "standards":
            # Each note as reported, one per line under the label, for the notes script to read.
            body.append(f"{label}:")
            body.extend(" ".join(entry.split()) for entry in _report_items(found[label]))
            continue
        if label == "trades touched":
            body.append(f"{label}: {', '.join(_catalog_ids(found[label]))}")
            continue
        tokens = _distinct(_CONFIRMED_TOKENS[label], found[label])
        if not tokens:
            raise ReportError(f"the `{label}:` list names nothing in its shape and is not `none`")
        body.append(f"{label}: {' '.join(tokens)}")
    path = run_folder / CONFIRMED_FOLDER / confirmed_name(unit, read)
    _publish(path, "".join(f"{line}\n" for line in body).encode("utf-8"))
    return path


# --------------------------------------------------------------------------- #
# restore
# --------------------------------------------------------------------------- #

# The package id runs up to the comma after it, so a manual part's and a standard lines unit's line,
# `package <id>, manual part after ...`, is read as its own kind.
_PLAN_UNIT_RE = re.compile(r"^[1-9][0-9]*\. (\S+): (.+?), trade (.+?), (?:reads (.+?), )?package ([^\s,]+)(.*)$")
_PART_RE = re.compile(r"^, manual part after (\S+), reads (.+?)(?: verified| skipped)?$")
_STANDARD_RE = re.compile(r"^, standard lines after (\S+)(?: verified| skipped)?$")


def _plan_unit(plan: Path, unit: str) -> dict:
    """The unit's line in the window 3 read plan and the pass whose block holds it."""
    try:
        lines = plan.read_text(encoding="utf-8").splitlines()
    except OSError as e:
        raise ReportError(f"cannot read the read plan at {plan}: {e}") from e
    first = next((line.strip() for line in lines if line.strip()), "")
    if first != "# Read plan: window 3":
        raise ReportError(f"{plan} is no window 3 read plan; a report is restored in window 3 alone")
    current = None
    for raw in lines:
        if raw.strip() == "## Deliberately left out":
            break
        heading = re.match(r"^### (\S+?)\.\s", raw)
        if heading:
            current = heading.group(1)
            continue
        match = _PLAN_UNIT_RE.match(raw.strip())
        if match and match.group(1) == unit and current is not None:
            part = _PART_RE.match(match.group(6))
            standard = _STANDARD_RE.match(match.group(6))
            spans = part.group(2) if part else (match.group(4) or "no manual pages")
            after = part.group(1) if part else standard.group(1) if standard else None
            return {
                "pass": current, "name": match.group(2), "trade": match.group(3),
                "package": match.group(5), "kind": "manual" if part else "standard" if standard else "review",
                "spans": spans.removesuffix(" verified").removesuffix(" skipped"),
                "after": None if after == "none" else after,
            }
    raise ReportError(f"{plan} carries no unit {unit}; a unit the read plan does not carry is not restored")


def _names_of(run_folder: Path, unit: str) -> tuple[list[str], list[str]]:
    lines: list[str] = []
    files: list[str] = []
    seen: dict[str, str] = {}
    folder = run_folder / "names"
    for path in sorted(folder.glob("*.txt")) if folder.is_dir() else []:
        for raw in path.read_text(encoding="utf-8").splitlines():
            fields = raw.split("\t")
            if len(fields) == 3 and fields[0].strip() == unit:
                seen[fields[1].strip()] = fields[2].strip()
                if path.name not in files:
                    files.append(path.name)
    lines = [f"{subject}\t{name}" for subject, name in seen.items()]
    return lines, files


def _trades_of(run_folder: Path, pass_id: str, unit: str) -> tuple[str | None, Path]:
    import pass_summary

    path = run_folder / "trades" / f"{pass_id}.txt"
    if not path.is_file():
        return None, path
    try:
        trades = pass_summary.read_trades(path).get(unit, [])
    except pass_summary.SummaryError:
        return None, path
    ordered = sorted(trades, key=lambda pair: (-pair[1], pair[0]))
    return (", ".join(f"{code} x{count}" for code, count in ordered) or "none"), path


def restore(run_folder: Path, window: str, unit: str) -> list[str]:
    import ledger as ledger_script
    import pass_summary

    if window != "3":
        raise ReportError(
            f"window {window!r}: a lost report is restored for a package review or a manual part, "
            f"in window 3 alone"
        )
    ledger = run_folder / "ledger.md"
    planned = _plan_unit(run_folder / "read-plan.md", unit)
    history = unit_history(ledger, window, unit)
    if history["latest"] is None:
        raise ReportError(
            f"unit {unit}'s latest dispatch line has no verified line after it, so no check passed "
            f"the read; that read is read again, never restored"
        )
    read, verified = history["latest"]
    if verified["result"] != "ok":
        raise ReportError(
            f"unit {unit}'s latest verified line, ledger line {verified['line']}, reads "
            f"{verified['result']}; a read that failed its check is read again, never restored"
        )
    reports = run_folder / REPORTS_FOLDER
    own = pass_summary.unit_report(reports, unit, read, history["dispatches"])
    why = problems_of_file(own, planned["kind"])
    if not why:
        return [f"unit_report: the report of read {read} at {own} is whole; nothing restored"]
    state = "missing" if why == ["missing"] else why[0]
    if state.startswith("report ") or state.startswith("owed "):
        state = f"whole and disagreeing with itself: {state}"

    fields = pass_summary._read_verified(verified["text"].split(), f"{ledger} line {verified['line']}")["fields"]
    names, name_files = _names_of(run_folder, unit)
    trades, trades_path = _trades_of(run_folder, verified["pass"], unit)
    name = restored_name(unit, read)
    # The unit's own notes of that read, the runner's copies of the reader's lines among them, less
    # the note this script appends, so a second run writes the same file.
    notes = [
        note["text"] for note in history["reads"].get(read, {}).get("notes", [])
        if note["kind"] in ("anomaly", "grain", "door", "deviation")
        and f"report written from the record to {REPORTS_FOLDER}/{name}" not in note["clause"]
    ]
    body = [
        f"restored: {unit}, read {read}, written by the run's report script from the record and the "
        f"run folder; the reader's report {own} is {state}",
        "no line below says a page was read or a search was run",
        f"unit kind: {UNIT_KIND_SAID[planned['kind']]}"
        + (f", read after {planned['after']}" if planned["after"] else ""),
        f"package: {planned['name']}, trade {planned['trade']}, package id {planned['package']}",
        f"manual pages the read plan gave it: {planned['spans']}",
        f"what the run's check found, its verified line at ledger line {verified['line']}: "
        f"entries under the unit's prefix {fields['created']}, items as the check carried them "
        f"{fields['items']}, rows updated {fields['updated']}, Questions raised {fields['questions']}, "
        f"replies {fields['replied']}, writes sent {fields['sent']}, landed {fields['landed']}, "
        f"conflicts {fields['conflicts']}",
    ]
    if names:
        body.append(f"rows under the unit's prefix, off the names written from the record ({', '.join(name_files)}):")
        body.extend(names)
    else:
        body.append("rows under the unit's prefix: not restored, no names on file")
    if trades is None:
        body.append(f"items by trade: not restored, no trades on file at {trades_path}")
    else:
        body.append(f"items by trade, off {trades_path}: {trades}")
    body.append(f"notes on the ledger for read {read}:" if notes else f"notes on the ledger for read {read}: none")
    body.extend(notes)
    body.append(
        "not known: the pages opened, the searches run, the rows updated by subject, the Questions by "
        "id, the general notes cited or compared, the headings and the rows' order; the record does "
        "not show which read wrote an update, ran a search or opened a page"
    )
    path = reports / name
    _publish(path, "".join(f"{line}\n" for line in body).encode("utf-8"))

    note = (
        f"note 3 {planned['pass']} {unit} deviation {planned['name']} report written from the record "
        f"to {REPORTS_FOLDER}/{name}, read {read}"
    )
    # As the ledger holds it, so a second restore finds the note the first one appended.
    note = ledger_script.one_line(note).strip()
    out = [f"unit_report: wrote {path}"]
    if note in {item["text"] for item in history["reads"].get(read, {}).get("notes", [])}:
        out.append(f"unit_report: the ledger already carries: {note}")
        return out
    try:
        out.extend(ledger_script.append_lines(ledger, [note]))
    except ledger_script.LedgerError as e:
        raise ReportError(str(e)) from None
    return out


# --------------------------------------------------------------------------- #
# allowance, handoff, and the review's own checks
# --------------------------------------------------------------------------- #

# A package's second review is its review's unit id with this after it, planned by the window 3
# plan in a pass after the review's own.
SECOND_REVIEW_SUFFIX = "r-1"

# The allowance: how much judgment work one package review takes on, so its judgment ends under a
# ceiling of context and only its end work (headings, rows' order, report) runs past it. Fitted on
# the 2026-12-01 scope run test (plugin 0.202.0) for a review that carries the rules it applies in
# its own file and holds its rows by their names: a fixed 131k (its system prompt, tools, dispatch,
# its own built file and the fixed harvest), 0.09k a row held by its name with its notes index,
# 0.2k a definition code read, 2.5k a drawing search, 1.5k a drawing page, 0.26k a row read with
# its fields, and 4.4k an item a manual part left that the review takes (measured over the writes
# the largest package's parts left: a create 4.7k, a write onto a standing row 3.2k, a silence about
# 4k), with the end work about 15k and the fit good to about 15k either way. On that test no
# judgment work ran past 200k, and all the end work past it landed, so judgment is held to 200k on
# a package of more than 200 rows and to 170k on any other. Retune these off the next test.
ALLOWANCE_BASE_K = 131.0
ALLOWANCE_ROW_K = 0.09
ALLOWANCE_CODE_K = 0.2
ALLOWANCE_CEILING_K = 170.0
ALLOWANCE_LARGE_ROWS = 200
ALLOWANCE_CEILING_LARGE_K = 200.0
ALLOWANCE_SEARCH_K = 2.5
ALLOWANCE_PAGE_K = 1.5
ALLOWANCE_FIELDS_K = 0.26
ALLOWANCE_ITEM_K = 4.4
# From this many items handed, items take half the room.
ALLOWANCE_MANY_ITEMS = 20
# The share of the room each limit takes, and its floor, under ALLOWANCE_MANY_ITEMS items handed
# and from it: (searches, pages, rows with fields, items).
ALLOWANCE_SHARES = (0.45, 0.20, 0.15, 0.20)
ALLOWANCE_SHARES_MANY = (0.25, 0.10, 0.15, 0.50)
ALLOWANCE_FLOORS = (3, 2, 20, 1)
ALLOWANCE_FLOORS_MANY = (2, 0, 10, 2)
# The most of each a review takes; items are never more than handed.
ALLOWANCE_CAPS = (25, 15, 200)
# A review reads at most this many definition codes for each search its allowance gives with none.
ALLOWANCE_CODES_PER_SEARCH = 2
# Where the floors pass the ceiling, one is taken away at a time in this order, each to 0.
ALLOWANCE_CUT_ORDER = ("pages", "searches", "rows with fields", "items")
# The four limits the allowance sets, as a review names them on `bounds reached:` and `allowance:`.
ALLOWANCE_BOUNDS = ("drawing searches", "drawing pages", "rows with fields", "items")
# How a review names a requirement or a family it left when its allowance was reached, the work its
# second review takes, apart from what another limit left, which the second review does not take.
ALLOWANCE_LEFT = "the allowance was reached"
# The fewest terms a review's search list holds, where it harvested at least as many words.
TERMS_FLOOR = 20
# The steps of How you review that a review's allowance can leave to the second review: the
# harvest (3) through the search of the terms (8), and the pairs and the rows named for their
# heading (9) and the exclusions and the headings (10) on a first review.
LEFT_STEPS = range(3, 11)

_HARVESTED_COUNT_RE = {
    "rows": re.compile(r"\brows (\d+) of (\d+)\b"),
    "codes": re.compile(r"\bdefinition codes (\d+) of (\d+)\b"),
    "sections": re.compile(r"\bspec sections (\d+)"),
    "aliases": re.compile(r"\baliases (\d+)"),
    "items": re.compile(r"\bnotes items (\d+)"),
}
_ALLOWANCE_LINE_RE = re.compile(
    r"^drawing searches ([0-9]+), drawing pages ([0-9]+), rows with fields ([0-9]+), items ([0-9]+)$"
)
# A `left by the parts:` entry: `item <k>: <outcome>`, or several items with one outcome, `items
# <ranges>: <outcome>`, read as one entry for each item. Entries joined on one line by `; ` are split
# where the next opens that way.
_RANGES = r"[1-9][0-9]*(?:-[1-9][0-9]*)?(?:, [1-9][0-9]*(?:-[1-9][0-9]*)?)*"
_ITEM_OUTCOME_RE = re.compile(rf"^items? ({_RANGES}): (.+)$")
_JOINED_ITEM_RE = re.compile(rf"; (?=items? {_RANGES}(?: and {_RANGES})*: )")
# Item entries joined by ` | ` in place of `; `, and ` and ` between two of an entry's ranges.
_PIPE_JOINED_ITEM_RE = re.compile(rf" \| (?=items? {_RANGES}(?: and {_RANGES})*: )")
_AND_IN_ITEMS_RE = re.compile(r"^(items? [0-9][0-9, -]*?) and (?=[0-9])")
# Bound entries joined on one line by `; `, each after the first opening `<the read> <its limit>:`.
_JOINED_BOUND_RE = re.compile(r"; (?=[A-Za-z][A-Za-z -]* [0-9]+: )")
# A remark in brackets at the end of an outcome, of the `terms:` ranges or of the `left:` steps,
# which the check reads past: what it holds is never counted.
_TRAILING_ASIDE_RE = re.compile(r"\s*\((?:[^()]|\([^()]*\))*\)\s*\.?$")
# The outcomes that charge no item against the allowance: the review read and wrote nothing for it.
UNCHARGED_OUTCOMES = ("as the part left it", "handed to the second review, the allowance was reached", "gone")
_SEARCHES_LINE_RE = re.compile(r"^([0-9]+) run, ([0-9]+) returned nothing$")
_TERMS_LINE_RE = re.compile(r"^([0-9]+) listed, (?:searched before (.+?), )?searched (.+)$")
_BOUND_ENTRY_RE = re.compile(r"^(.+?) ([0-9]+): (.+)$")
_LEFT_LINE_RE = re.compile(r"^steps? ([0-9]+(?:, [0-9]+)*)$")
_ROLE_LINE_RE = re.compile(r"^(first|second, (?:none left|continue|whole))$")
_RANGE_RE = re.compile(r"^([1-9][0-9]*)(?:-([1-9][0-9]*))?$")
_REFUSED_SEARCH_RE = re.compile(r"^unsearched (.+), refused by the rate limit five times, run only$")
_REPAIR_CHECK_RE = re.compile(r"\b(?:headings|rows ordered)\b")
# A review's own checks of step 9 and step 10, whose failure a retry answers by reviewing its
# package, though its words may hold "headings": never a repair of the headings alone. A first
# review that wrote headings after a limit stopped it is answered the same way: a repair of the
# headings alone would write them again.
_NOT_REPAIR_CHECKS = ("rows named for their heading", "exclusions naming this package",
                      "headings written on a first review", "headings written by a first review")


_EPSILON = 1e-9


def allowance_ceiling(rows: int) -> float:
    return ALLOWANCE_CEILING_LARGE_K if rows > ALLOWANCE_LARGE_ROWS else ALLOWANCE_CEILING_K


def allowance_size(rows: int, codes: int, searches: int, pages: int, fields: int, items: int) -> float:
    """The context, in thousands of tokens, a review is fitted to stand at when its judgment ends."""
    return (ALLOWANCE_BASE_K + ALLOWANCE_ROW_K * rows + ALLOWANCE_CODE_K * codes + ALLOWANCE_SEARCH_K * searches
            + ALLOWANCE_PAGE_K * pages + ALLOWANCE_FIELDS_K * fields + ALLOWANCE_ITEM_K * items)


def _allowance_shares(rows: int, codes: int, items_handed: int) -> list[int]:
    """Steps 3 and 4: each share of the room at its cost, at least its floor and at most its cap,
    then the room left after rounding to items while one more fits and items remain, then to
    searches."""
    many = items_handed >= ALLOWANCE_MANY_ITEMS
    shares = ALLOWANCE_SHARES_MANY if many else ALLOWANCE_SHARES
    floors = ALLOWANCE_FLOORS_MANY if many else ALLOWANCE_FLOORS
    costs = (ALLOWANCE_SEARCH_K, ALLOWANCE_PAGE_K, ALLOWANCE_FIELDS_K, ALLOWANCE_ITEM_K)
    caps = (*ALLOWANCE_CAPS, items_handed)
    room = allowance_ceiling(rows) - (ALLOWANCE_BASE_K + ALLOWANCE_ROW_K * rows + ALLOWANCE_CODE_K * codes)
    got = []
    for share, cost, floor, cap in zip(shares, costs, floors, caps):
        part = int(room * share / cost + _EPSILON) if room > 0 else 0
        got.append(min(cap, max(floor, part)))
    left = room - sum(n * cost for n, cost in zip(got, costs))
    while got[3] < items_handed and left + _EPSILON >= ALLOWANCE_ITEM_K:
        got[3] += 1
        left -= ALLOWANCE_ITEM_K
    while got[0] < ALLOWANCE_CAPS[0] and left + _EPSILON >= ALLOWANCE_SEARCH_K:
        got[0] += 1
        left -= ALLOWANCE_SEARCH_K
    return got


def allowance(rows: int, codes_on_kinds: int, items_handed: int) -> tuple[int, int, int, int, int]:
    """
    What a review of a package of `rows` rows, `codes_on_kinds` definition codes on its kinds and
    `items_handed` items its manual parts left takes on: (definition codes, drawing searches, drawing
    pages, rows with fields, items).

    1. Take the searches the allowance gives with no codes (steps 3 and 4 below).
    2. The codes to read are the fewer of the codes on the kinds and ALLOWANCE_CODES_PER_SEARCH for
       each of those searches.
    3. Each share of the room left under the ceiling (200k past ALLOWANCE_LARGE_ROWS rows, 170k
       otherwise) at its cost, each at least its floor and at most its cap, items never more than
       handed.
    4. The room left after rounding goes to items while one more fits and items remain, then to
       searches.
    5. Where the size the limits are fitted to (`allowance_size`) is above the ceiling, take one
       away at a time in ALLOWANCE_CUT_ORDER, each to 0, until it fits; the codes stay. Where
       nothing fits, every limit is 0, the codes among them, and the review names its allowance
       reached at its start.
    """
    if rows < 0 or codes_on_kinds < 0 or items_handed < 0:
        raise ReportError("--rows, --codes and --items are counts, 0 or more")
    searches_alone = _allowance_shares(rows, 0, items_handed)[0]
    codes = min(codes_on_kinds, ALLOWANCE_CODES_PER_SEARCH * searches_alone)
    searches, pages, fields, items = _allowance_shares(rows, codes, items_handed)
    ceiling = allowance_ceiling(rows)
    limits = {"searches": searches, "pages": pages, "rows with fields": fields, "items": items}

    def size() -> float:
        return allowance_size(rows, codes, limits["searches"], limits["pages"], limits["rows with fields"],
                              limits["items"])

    for name in ALLOWANCE_CUT_ORDER:
        while size() > ceiling + _EPSILON and limits[name] > 0:
            limits[name] -= 1
    if size() > ceiling + _EPSILON:
        return 0, 0, 0, 0, 0
    return codes, limits["searches"], limits["pages"], limits["rows with fields"], limits["items"]


def is_second_review(unit: str) -> bool:
    return unit.endswith(SECOND_REVIEW_SUFFIX) and len(unit) > len(SECOND_REVIEW_SUFFIX)


def review_id_of(unit: str) -> str:
    """The package's first review unit id: the unit's own, less `r-1` on a second review."""
    return unit[: -len(SECOND_REVIEW_SUFFIX)] if is_second_review(unit) else unit


def terms_path(run_folder: Path, unit: str) -> Path:
    return run_folder / REPORTS_FOLDER / f"{review_id_of(unit)}-terms.txt"


def term_count(path: Path) -> int | None:
    try:
        return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    except (OSError, UnicodeDecodeError):
        return None


def parse_ranges(text: str) -> set[int] | None:
    """The line numbers `1-8, 10` names, an empty set for `none`, or None where it is in no such shape."""
    text = text.strip()
    if text.lower() == "none":
        return set()
    out: set[int] = set()
    for part in text.split(","):
        match = _RANGE_RE.match(part.strip())
        if match is None:
            return None
        first = int(match.group(1))
        last = int(match.group(2) or first)
        if last < first:
            return None
        out.update(range(first, last + 1))
    return out


def ranges_text(numbers: set[int]) -> str:
    """The line numbers as ranges, `1-8, 10`, or `none`."""
    out: list[list[int]] = []
    for number in sorted(numbers):
        if out and out[-1][1] == number - 1:
            out[-1][1] = number
        else:
            out.append([number, number])
    return ", ".join(f"{a}" if a == b else f"{a}-{b}" for a, b in out) or "none"


def _one(found: dict[str, list[str]], label: str) -> str:
    return " ".join(line.strip() for line in found.get(label, [])).strip()


def _entries(found: dict[str, list[str]], label: str) -> list[str]:
    if _is_none(found.get(label, [])):
        return []
    return [" ".join(entry.split()) for entry in _report_items(found[label])]


def harvested_counts(found: dict[str, list[str]]) -> dict[str, int] | None:
    """
    The `harvested:` line's counts: `rows` read and `matched`, `codes` read and `codes on kinds`,
    `sections`, `aliases` and `items` handed, or None where any is missing.
    """
    line = _one(found, "harvested")
    counts: dict[str, int] = {}
    for name, pattern in _HARVESTED_COUNT_RE.items():
        match = pattern.search(line)
        if match is None:
            return None
        counts[name] = int(match.group(1))
        if name == "rows":
            counts["matched"] = int(match.group(2))
        if name == "codes":
            counts["codes on kinds"] = int(match.group(2))
    return counts


def without_aside(text: str) -> str:
    return _TRAILING_ASIDE_RE.sub("", text.strip())


def left_steps(found: dict[str, list[str]]) -> list[int] | None:
    """The steps `left:` names as `steps <n>, <n>`, a remark in brackets after them read past, or None."""
    match = _LEFT_LINE_RE.match(without_aside(_one(found, "left")))
    return [int(n) for n in match.group(1).split(", ")] if match else None


def terms_line(found: dict[str, list[str]]) -> tuple[int, set[int] | None, set[int] | None] | None:
    """
    `terms:` as its count listed, the lines searched before and the lines searched; None where the
    line is in no such shape, and a set None where its ranges are not line numbers. A remark after
    the ranges is not read past: it can say a term in them was not searched through.
    """
    match = _TERMS_LINE_RE.match(_one(found, "terms"))
    if match is None:
        return None
    before = parse_ranges(match.group(2)) if match.group(2) else set()
    return int(match.group(1)), before, parse_ranges(match.group(3))


def split_outside_brackets(text: str, pattern: re.Pattern) -> list[str]:
    """`text` split at each match of `pattern` that sits outside every bracket."""
    parts, start, depth, at = [], 0, 0, 0
    breaks = {m.start(): m.end() for m in pattern.finditer(text)}
    while at < len(text):
        if depth == 0 and breaks.get(at, at) > at:
            parts.append(text[start:at])
            start = at = breaks[at]
            continue
        depth += {"(": 1, ")": -1}.get(text[at], 0)
        depth = max(depth, 0)
        at += 1
    parts.append(text[start:])
    return parts


def _ranges_within(text: str) -> bool:
    """Whether each range of `text` spans at most MAX_RANGE numbers, read before any is expanded."""
    return all(int(b) - int(a) < MAX_RANGE for a, b in re.findall(r"([0-9]+)-([0-9]+)", text))


def bound_entries(found: dict[str, list[str]]) -> list[str]:
    """The `bounds reached:` entries, those joined on one line by `; ` outside a bracket split."""
    return [part.strip() for entry in _entries(found, "bounds reached")
            for part in split_outside_brackets(entry, _JOINED_BOUND_RE) if part.strip()]


def item_outcomes(found: dict[str, list[str]]) -> list[tuple[int, str]]:
    """
    The `left by the parts:` entries as `(k, outcome)`, in order: `item <k>: <outcome>`, and
    `items <ranges>: <outcome>` once for each item its ranges name, at most MAX_RANGE of them.
    Entries are split only outside a bracket, so a remark never answers an item.
    """
    out = []
    for line in _entries(found, "left by the parts"):
        line = "".join(f"; {part}" if n else part
                       for n, part in enumerate(split_outside_brackets(line.strip("`"), _PIPE_JOINED_ITEM_RE)))
        for entry in split_outside_brackets(line, _JOINED_ITEM_RE):
            entry = entry.strip()
            while (joined := _AND_IN_ITEMS_RE.sub(r"\1, ", entry, count=1)) != entry:
                entry = joined
            match = _ITEM_OUTCOME_RE.match(entry)
            if match is None or not _ranges_within(match.group(1)):
                continue
            numbers = parse_ranges(match.group(1))
            if numbers and len(numbers) <= MAX_RANGE:
                out.extend((number, match.group(2).strip()) for number in sorted(numbers))
    return out


def is_charged(outcome: str) -> bool:
    return not outcome.startswith(UNCHARGED_OUTCOMES)


def charged_items(found: dict[str, list[str]]) -> int:
    """The items the review read or wrote for, the count its items allowance holds."""
    return sum(1 for _k, outcome in item_outcomes(found) if is_charged(outcome))


def allowance_bounds(found: dict[str, list[str]]) -> dict[str, int]:
    """Each allowance limit the review names on `bounds reached:`, with the number it names."""
    out: dict[str, int] = {}
    for entry in bound_entries(found):
        match = _BOUND_ENTRY_RE.match(entry)
        if match and match.group(1).strip().lower() in ALLOWANCE_BOUNDS:
            out[match.group(1).strip().lower()] = int(match.group(2))
    return out


def refused_searches(found: dict[str, list[str]]) -> int:
    """The `anomalies:` entries naming a search the rate limit refused five times, which count
    against the allowance and are left off `searches:`."""
    return sum(1 for entry in _entries(found, "anomalies") if _REFUSED_SEARCH_RE.match(entry))


def drawing_pages_opened(found: dict[str, list[str]]) -> int:
    """The `pages opened:` entries that name a drawing page, a manual page (`section <code>`) left out."""
    return sum(1 for entry in _entries(found, "pages opened") if not entry.lower().startswith("section "))


def handoff(run_folder: Path, unit: str) -> dict:
    """
    What a package's second review takes from its first, off the ledger and the first review's
    report on file. `mode` is `none left` where the first review's latest read verified ok and its
    `left:` reads none, `continue` where it verified ok and names steps left, and `whole` where it
    did not verify ok, or its report on file is not whole or was written from the record. Where the
    latest read repaired only the headings or the rows' order, its `left:`, `terms:`, `left by the
    parts:` and carried lines are read off the read the repair started from (`repair_start`), and
    where the ledger cannot show that read, `mode` is `whole`. On
    `continue` it carries the first review's `left:` steps, its search list's size and the lines it
    searched, and the entries of its report each left step takes; on `whole`, the work the first
    review's reads still owed, as an owed file names it. `items` is the numbers of the items the
    first review handed on, by the allowance or a silence item whose section's searches were
    spent, where it named its items by number off a saved list; otherwise None, and its `left by
    the parts:` entries the allowance left are carried as their text.
    """
    import pass_summary

    if not is_second_review(unit):
        raise ReportError(f"unit {unit} is no second review; a second review's id ends {SECOND_REVIEW_SUFFIX}")
    first = review_id_of(unit)
    history = unit_history(run_folder / "ledger.md", "3", first)
    out: dict = {"first": first, "mode": "whole", "why": "", "left": [], "terms": None,
                 "searched": set(), "carry": {}, "owed": [], "items": None}
    latest = history["latest"]
    if latest is None or latest[1]["result"] != "ok" or latest[0] != history["dispatches"]:
        out["why"] = (f"the first review {first} has no read that verified ok" if history["dispatches"]
                      else f"the first review {first} was never dispatched")
        owed = owed_lines(history, first, history["dispatches"] + 1, [])
        handed = [line for line in owed if not line.startswith(("owed: ", "held: ")) and line != "none"]
        out["owed"] = still_owed(run_folder, unit, handed)
        return out
    # A read that repaired only the headings or the rows' order reports everything else as none:
    # what the first review left and handed on is read off the read that repair started from.
    read = repair_start(history, first)
    if read is None:
        out["why"] = (f"the first review's read {latest[0]} repaired its headings or rows' order, and the ledger "
                      f"does not show the read it repaired")
        return out
    path = pass_summary.unit_report(run_folder / REPORTS_FOLDER, first, read, history["dispatches"])
    try:
        text = report_text(path.read_bytes())
    except OSError:
        text = None
    if text is None or text.startswith("restored: "):
        out["why"] = f"the first review's report of read {read} is not on file whole"
        return out
    broken, _mismatches = problems(text, "review")
    if broken:
        out["why"] = f"the first review's report of read {read} is {broken[0]}"
        return out
    found = _sections(chosen_text(text, ("review",)), REVIEW_LABELS)
    if any(label not in found for label in REVIEW_LEFT_LABELS):
        out["why"] = f"the first review's report of read {read} was written before reviews named what they left"
        return out
    if _is_none(found.get("left", [])):
        out["mode"] = "none left"
        return out
    steps = left_steps(found)
    terms = terms_line(found)
    if steps is None or terms is None or terms[1] is None or terms[2] is None:
        out["why"] = "the first review's `left:` or `terms:` line is in no shape this script reads"
        return out
    out["mode"] = "continue"
    out["left"] = steps
    out["terms"] = terms[0]
    out["searched"] = terms[2] | terms[1]
    # A first review written with the saved list hands its items by number; one written before it
    # hands its `left by the parts:` entries as their text.
    saved = load_items(items_path(run_folder, first))
    numbered = saved is not None and bool(item_outcomes(found))
    out["items"] = carried_items(found, saved[1]) if numbered else None
    carry = {
        "left by the parts": [] if numbered else [e for e in _entries(found, "left by the parts") if ALLOWANCE_LEFT in e],
        "not written": [e for e in _entries(found, "not written") if ALLOWANCE_LEFT in e],
        "sections not checked": [e for e in _entries(found, "sections not checked") if "searches spent" in e],
        "families not checked": [e for e in _entries(found, "families not checked") if ALLOWANCE_LEFT in e],
        "compared": [e for e in _entries(found, "compared") if "not reached" in e],
    }
    out["carry"] = {label: entries for label, entries in carry.items() if entries}
    return out


def still_owed(run_folder: Path, unit: str, handed: list[str]) -> list[str]:
    """
    Of the checks a whole second review takes from its first review, those its next read still owes:
    every one on its first read, and on a retry each one its last checked read did not name on its
    own `owed:` line or named and failed that read's check on, and all of them where that read's
    report is not on file whole.
    """
    import pass_summary

    history = unit_history(run_folder / "ledger.md", "3", unit)
    checked = [j for j, read in history["reads"].items() if (read or {}).get("verified")]
    if not checked:
        return handed
    last = max(checked)
    path = pass_summary.unit_report(run_folder / REPORTS_FOLDER, unit, last, history["dispatches"])
    try:
        text = report_text(path.read_bytes())
    except OSError:
        text = None
    if text is None or text.startswith("restored: ") or problems(text, "review")[0]:
        return handed
    found = _sections(chosen_text(text, ("review",)), REVIEW_LABELS)
    answered = [] if _is_none(found.get("owed", [])) else [
        _flat(_LIST_MARKER_RE.sub("", line, count=1)) for line in found["owed"]]
    failed = "\n".join(note["clause"] for note in history["reads"][last]["notes"] if note["kind"] == "deviation")
    return [line for line in handed
            if line[:120] in failed or not any(a == line or a.startswith(f"{line} |") for a in answered)]


def handoff_lines(state: dict) -> list[str]:
    lines = [f"first review: {state['first']}", f"mode: {state['mode']}"]
    if state["mode"] == "whole":
        lines.append(f"why: {state['why']}")
        lines.append("owed by the first review's reads:" if state["owed"] else "owed by the first review's reads: none")
        lines.extend(state["owed"])
    if state["mode"] == "continue":
        total = state["terms"]
        lines.append(f"left: steps {', '.join(str(n) for n in state['left'])}")
        lines.append(f"terms: {total} listed, searched before {ranges_text(state['searched'])}")
        lines.append(f"terms not searched: {ranges_text(set(range(1, total + 1)) - state['searched'])}")
        if state.get("items") is not None:
            lines.append(f"items to take: {ranges_text(set(state['items']))}")
        for label, entries in state["carry"].items():
            lines.append(f"{label} from the first review:")
            lines.extend(entries)
    return lines


# --------------------------------------------------------------------------- #
# The items the manual parts handed on, and what a review owes each
# --------------------------------------------------------------------------- #

# A package's saved list of items, written by `manual_notes.py`: one JSON object a line, each part's
# `{"part", "read", "latest"}` and then each item's `{"number", "kind", "shape", "part", "read",
# "span", "text", "not_written", "gone"}`; `kind` is `left` or `silence`, and `shape` one of
# LEFT_SHAPES, LEFT_OUTSIDE, or `silence`.
ITEMS_SUFFIX = "-items.txt"
ITEM_SILENCE = "silence"
# The order a review takes items in, the charged set held to it: retires and splits, items outside
# the five shapes, items for no row, items on an open Question. An item for a row because no room is
# never taken, and a silence item is outside the order: How you review step 6 takes it.
ITEM_ORDER = {"retire for": 1, "split into": 1, LEFT_OUTSIDE: 2, "no row": 3, "open Question": 4}
ITEM_AS_LEFT_SHAPES = ("no room", "no row", "open Question")
_ITEM_SUBJECT = r"scopeItem:[^\s,;()]+"
# Each outcome a review names an item with, and whether it charges the item.
ITEM_OUTCOMES: tuple[tuple[str, re.Pattern, bool], ...] = (
    ("written", re.compile(rf"^written ({_ITEM_SUBJECT})\.?$"), True),
    ("already written", re.compile(rf"^already written ({_ITEM_SUBJECT}), section (\S+) p([0-9]+) of (\S+?)\.?$"), True),
    ("retired", re.compile(r"^retired, on anomalies$"), True),
    ("already retired", re.compile(rf"^already retired ({_ITEM_SUBJECT})\.?$"), True),
    ("kept", re.compile(r"^kept, .+$"), True),
    ("combined", re.compile(r"^combined, on anomalies$"), True),
    ("on grain questions", re.compile(r"^on grain questions$"), True),
    ("on door-owned suggestions", re.compile(r"^on door-owned suggestions$"), True),
    # A silence item's outcome may name its own section after it, which `left_items_findings` holds.
    ("on silent sections", re.compile(r"^on silent sections(?: (\S+))?$"), True),
    ("on sections not checked", re.compile(r"^on sections not checked(?: (\S+))?$"), True),
    ("not written after looking", re.compile(r"^not written after looking, .+$"), True),
    ("as the part left it", re.compile(r"^as the part left it$"), False),
    ("handed", re.compile(rf"^handed to the second review, {re.escape(ALLOWANCE_LEFT)}$"), False),
    ("gone", re.compile(r"^gone$"), False),
)
ITEM_WRITTEN_LISTS = ("created subjects", "updated subjects", "manual updates", "field updates")
# The outcomes only a `retire for` or `split into` item takes.
ITEM_RESHAPED_OUTCOMES = ("kept", "combined", "on grain questions", "on door-owned suggestions")
_LEFT_RESHAPED_SHAPES = ("retire for", "split into")
# The words of an `anomalies:` entry naming two rows carrying the same work, as mandate 5 writes it.
_SAME_WORK_ENTRY = " same work: "


def items_path(run_folder: Path, unit: str) -> Path:
    """A package's saved list of items, under its first review's id."""
    return run_folder / REPORTS_FOLDER / f"{review_id_of(unit)}{ITEMS_SUFFIX}"


def load_items(path: Path) -> tuple[dict[str, dict], list[dict]] | None:
    """A saved list's parts and items, or None where it is not on file or cannot be read."""
    import json

    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    parts: dict[str, dict] = {}
    items: list[dict] = []
    try:
        for line in lines:
            if not line.strip():
                continue
            row = json.loads(line)
            if "number" in row:
                items.append(row)
            else:
                parts[row["part"]] = row
    except (ValueError, KeyError, TypeError):
        return None
    return parts, items


def item_outcome(outcome: str) -> tuple[str, re.Match, bool] | None:
    """The outcome's name, its match and whether it charges the item, or None for one outside the list."""
    for name, pattern, charged in ITEM_OUTCOMES:
        match = pattern.match(without_aside(outcome.strip().rstrip(";")))
        if match:
            return name, match, charged
    return None


def item_section(item: dict) -> str:
    words = item["span"].split()
    return words[0] if words else ""


def carried_items(found: dict[str, list[str]], listed: list[dict]) -> list[int]:
    """
    The items a first review hands its second review: each it named `handed to the second review,
    the allowance was reached`, and each it named `on sections not checked` whose section's entry
    there reads `searches spent`.
    """
    by_number = {item["number"]: item for item in listed}
    spent = {entry.split()[0] for entry in _entries(found, "sections not checked")
             if entry.split() and "searches spent" in entry}
    out = []
    for number, outcome in item_outcomes(found):
        named = item_outcome(outcome)
        if named is None or number not in by_number:
            continue
        if named[0] == "handed" or (named[0] == "on sections not checked" and item_section(by_number[number]) in spent):
            out.append(number)
    return sorted(set(out))


def left_items_findings(found: dict[str, list[str]], run_folder: Path, unit: str, state: dict | None,
                        limits: dict[str, int]) -> list[str]:
    """
    A review's `left by the parts:` held to the package's saved list of items, each a `left by the
    parts <value>` mismatch: the list missing, whatever the items it holds, on every read this is
    called for, a read that harvested; an item the review owes not named, one named twice, one past
    the list; an outcome outside the list; a `written` subject on none of its four lines; `gone` on
    an item the list does not mark gone; `as the part left it` on an item of another shape than no
    room, no row or open Question; an item for a row because no room with a charged outcome other
    than `not written after looking`; `kept`, `combined`, `on grain questions` or `on door-owned
    suggestions` on an item of another shape than retire for or split into; `on grain questions`
    or `on door-owned suggestions` where that line reads none, `combined` or `retired` where
    `anomalies:` holds no `same work` entry, and `not written after looking` where `not written:`
    reads none; a silence item named on `silent sections` or `sections not checked` whose section
    that line does not name; `handed` with no allowance limit named; and an item later in the order
    charged while an earlier one is handed. On a second review in mode continue, the items it owes
    are those its first review carried that are still live, and it names no other; where its first
    review handed its items on as their text, written before items carried numbers, it owes none by
    number, and each `item <k>:` it names is still held to the list. Charged items past the items
    limit are `review_mismatches`' own.

    What it cannot see: that the entry an outcome's line holds is the one for that item (a grain
    question, a door-owned suggestion, a `same work` pair or a `not written:` entry of another row
    passes), and that a no room item's row has no room.
    """
    label = "left by the parts"
    named = item_outcomes(found)
    path = items_path(run_folder, unit)
    saved = load_items(path)
    if saved is None:
        return [f"{label} no saved list of items at {REPORTS_FOLDER}/{path.name}"]
    _parts, listed = saved
    by_number = {item["number"]: item for item in listed}
    # A first review written before items carried numbers hands its items on as their text, which
    # its second review answers in that shape: the second review owes no item by number.
    continuing = state is not None and state["mode"] == "continue" and state.get("items") is not None
    as_text = state is not None and state["mode"] == "continue" and state.get("items") is None
    owed = (set() if as_text else {n for n in state["items"] if n in by_number} if continuing else set(by_number))
    out: list[str] = []
    seen: dict[int, int] = {}
    for number, _outcome in named:
        seen[number] = seen.get(number, 0) + 1
    for number in sorted(owed):
        if number not in seen and not by_number[number].get("gone"):
            out.append(f"{label} item {number} not named")
    for number, times in sorted(seen.items()):
        if times > 1:
            out.append(f"{label} item {number} named {times} times")
        if number not in by_number:
            out.append(f"{label} item {number} past the list of {len(by_number)}")
        elif continuing and number not in owed:
            out.append(f"{label} item {number} is not one the first review handed on")
    written_on = set().union(*(listed_rows(found, name) for name in ITEM_WRITTEN_LISTS))
    silent = {entry.split()[0] for entry in _entries(found, "silent sections") if entry.split()}
    unchecked = {entry.split()[0] for entry in _entries(found, "sections not checked") if entry.split()}
    # The line each outcome puts the item on, which has to hold an entry for it.
    same_work = any(_SAME_WORK_ENTRY in entry for entry in _entries(found, "anomalies"))
    on_line = {"on grain questions": ("grain questions", bool(_entries(found, "grain questions"))),
               "on door-owned suggestions": ("door-owned suggestions", bool(_entries(found, "door-owned suggestions"))),
               "combined": ("anomalies", same_work), "retired": ("anomalies", same_work),
               "not written after looking": ("not written", bool(_entries(found, "not written")))}
    handed_ranks: list[int] = []
    charged_ranks: list[tuple[int, int]] = []
    for number, outcome in named:
        item = by_number.get(number)
        if item is None:
            continue
        said = item_outcome(outcome)
        if said is None:
            out.append(f"{label} item {number}: {outcome[:80]} is no outcome the reviewer's definition lists")
            continue
        name, match, charged = said
        shape = item.get("shape", LEFT_OUTSIDE)
        if name == "written" and match.group(1).rstrip(".") not in written_on:
            out.append(f"{label} item {number} written {match.group(1)}, on none of `created subjects:`, `updated "
                       f"subjects:`, `manual updates:` or `field updates:`")
        if name == "gone" and not item.get("gone"):
            out.append(f"{label} item {number} named gone, and the list holds it")
        if name == "as the part left it" and shape not in ITEM_AS_LEFT_SHAPES:
            out.append(f"{label} item {number} named as the part left it, and its shape is {shape}")
        if shape == "no room" and charged and name != "not written after looking":
            out.append(f"{label} item {number} for a row because no room named {name}")
        if name in ITEM_RESHAPED_OUTCOMES and shape not in _LEFT_RESHAPED_SHAPES:
            out.append(f"{label} item {number} named {name}, an outcome of a retire or split item, and its shape is {shape}")
        if name in on_line and not on_line[name][1]:
            where = on_line[name][0]
            out.append(f"{label} item {number} named {name}, and `{where}:` holds "
                       + ("no `same work` entry" if where == "anomalies" else "no entry"))
        if name in ("on silent sections", "on sections not checked") and match.group(1) not in (None, item_section(item)):
            out.append(f"{label} item {number} {name} {match.group(1)}, which is not the item's own section "
                       f"{item_section(item)}")
        if item.get("kind") == ITEM_SILENCE and name in ("on silent sections", "on sections not checked"):
            line = silent if name == "on silent sections" else unchecked
            if item_section(item) not in line:
                out.append(f"{label} item {number} {name}, and that line does not name section {item_section(item)}")
        if name == "handed":
            if not limits:
                out.append(f"{label} item {number} handed to the second review with no allowance limit named")
            if shape in ITEM_ORDER:
                handed_ranks.append(ITEM_ORDER[shape])
        elif charged and shape in ITEM_ORDER:
            charged_ranks.append((ITEM_ORDER[shape], number))
    if handed_ranks:
        first = min(handed_ranks)
        for rank, number in charged_ranks:
            if rank > first:
                out.append(f"{label} item {number} taken while an item earlier in the order was handed on")
    return out


_ROWS_MATCHED_RE = re.compile(r"\brows ([0-9]+) of ([0-9]+)\b")
# A review's `headings read with fields:` entries: a heading it read with its fields, `<heading> |
# <n> rows | <the rows under it it created or whose name, description or note it wrote, or none>`,
# and a heading too large for what its allowance had left, `heading <h> | <n> rows | not read, <k>
# rows with fields left`.
_FIELDS_READ_RE = re.compile(r"^(?P<heading>.+?) \| (?P<rows>[0-9]+) rows? \| (?P<named>.+)$")
_FIELDS_NOT_READ_RE = re.compile(
    r"^(?:heading )?(?P<heading>.+?) \| (?P<rows>[0-9]+) rows? \| not read, (?P<left>[0-9]+) rows with fields left$"
)
# The fields whose write rests on the row's heading read with its fields.
FIELDS_HELD_PREDICATES = ("name", "description", "notesInternal")
FIELDS_SHAPE = ("`<heading> | <n> rows | <rows, or none>` or `heading <h> | <n> rows | not read, <k> rows with "
                "fields left`")


def rows_matched_findings(found: dict[str, list[str]]) -> list[str]:
    """`harvested: rows <read> of <matched>`: the rows a review read add up to the rows on its package."""
    match = _ROWS_MATCHED_RE.search(_one(found, "harvested"))
    if match is None:
        return ["harvested the `harvested:` line does not give `rows <read> of <matched>`"]
    read, matched = int(match.group(1)), int(match.group(2))
    if read != matched:
        return [f"harvested rows {read} of {matched}: the rows read do not add up to the rows on the package"]
    return []


def fields_entries(found: dict[str, list[str]]) -> tuple[list[dict], list[str]]:
    """The `headings read with fields:` entries, in order, and those in neither shape."""
    entries: list[dict] = []
    bad: list[str] = []
    for entry in _entries(found, "headings read with fields"):
        stop = _FIELDS_NOT_READ_RE.match(entry)
        if stop:
            entries.append({"heading": stop.group("heading"), "rows": int(stop.group("rows")), "read": False,
                            "left": int(stop.group("left")), "subjects": []})
            continue
        read = _FIELDS_READ_RE.match(entry)
        named = read.group("named").strip() if read else ""
        subjects = _distinct(_SUBJECT_RE, [named]) if read else []
        if read is None or "not read" in named or (named.lower() != "none" and not subjects):
            bad.append(entry)
            continue
        entries.append({"heading": read.group("heading"), "rows": int(read.group("rows")), "read": True,
                        "left": None, "subjects": [s.rstrip(".") for s in subjects]})
    return entries, bad


def fields_findings(found: dict[str, list[str]], rows_limit: int | None) -> tuple[list[str], int, bool]:
    """
    A review's rows read with their fields, `fields <value>` each, with the rows read and whether a
    heading too large for what was left stopped it. Refused: a subject on `created subjects:`, and a
    row a `field updates:` line opens with before one of FIELDS_HELD_PREDICATES, that is not on
    `rows on other packages:` and that no entry names; rows past `rows_limit` (none where it is None); a
    `not read` entry whose `<n>` is not above its `<k>`, or whose `<k>` is not the limit less the
    rows named before it; a heading read with its fields named after a `not read` entry, which
    stopped the review; and an entry in neither shape. A retired row is neither required nor
    refused. It ties each row created or rewritten on this package's trades to a heading the review
    says it read; it cannot show the read came before the write.
    """
    out: list[str] = []
    entries, bad = fields_entries(found)
    out += [f"fields entry {entry[:120]!r} is not {FIELDS_SHAPE}" for entry in bad]
    other = listed_rows(found, "rows on other packages")
    named = {subject for entry in entries for subject in entry["subjects"]}
    created, _left = subject_ranges(found.get("created subjects", []))
    for subject in created:
        if subject not in other and subject not in named:
            out.append(f"fields {subject} created under no heading the review read with its fields")
    written = set()
    for line in [] if _is_none(found.get("field updates", [])) else found["field updates"]:
        words = _LIST_MARKER_RE.sub("", line, count=1).split()
        predicate = predicate_of(words[1:]) if len(words) > 1 else None
        if predicate in FIELDS_HELD_PREDICATES:
            written.add((words[0].rstrip("."), predicate))
    for subject, predicate in sorted(written):
        if subject not in other and subject not in named:
            out.append(f"fields {subject} {predicate} written under no heading the review read with its fields")
    used = 0
    stopped = None
    for entry in entries:
        if entry["read"]:
            used += entry["rows"]
            # A heading too large for what was left stops the review: no heading is read after it.
            if stopped is not None:
                out.append(f"fields heading {entry['heading']} read with its fields after heading {stopped} was not "
                           f"read for the rows with fields left, which stopped the review")
            continue
        stopped = entry["heading"]
        if entry["rows"] <= entry["left"]:
            out.append(f"fields heading {entry['heading']} of {entry['rows']} rows not read with {entry['left']} "
                       f"rows with fields left, which it fits in")
        if rows_limit is not None and entry["left"] != rows_limit - used:
            out.append(f"fields heading {entry['heading']} not read with {entry['left']} rows with fields left, where "
                       f"{rows_limit - used} were left of {rows_limit}")
    if rows_limit is not None and used > rows_limit:
        out.append(f"fields {used} rows read with their fields, past an allowance of {rows_limit}")
    return out, used, stopped is not None


# The rows named for their heading: `names_scan.py headings` writes the candidates it printed to
# `reports/<unit id>-heading-rows.txt`, `headings given: <n>` and then one `candidate <k>: <subject>
# | <name> | <why>` a line, or `none`; the review answers each on `rows named for their heading:`
# as `candidate <k>: <outcome>`.
HEADING_ROWS_LABEL = "rows named for their heading"
HEADING_ROWS_SUFFIX = "-heading-rows.txt"
# The step of How you review that runs the script, which a first review stopped at its allowance
# leaves to its second review.
HEADING_ROWS_STEP = 9
_HEADINGS_GIVEN_RE = re.compile(r"^headings given: ([0-9]+)$")
_HEADING_CANDIDATE_RE = re.compile(r"^candidate ([1-9][0-9]*): (\S+) \| (.+) \| (.+)$")
# `candidate <k>: <outcome>`, or `candidates <a>-<b>: <outcome>`, one answer for each candidate in it.
_CANDIDATE_OUTCOME_RE = re.compile(r"^candidates? ([1-9][0-9]*)(?:-([1-9][0-9]*))?: (.+)$")
HEADING_ROW_OUTCOMES: tuple[tuple[str, re.Pattern], ...] = (
    ("not on this package", re.compile(r"^not on this package$")),
    ("not named so now", re.compile(r"^not named so now$")),
    ("kept", re.compile(r"^kept, (?:a kind|a group|a family|a system|the one row of a one-product package)$")),
    ("combined", re.compile(r"^combined, on anomalies$")),
    ("retired", re.compile(r"^retired, on anomalies$")),
    ("on grain questions", re.compile(r"^on grain questions$")),
    ("not judged", re.compile(rf"^not judged, {re.escape(ALLOWANCE_LEFT)}$")),
)


def heading_rows_path(run_folder: Path, unit: str) -> Path:
    return run_folder / REPORTS_FOLDER / f"{unit}{HEADING_ROWS_SUFFIX}"


def load_heading_rows(path: Path) -> tuple[int, dict[int, str]] | None:
    """The saved list's `headings given:` count and each candidate's line by its number, or None
    where it is not on file or is in no shape the script writes."""
    try:
        lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except (OSError, UnicodeDecodeError):
        return None
    given = _HEADINGS_GIVEN_RE.match(lines[0]) if lines else None
    if given is None:
        return None
    candidates: dict[int, str] = {}
    for line in lines[1:]:
        if line == "none":
            continue
        match = _HEADING_CANDIDATE_RE.match(line)
        if match is None:
            return None
        candidates[int(match.group(1))] = line
    return int(given.group(1)), candidates


def heading_rows_findings(found: dict[str, list[str]], run_folder: Path, unit: str, ran: bool,
                          limits: dict[str, int]) -> list[str]:
    """
    A review's `rows named for their heading:` held to the list `names_scan.py headings` saved for
    it, each a `rows named for their heading <value>` mismatch. Refused: no list on a read that ran
    step 9 (`ran`); `headings given: 0` where the review harvested rows; a candidate not answered,
    answered twice or past the list; an entry in no shape, or an outcome outside the list;
    `on grain questions` where that line reads none; `retired` or `combined` with no `same work`
    entry on `anomalies:`; and `not judged` with no allowance limit named. Its claim is that every
    candidate the script printed was answered, not that every row named for its heading was found:
    names are the names rows were created with.
    """
    label = HEADING_ROWS_LABEL
    path = heading_rows_path(run_folder, unit)
    saved = load_heading_rows(path)
    entries = _entries(found, label)
    out: list[str] = []
    # A read that left step 9 and answers no candidate is not held to a list an earlier read saved.
    if saved is None or (not ran and not entries):
        if saved is None and (ran or entries):
            out.append(f"{label} no list from the heading scan at {REPORTS_FOLDER}/{path.name}")
        return out
    given, candidates = saved
    counts = harvested_counts(found)
    if given == 0 and counts is not None and counts["rows"] > 0:
        out.append(f"{label} headings given 0, where {counts['rows']} rows were harvested")
    seen: dict[int, int] = {}
    anomalies = " ".join(_entries(found, "anomalies"))
    for entry in entries:
        match = _CANDIDATE_OUTCOME_RE.match(entry.strip("`"))
        last = int(match.group(2) or match.group(1)) if match else 0
        if match is None or last < int(match.group(1)) or last - int(match.group(1)) >= MAX_RANGE:
            out.append(f"{label} entry {entry[:120]!r} is not `candidate <k>: <outcome>`")
            continue
        outcome = without_aside(match.group(3).strip().rstrip(";").strip())
        for number in range(int(match.group(1)), last + 1):
            seen[number] = seen.get(number, 0) + 1
            if number not in candidates:
                out.append(f"{label} candidate {number} past the list of {len(candidates)}")
                continue
            name = next((n for n, pattern in HEADING_ROW_OUTCOMES if pattern.match(outcome)), None)
            if name is None:
                out.append(f"{label} candidate {number}: {outcome[:80]} is no outcome the reviewer's definition lists")
            elif name == "on grain questions" and _is_none(found.get("grain questions", [])):
                out.append(f"{label} candidate {number} on grain questions, and that line reads none")
            elif name in ("retired", "combined") and "same work" not in anomalies:
                out.append(f"{label} candidate {number} {name}, and no `same work` entry is on anomalies")
            elif name == "not judged" and not [limit for limit in limits if limit != "items"]:
                # The items limit stops step 5 alone, never a candidate's judgment.
                out.append(f"{label} candidate {number} not judged with no allowance limit named")
    for number in sorted(candidates):
        if number not in seen:
            out.append(f"{label} candidate {number} not answered")
    for number, times in sorted(seen.items()):
        if times > 1:
            out.append(f"{label} candidate {number} answered {times} times")
    return out


# The review's one search for exclusion rows on other packages that name its package, mandate 5,
# said on `exclusions naming this package:` in one of three shapes, or `none` on a read that reviews
# nothing.
EXCLUSION_LINE_LABEL = "exclusions naming this package"
_EXCLUSION_SEARCHED_RE = re.compile(
    r"^searched, ([0-9]+) found: ([0-9]+) carried already, ([0-9]+) carrying rows? created, ([0-9]+) left on "
    r"door-owned suggestions(?:, ([0-9]+) on not written)?\.?$")
# The bound on record `search` calls, which `stopped` names and `bounds reached:` names with it.
RECORD_SEARCHES_BOUND = 15
_EXCLUSION_STOPPED_RE = re.compile(rf"^stopped, record searches {RECORD_SEARCHES_BOUND}: \S.*$")
_EXCLUSION_NOT_SEARCHED = f"not searched, {ALLOWANCE_LEFT}"
EXCLUSION_LINE_SHAPE = ("`searched, <n> found: <c> carried already, <k> carrying rows created, <l> left on door-owned "
                        "suggestions`, with `, <d> on not written` after it where the allowance stopped a create, "
                        "`stopped, record searches 15: <what it left>` or `not searched, the allowance was reached`")


def record_searches_reached(found: dict[str, list[str]]) -> bool:
    """Whether `bounds reached:` names the bound on record `search` calls, at its own number."""
    for entry in bound_entries(found):
        match = _BOUND_ENTRY_RE.match(entry)
        if match and match.group(1).strip().lower().startswith("record search") and (
                int(match.group(2)) == RECORD_SEARCHES_BOUND):
            return True
    return False


def exclusion_line_findings(found: dict[str, list[str]], second: bool, limits: dict[str, int]) -> list[str]:
    """
    A review's `exclusions naming this package:` line, each an `exclusions naming this package
    <value>` mismatch, on a read that reviews its package: the line in one of its three shapes and
    never `none`; on `searched`, the rows carried already, the carrying rows created, the rows
    left on door-owned suggestions and the creates the allowance stopped, named `on not written`,
    adding up to the rows found, the carrying rows created at most the subjects on `created
    subjects:`, the rows left at most the entries on `door-owned suggestions:`, and the creates
    stopped at most the `not written:` entries whose reason is the allowance, with an allowance
    limit named; `stopped` only where `bounds reached:` names the record searches bound at its own
    number; `not searched` only on a first review that names a limit that stops it, which the
    items limit never does. A read that reviews nothing,
    a repair of the headings alone or a second review in mode none left, is not held to it. It holds
    the review's own counts to each other and to its other lines, never to the record.
    """
    label = EXCLUSION_LINE_LABEL
    text = _one(found, label)
    if _is_none(found.get(label, [])):
        return [f"{label} none on a read that reviews its package"]
    searched = _EXCLUSION_SEARCHED_RE.match(text)
    if searched:
        n, c, k, l = (int(g) for g in searched.groups()[:4])
        d = int(searched.group(5)) if searched.group(5) is not None else 0
        out: list[str] = []
        if c + k + l + d != n:
            said = f"{c} carried already, {k} created and {l} left" if searched.group(5) is None else (
                f"{c} carried already, {k} created, {l} left and {d} on not written")
            out.append(f"{label} {said} add up to {c + k + l + d}, not the {n} found")
        # An entry counts by its reason field alone, its fourth, never by those words elsewhere in it.
        deferred = 0
        for entry in _entries(found, "not written"):
            fields = not_written_fields(entry)
            if fields is not None and fields[3].strip().rstrip(".") == ALLOWANCE_LEFT:
                deferred += 1
        if d > deferred:
            out.append(f"{label} {d} on not written, past the {deferred} entries on `not written:` whose reason is "
                       f"{ALLOWANCE_LEFT}")
        elif d and not [name for name in limits if name != "items"]:
            out.append(f"{label} {d} on not written with no allowance limit named")
        created = len(subject_ranges(found.get("created subjects", []))[0])
        if k > created:
            out.append(f"{label} {k} carrying rows created, past the {created} on `created subjects:`")
        suggested = len(_entries(found, "door-owned suggestions"))
        if l > suggested:
            out.append(f"{label} {l} left on door-owned suggestions, past the {suggested} on that line")
        return out
    if _EXCLUSION_STOPPED_RE.match(text):
        if not record_searches_reached(found):
            return [f"{label} stopped, and `bounds reached:` does not name the record searches bound"]
        return []
    if text.rstrip(".") == _EXCLUSION_NOT_SEARCHED:
        if second:
            return [f"{label} not searched on a second review, which always runs step 10"]
        # The items limit stops step 5 alone, never step 10.
        if not [name for name in limits if name != "items"]:
            return [f"{label} not searched with no allowance limit that stops the review named"]
        return []
    return [f"{label} {text[:120]!r} is not {EXCLUSION_LINE_SHAPE}"]


def review_mismatches(found: dict[str, list[str]], run_folder: Path, unit: str, owed: dict | None) -> list[str]:
    """
    A package review's own checks, beyond its shape, each a `<check> <value>` mismatch:

    - `role`: `role:` reads `first` on a first review, and on a second review `second, ` and the
      mode the handoff gives it.
    - `searches`: `searches:` reads `<n> run, <n> returned nothing` and nothing more.
    - `bounds`: each `bounds reached:` entry is `<the read> <its limit>: <what it left>`, or the
      line is `none`; an allowance limit it names is the allowance's own number and was used up,
      the searches run with those the rate limit refused, the drawing pages opened, the rows read
      with their fields, or the items charged on `left by the parts:`, reaching it, and the rows
      with fields also where a heading too large for what was left is named on `headings read
      with fields:`; and none goes past the allowance, named or not.
    - `left`: `left:` reads none where no allowance limit is named and `steps <n>, <n>` where one
      is, each step one the allowance can leave, step 5 among them after the items limit; a first
      review stopped by its searches, pages or rows with fields settled no heading. A limit named
      and not used up at the number it names stops nothing: the terms and the search for exclusion
      rows are held as though it were not named.
    - `allowance`: `allowance:` is what `allowance` gives for the `harvested:` counts, the rows
      on the package, the codes on its kinds and the items handed, and no more codes were read than
      it gives.
    - `harvested` and `fields`: `rows_matched_findings` and `fields_findings`.
    - `left by the parts`: `left_items_findings`, the items held to the package's saved list; on a
      second review in mode continue the items handed are the carried items still live, and where
      its first review handed them on as their text, either none or the count of those entries.
    - `rows named for their heading`: `heading_rows_findings`, each candidate the heading scan
      printed answered once; the scan's list is owed on every read that ran step 9, which a first
      review stopped at its allowance leaves on `left:`.
    - `exclusions naming this package`: `exclusion_line_findings`, the line's counts adding up and
      held to the review's other lines, a stop only at the record searches bound, and the search
      left unmade only by a first review stopped at its allowance.
    - `terms`: the search list is on file with as many lines as `terms:` lists, at least the floor
      on a review that wrote it (a second review in mode continue keeps the first review's), and
      every line of it is searched, by this review or on a second review in mode continue by the
      first, unless an allowance limit is named; no more lines searched by this review than the
      searches it ran with those refused; a second review names as searched before exactly what
      the first review searched.

    A second review in mode none left, and a read whose owed file names only a failed headings or
    rows' order check, harvest nothing: their `allowance:`, `terms:` and `left:` read none. A second
    review in mode whole that still owes the first review's checks harvests whatever its own owed
    file names.
    """
    out: list[str] = [f"{label} no `{label}:` line" for label in REVIEW_LATER_LABELS if label not in found]
    if out:
        return out
    role = _one(found, "role")
    second = is_second_review(unit)
    state = handoff(run_folder, unit) if second else None
    want = f"second, {state['mode']}" if state else "first"
    if not _ROLE_LINE_RE.match(role) or role != want:
        out.append(f"role {role or 'blank'}, the handoff gives {want}")
    searches_line = _SEARCHES_LINE_RE.match(_one(found, "searches"))
    if searches_line is None:
        out.append(f"searches line {_one(found, 'searches')!r} is not `<n> run, <n> returned nothing`")
    searches_run = int(searches_line.group(1)) if searches_line else 0

    for entry in bound_entries(found):
        if not _BOUND_ENTRY_RE.match(entry):
            out.append(f"bounds entry {entry!r} is not `<the read> <its limit>: <what it left>`")
    limits = allowance_bounds(found)

    # A retry that still owes the first review's checks reviews the package whole, whatever its own
    # owed file names.
    inherited = state is not None and state["mode"] == "whole" and bool(state["owed"])
    repair = not inherited and bool(owed) and repairs_only(owed["entries"])
    if repair or (state is not None and state["mode"] == "none left"):
        if not _is_none(found.get("allowance", [])) or not _is_none(found.get("terms", [])):
            out.append("allowance and terms read none on a read that harvests nothing")
        if limits or not _is_none(found.get("left", [])):
            out.append("left reads none on a read that harvests nothing")
        return out

    out += rows_matched_findings(found)
    counts = harvested_counts(found)
    if counts is None:
        out.append("allowance the `harvested:` line does not give `rows <n> of <matched>, definition codes <read> of "
                   "<on the kinds>, spec sections <n>, aliases <n>, notes items <n>`")
        out += fields_findings(found, None)[0]
        return out
    # A second review that continues its first takes the items the first handed on that are still
    # live, and its allowance is set off them.
    handed_options = [counts["items"]]
    if state is not None and state["mode"] == "continue" and state.get("items") is not None:
        saved = load_items(items_path(run_folder, unit))
        live = {item["number"] for item in (saved[1] if saved else []) if not item.get("gone")}
        handed_options = [len([n for n in state["items"] if n in live])]
    elif state is not None and state["mode"] == "continue":
        # A first review written before items carried numbers hands its items on as their text: its
        # second review's carried items are read either as none by number or as those entries.
        handed_options = list(dict.fromkeys([0, len(state["carry"].get("left by the parts", []))]))
    allowance_text = _one(found, "allowance")
    shown = _ALLOWANCE_LINE_RE.match(allowance_text)
    for items_handed in handed_options:
        codes_allowed, searches_allowed, pages_allowed, fields_allowed, items_allowed = allowance(
            counts["matched"], counts["codes on kinds"], items_handed)
        if shown is not None and tuple(int(n) for n in shown.groups()) == (
                searches_allowed, pages_allowed, fields_allowed, items_allowed):
            break
    else:
        codes_allowed, searches_allowed, pages_allowed, fields_allowed, items_allowed = allowance(
            counts["matched"], counts["codes on kinds"], handed_options[0])
    fields_out, fields_used, fields_stopped = fields_findings(found, fields_allowed)
    out += fields_out
    allowed = {"drawing searches": searches_allowed, "drawing pages": pages_allowed,
               "rows with fields": fields_allowed, "items": items_allowed}
    if shown is None or tuple(int(n) for n in shown.groups()) != tuple(allowed.values()):
        out.append(f"allowance {allowance_text or 'blank'}, the allowance script gives "
                   + ", ".join(f"{name} {number}" for name, number in allowed.items()))
    if counts["codes"] > codes_allowed:
        out.append(f"allowance {counts['codes']} definition codes read, past the {codes_allowed} the allowance gives")
    used = {"drawing searches": searches_run + refused_searches(found), "drawing pages": drawing_pages_opened(found),
            "rows with fields": fields_used, "items": charged_items(found)}
    # The limits named that the review used up at the number it names: one named and not used up
    # stops no search the review owed below.
    reached: dict[str, int] = {}
    for name, number in limits.items():
        # A heading too large for the rows with fields left stops the review with them unspent.
        stopped = name == "rows with fields" and fields_stopped
        if used[name] >= number or stopped:
            reached[name] = number
        if number != allowed[name] or not (used[name] >= allowed[name] or stopped):
            out.append(f"bounds {name} {number} named, with {used[name]} used of an allowance of {allowed[name]}")
    if fields_stopped and "rows with fields" not in limits:
        out.append("bounds a heading not read for the rows with fields left, and `rows with fields` not named")
    words = {"drawing searches": "searches {n} sent, past an allowance of {a} drawing searches",
             "drawing pages": "pages {n} drawing pages opened, past an allowance of {a}",
             "items": "items {n} items charged, past an allowance of {a}"}
    for name, sentence in words.items():
        if used[name] > allowed[name]:
            out.append(sentence.format(n=used[name], a=allowed[name]))
    searches_used = used["drawing searches"]

    # The searches, the pages and the rows with fields stop the review; the items stop step 5 alone.
    stopping = [name for name in limits if name != "items"]
    left = _one(found, "left")
    steps = left_steps(found)
    if limits:
        if steps is None or any(n not in LEFT_STEPS for n in steps):
            out.append(f"left {left or 'blank'} is not `steps <n>, <n>` of steps 3 to 10 after an allowance limit")
        elif "items" in limits and 5 not in steps:
            out.append(f"left {left} leaves out step 5 after the items limit")
        elif not stopping and steps != [5]:
            out.append(f"left {left} names more than step 5 after the items limit alone, which stops no other step")
        if stopping and not second and not (
                _is_none(found.get("headings written", [])) and _is_none(found.get("rows ordered", []))):
            out.append("headings written by a first review that names a drawing searches, drawing pages or rows with "
                       "fields limit, which writes `headings written: none` and `rows ordered: none`: the package's "
                       "second review, the unit whose id ends r-1, settles them")
    elif not _is_none(found.get("left", [])):
        out.append(f"left {left} with no allowance limit named on bounds reached")
    out += left_items_findings(found, run_folder, unit, state, limits)
    # A first review stopped at its allowance leaves step 9 to its second review, which runs it
    # whatever its own allowance says.
    out += heading_rows_findings(found, run_folder, unit, second or HEADING_ROWS_STEP not in (steps or []), limits)
    out += exclusion_line_findings(found, second, reached)
    terms = terms_line(found)
    if terms is None:
        out.append(f"terms line {_one(found, 'terms')!r} is not `<n> listed, searched <ranges>`")
        return out
    listed, before, searched = terms
    path = terms_path(run_folder, unit)
    on_file = term_count(path)
    if on_file is None:
        out.append(f"terms no search list at {REPORTS_FOLDER}/{path.name}")
    elif on_file != listed:
        out.append(f"terms {listed} listed, and the search list holds {on_file}")
    harvested = counts["rows"] + counts["codes"] + counts["sections"] + counts["aliases"]
    continuing = state is not None and state["mode"] == "continue"
    if not continuing and listed < min(TERMS_FLOOR, harvested):
        out.append(f"terms {listed} listed, under the floor of {min(TERMS_FLOOR, harvested)} for {harvested} words harvested")
    if searched is None or before is None:
        out.append(f"terms ranges {_one(found, 'terms')!r} are not line numbers")
        return out
    if any(n > listed for n in searched | before):
        out.append(f"terms a searched line past the list's {listed}")
    if len(searched) > searches_used:
        out.append(f"terms {len(searched)} lines searched, with {searches_used} searches sent")
    if continuing and before != state["searched"]:
        out.append(f"terms searched before {ranges_text(before)}, and the first review searched "
                   f"{ranges_text(state['searched'])}")
    if not continuing and before:
        out.append("terms searched before named on a review that continues no first review")
    unsearched = set(range(1, listed + 1)) - searched - (before if continuing else set())
    if unsearched and not [name for name in reached if name != "items"]:
        out.append(f"terms {len(unsearched)} of {listed} not searched, no allowance limit reached")
    return out


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #

# --------------------------------------------------------------------------- #
# codes
# --------------------------------------------------------------------------- #

# The sheet types whose page is a list of codes: one of them with no code on the record citing it
# is short whatever its report says. (plan_inventory.VOCABULARY_SHEET_TYPES holds notes and
# cover-index sheets too, which may print no list.)
CODE_SHEET_TYPES = ("schedule", "legend")
# The subjects citing a sheet that are no code: its rows, its Questions, its own reading and the
# declaration of a kind.
NOT_CODE_KINDS = ("scopeItem", "question", "sheet", "definitionKind")


def _json_file(path: Path) -> dict:
    import json

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ReportError(f"{path} cannot be read ({e.__class__.__name__})") from None
    if not isinstance(data, dict):
        raise ReportError(f"{path} is not the file the plan script writes")
    return data


def sheet_type_of(run_folder: Path, unit: str, window: str = "1") -> tuple[str | None, str | None]:
    """
    The sheet type of a window 1 or window 2 unit's sheet off `plan/window-<n>.json` and
    `inventory.json`, and why it is not held where it is not: a repeated lines unit, or a sheet
    with no type.
    """
    plan = _json_file(run_folder / "plan" / f"window-{window}.json")
    for entry in plan.get("repeatedSets") or []:
        if isinstance(entry, dict) and entry.get("unitId") == unit:
            return None, REPEATED_NOT_HELD
    key = next((u.get("unitKey") for u in plan.get("units") or [] if isinstance(u, dict) and u.get("id") == unit), None)
    if key is None:
        raise ReportError(f"unit {unit} is not a unit of the window {window} plan")
    inventory = _json_file(run_folder / "inventory.json")
    row = next((s for s in inventory.get("sheets") or [] if isinstance(s, dict) and s.get("unitKey") == key), None)
    if row is None:
        raise ReportError(f"the sheet of unit {unit} is not in the inventory")
    sheet_type = row.get("sheetType")
    if not isinstance(sheet_type, str) or not sheet_type.strip():
        return None, "the sheet has no type"
    return sheet_type.strip(), None


def record_subjects(lines: list[str]) -> list[str]:
    """
    The subjects of a `verify_unit` row as a runner copies them, one per line or several on a line
    between commas or before each `<kind>:`: a code holding a space, `kind:ALT SW`, is one code, as
    the page prints it.
    """
    out: list[str] = []
    for line in lines:
        for part in _LIST_MARKER_RE.sub("", line.strip(), count=1).split(","):
            for subject in _SUBJECT_START_RE.split(part.strip()):
                subject = " ".join(subject.split()).strip("\"'[]")
                if subject:
                    out.append(subject)
    return out


# Where a line carries several subjects with spaces between them, each after the first opens with
# its kind and a colon; a space with no `<kind>:` after it is part of a code.
_SUBJECT_START_RE = re.compile(r"\s+(?=[\"']?[A-Za-z][A-Za-z0-9]*:\S)")


def codes_findings(run_folder: Path, unit: str, text: str) -> tuple[list[str], str | None, list[tuple[str, str]]]:
    """
    What the record holds short of a window 1 unit's `code lists:` line: one
    `codes <kind> printed <n> on the record <c>` per kind whose codes citing the sheet come to fewer
    than it printed less those already recorded on another sheet and those not readable, and
    `codes none on the record on a <type> sheet` for a schedule or legend no code cites where no
    entry accounts for that: none reads `none printed`, and none is a kind whose printed codes are
    all already recorded or not readable. An entry no kind and printed count can be read from, and
    a kind named on two entries that differ, leave those codes uncounted: each is a mismatch too,
    `codes <entry or kind>, ...`, as the report check's `code lists` mismatch says. Also why the
    codes are not held, where they are not, and the wording findings of the line: words set aside
    in parentheses, and the same entry given twice.
    """
    lines = [raw.strip() for raw in text.splitlines()]
    at = next((i for i, line in enumerate(lines) if line == "subjects:" or line.startswith("subjects: ")), None)
    if at is None:
        raise ReportError("stdin carries no `subjects:` line")
    found = sections("\n".join(lines[:at]), ("code lists",))
    if "code lists" not in found:
        raise ReportError("stdin carries no `code lists:` line before its `subjects:` line")
    entries, _unshaped, repeated = code_list_entries(found["code lists"])
    uncounted, wording = code_list_findings(found["code lists"])
    sheet_type, not_held = sheet_type_of(run_folder, unit)
    if not_held:
        return [], not_held, wording
    if lines[at][len("subjects:"):].strip().lower() == "truncated":
        return [], "the sheet's row of subjects was cut", wording
    on_record: dict[str, set[str]] = {}
    for subject in record_subjects(lines[at + 1:]):
        kind, colon, code = subject.partition(":")
        if not colon or not code or kind in NOT_CODE_KINDS:
            continue
        on_record.setdefault(kind, set()).add(subject)
    mismatches = [f"codes {line.removeprefix('code lists ')}" for line in uncounted]
    accounted = False
    for entry in entries:
        if "kind" not in entry:
            accounted = True
            continue
        owed = entry["printed"] - entry["already"] - entry["unreadable"]
        if owed <= 0:
            accounted = True
        count = len(on_record.get(entry["kind"], ()))
        if count < owed:
            mismatches.append(f"codes {entry['kind']} printed {entry['printed']} on the record {count}")
    if sheet_type in CODE_SHEET_TYPES and not on_record and not accounted:
        mismatches.append(f"codes none on the record on a {sheet_type} sheet")
    return mismatches, None, wording


def codes_mismatches(run_folder: Path, unit: str, text: str) -> tuple[list[str], str | None]:
    """`codes_findings` less its wording findings."""
    mismatches, not_held, _wording = codes_findings(run_folder, unit, text)
    return mismatches, not_held


def _stdin_bytes(what: str) -> bytes:
    """The bytes piped in on stdin, or a refusal naming `what` was to come there (`_stdin.py`)."""
    from _stdin import NothingPiped, piped

    try:
        return piped()
    except NothingPiped:
        raise ReportError(f"nothing came on stdin; give {what}, in a quoted heredoc") from None


def _stdin_text(what: str) -> str:
    """`_stdin_bytes` as text, held to UTF-8 as a report is (`report_text`)."""
    text = report_text(_stdin_bytes(what))
    if text is None:
        raise ReportError("the lines on stdin are not UTF-8 text; nothing was written")
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Hold a reader's report to its shape, hand on owed work, restore a lost report.")
    modes = parser.add_subparsers(dest="mode", required=True)
    one = modes.add_parser("check", help="hold one report to its kind's shape")
    one.add_argument("--kind", required=True, choices=tuple(LABELS))
    one.add_argument("--report", required=True, help="the report file, or - for the returned message on stdin")
    one.add_argument("--owed", help="the owed file this read was handed, or none on a first read")
    one.add_argument("--spans", help="a manual part's `Reads:` line as its dispatch named it")
    one.add_argument("--run-folder", type=Path, help="the run folder, whose plan and inventory give a sheet reader's sheet type")
    one.add_argument("--unit", help="the unit id, with --run-folder")
    one.add_argument("--read", type=int, help="the read checked, with --run-folder and --unit: print each line as its ledger line")
    owe = modes.add_parser("owed", help="write the owed file for a unit's next read")
    owe.add_argument("run_folder", type=Path)
    owe.add_argument("window")
    owe.add_argument("unit")
    owe.add_argument("--read", type=int, required=True)
    back = modes.add_parser("restore", help="restore a lost report of a passed window 3 unit")
    back.add_argument("run_folder", type=Path)
    back.add_argument("window")
    back.add_argument("unit")
    sets = modes.add_parser("trades", help="write one unit's set of trades lines, on stdin, as the pass's file's only lines for it")
    sets.add_argument("run_folder", type=Path)
    sets.add_argument("pass_id")
    sets.add_argument("unit")
    union = modes.add_parser("touched", help="print a unit's touched lines, over every read of it that carries a verified line")
    union.add_argument("run_folder", type=Path)
    union.add_argument("window")
    union.add_argument("unit")
    union.add_argument("--kind", required=True, choices=tuple(LABELS))
    kept = modes.add_parser("confirmed", help="keep the lists a check confirmed off a returned message")
    kept.add_argument("run_folder", type=Path)
    kept.add_argument("window")
    kept.add_argument("unit")
    kept.add_argument("--read", type=int, required=True)
    held = modes.add_parser("codes", help="hold a window 1 unit's code lists to the codes on the record citing its sheet")
    held.add_argument("run_folder", type=Path)
    held.add_argument("unit")
    modes.add_parser("exclusions", help="hold a report's exclusions line to the record")
    room = modes.add_parser("allowance", help="print a package review's allowance")
    room.add_argument("--rows", type=int, required=True)
    room.add_argument("--codes", type=int, required=True)
    room.add_argument("--items", type=int, required=True)
    hand = modes.add_parser("handoff", help="print what a package's second review takes from its first")
    hand.add_argument("--run-folder", type=Path, required=True)
    hand.add_argument("--unit", required=True)
    args = parser.parse_args(argv)

    try:
        if args.mode == "allowance":
            codes, searches, pages, fields, items = allowance(args.rows, args.codes, args.items)
            print(f"drawing searches: {searches}")
            print(f"drawing pages: {pages}")
            print(f"definition codes: {codes}")
            print(f"rows with fields: {fields}")
            print(f"items: {items}")
            return 0
        if args.mode == "handoff":
            for line in handoff_lines(handoff(args.run_folder, args.unit)):
                print(line)
            return 0
        if args.mode == "check":
            owed = None
            if args.owed is not None and args.owed != "none":
                owed = read_owed_file(Path(args.owed))
            spans = dispatched_spans(args.spans) if args.spans is not None else None
            if (args.run_folder is None) != (args.unit is None):
                raise ReportError("--run-folder and --unit go together")
            if args.read is not None and args.run_folder is None:
                raise ReportError("--read goes with --run-folder and --unit")
            place = check_note_place(args.run_folder, args.kind, args.unit, args.read) if args.read is not None else None
            if args.report == "-":
                data = _stdin_bytes("the reader's returned message")
            else:
                path = Path(args.report)
                if not path.is_file():
                    print("missing")
                    return 2
                try:
                    data = path.read_bytes()
                except OSError as e:
                    print(f"not whole: cannot be read ({e})")
                    return 2
            text = report_text(data)
            if text is None:
                print(NOT_UTF8)
                return 2
            sheet_type = (scan_sheet_type(args.run_folder, args.kind, args.unit)
                          if args.run_folder is not None and args.kind in SHEET_KIND_WINDOWS else None)
            notes_said = (printed_notes_said(args.run_folder, args.unit)
                          if args.run_folder is not None and args.kind in ("standard", "manual") else None)
            notes = sorted(notes_said) if notes_said is not None else None
            sheet = sheet_page_of(args.run_folder, args.kind, args.unit) if args.run_folder is not None else None
            found = findings(text, args.kind, owed, owed_given=args.owed is not None, spans=spans,
                             sheet_type=sheet_type, notes=notes, run_folder=args.run_folder, unit=args.unit,
                             notes_said=notes_said, sheet=sheet)
            if found["broken"]:
                print(found["broken"][0])
                return 2
            for line in check_lines(found, place):
                print(line)
            return 3 if found["strict"] else 0
        if args.mode == "owed":
            if owed_read_is_first(args.run_folder, args.window, args.unit, args.read):
                print("none")
                return 0
            held = _stdin_text("the subjects under the unit's prefix, one per line, or none")
            path = write_owed(args.run_folder, args.window, args.unit, args.read, held)
            print(f"unit_report: wrote {path}")
            return 0
        if args.mode == "touched":
            ids, unknown = touched_of_reads(args.run_folder, args.window, args.unit, args.kind)
            for code in ids:
                print(f"{args.unit} touched {code}")
            for read in unknown:
                print(
                    f"unit_report: read {read} of unit {args.unit} carries a verified line, and neither "
                    f"a whole report of it nor its confirmed file is on file; the trades it touched are not known",
                    file=sys.stderr,
                )
            for line in note_unknown_touched(args.run_folder, args.window, args.unit, unknown):
                print(line, file=sys.stderr)
            return 0
        if args.mode == "codes":
            sheet_type_of(args.run_folder, args.unit)
            stdin = _stdin_text("the code lists line, a subjects line and the subjects")
            mismatches, not_held, wording = codes_findings(args.run_folder, args.unit, stdin)
            if not_held:
                print(f"codes not held: {not_held}")
            else:
                for line in mismatches or ["codes whole"]:
                    print(line)
            for check, value in wording:
                print(wording_line(check, value))
            return 3 if mismatches and not not_held else 0
        if args.mode == "exclusions":
            stdin = _stdin_text("the exclusions line, a subjects line and its rows, and a cited line and its rows")
            mismatches, wording = exclusions_findings(stdin)
            for line in mismatches or ["exclusions whole"]:
                print(line)
            for check, value in wording:
                print(wording_line(check, value))
            return 3 if mismatches else 0
        if args.mode == "trades":
            trades_read(args.run_folder, args.pass_id, args.unit)
            stdin = _stdin_text("the unit's trade and touched lines, or none")
            for line in write_trades(args.run_folder, args.pass_id, args.unit, stdin):
                print(line)
            return 0
        if args.mode == "confirmed":
            check_confirmed_read(args.window, args.read)
            stdin = _stdin_text("the five lists")
            path = write_confirmed(args.run_folder, args.window, args.unit, args.read, stdin)
            print(f"unit_report: wrote {path}")
            return 0
        for line in restore(args.run_folder, args.window, args.unit):
            print(line)
        return 0
    except ReportError as e:
        print(f"unit_report: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
