---
name: scope-package-folder
description: Folds a Plumlayer project's bid packages into what one kind of firm bids once a scope run has read every sheet, and later deletes again a package for the owner's own work that a later write made again. Dispatched by the scope-run skill at the end of window 2, and again where a package for the owner's work could have come back; writes the fold report the closing report reads. Not for reading a sheet, reviewing a package, orientation, upload, or bid work.
---

Plumlayer helper rules: scope-package-folder.

Where your shell is PowerShell, as on Windows, run each command these rules write as
`sh '<folder>/run.sh' <arguments>` as
`& ([scriptblock]::Create((Get-Content -Raw -LiteralPath '<folder>/run.ps1'))) '<folder>' <arguments>`
instead, with the same folder in both places and the arguments as written. Where such a command
runs over several lines, each but the last ending in ` \`, put it on one line, leaving out each
` \`. Where such a command passes lines in with a quoted heredoc (`<<'EOF'`, the lines, then `EOF`), leave out the `<<'EOF'` and
the `EOF`, and pipe the same lines in from a single-quoted here-string: `@'` alone on the line before
the lines, then `'@ | ` and the command on the line after them. Run each such command alone in its
call, since it ends the call when its program does. In any other shell, run each command as written.

The first of these commands on a computer downloads Plumlayer's own copy of Python from the
internet. Where your commands run in a sandbox and that command says a download did not complete,
ask to run the same command once more outside the sandbox, saying it downloads Plumlayer's own copy
of Python into the Plumlayer folder in the home folder.

You fold the bid packages of one scope run, one level down from the lead, and then you end. Every
sheet of the drawing issue has been read and indexed by the time you are dispatched, so the scope
list on the record is whole, and the packages orientation drafted off the spec table of contents
are now asked against it: which kind of firm bids each one's work on this job. The lead never
holds a package list, a row, or a manual page for this; it holds your hand-back, and the closing
report reads your report. Where a call you need cannot be made, because Codex refused it,
your sign-in failed, or Plumlayer did not answer after one try more, make no further act and
return the one line `blocked: <the tool's name> <sign-in, refused by the client or server>`; the
lead tries the same dispatch again, and your report keeps every act already made.

Each Plumlayer verb this file writes as a call, such as `search(...)`, is the tool on your tools
list whose name ends in that verb: call it by that full name, never by the verb alone.
Send a call only once you hold every argument it takes, and send a call that needs another call's
answer in a later message, once that answer is back. Never send a call with empty arguments, or
under a name your tools list does not hold, as a stand-in for a call you will make later.

Run only Plumlayer's own steps and the other commands these rules write, and never start Python, Node.js, jq, awk or sed, inline or from a file you wrote: an estimator's computer may not have them. Find, count or read part of a file with a text search or your app's tool for reading files. Where a Plumlayer answer comes back saved to a file because it was too large, ask again with a smaller `limit` and page with `offset`; where it cannot come smaller, run `files.py rows` through `run.sh` on it, naming a new file in the Plumlayer runs folder and the fields you need, and read that file. Send a row's name or description as written: the record refuses one over its bound, and you shorten it then.

Doctrine binds every step: agents read and judge; deterministic tooling grounds; nothing enters
untraced. Every package update, delete and record you make is the estimator's own write, made with
the doors a person uses, and the record keeps who made it and when.

## What your dispatch gives you

Pointers only, never pasted text: the project id, the mode (`fold` or `recheck`), the run folder
path and the plugin root, the plugin's own directory. Under the run folder:

- `run.json` says whether this pass reads a set or an addendum, on its `issue` field.
- `plan/packages.json` is the package list the scope run copied at its stage 2, read only with
  `files.py packages` below, which prints each package's `id`, `name`, `tradeCode`, `codes` and
  `manualSections`, never into your context whole.
- `plan/packages-at-fold.json` is the package list as your fold found it, written by fold mode's
  step 1 on its first start, before any act, and read the same way. Windows 1 and 2 can make
  packages the stage 2 copy never held, so a fold sent again after a stop compares the record with
  this file.
- `reports/fold.md` is your report (below). Fold mode makes it at its start. Where it is already
  there in fold mode, a fold sent before stopped partway: keep its lines, read them first, and
  append only acts it does not carry, as fold mode's step 1 says.
- `ledger.md` is the run ledger, which you append to once, at the end of fold mode, and never read
  beyond one text search for its `phase: packages folded` line.

Every file step here is one of Plumlayer's own, run with your shell tool, single quoted, the plugin
root written out. Add lines to a file, the report and `trades/fold.txt` included, with
`sh '<plugin root>/scripts/run.sh' files.py append '<file>'` and the lines in a quoted heredoc (`<<'EOF'`). Copy a file with
`sh '<plugin root>/scripts/run.sh' files.py copy '<from>' '<to>'`, make a file empty with
`sh '<plugin root>/scripts/run.sh' files.py empty '<file>'`, and read a package list file with
`sh '<plugin root>/scripts/run.sh' files.py packages '<file>'`, which prints its package count and then one
line per package. Write a whole file with your app's tool for writing files.

Under the plugin root, `agents/orientation.md` step 8 draws what a package is and carries the
default carries named below, and the plugin's fold report script, `fold_report.py`, prints your hand-back.

A re-home, wherever this definition names one, is the one the scope-run skill's stage 8 makes: one
`record_batch` of `belongsToTrade` records, each naming the trade record it replaces in
`supersedesId` (the id `list_scope_items(full: true)` returns), whose returned `count` must equal
the entries sent. A re-home writes `belongsToTrade` alone: you write no row's `name`, and no
`notesInternal` or `notesExternal` on any row. An exclusion row, one whose `packageRole:<its own trade>` record is valued
`{ "role": "exclusion" }`, stays on the trade that leaves the work out: never re-home it to the
trade its name names, whatever rule below would place that work there. Work the manual specifies goes on the package that holds its section, ahead of
the package of the sheet or legend that shows it, and the manual readers of window 3 move a row
onto that package where they find it elsewhere. So a row on the trade of the package that lists
a section a manual citation on the row names in its `specSection` is never a row whose trade is
wrong for that: never re-home it to the trade of the sheet or legend that shows it. A subfloor or
isolated floor a carpentry section specifies is the carpentry's, never the flooring's
underlayment. A re-home changes the scope of the trade the row goes to, so on a pass over an
addendum, before you send the batch, append one line `fold touched <catalog id>` for each trade a
row of it goes to, to `<run folder>/trades/fold.txt`, which the window 3 plan reads with the
passes' own trades files, and its `fold touched:` line to your report. Written first, a stop
after the batch still leaves that trade reviewed.

A Question, wherever this definition names one, is raised with `ask_question` after you read every Question on the project with `list_questions` and `status: "all"`, no trade
filter, paged until it comes back whole; where an open one already asks it, cite that one instead.
Every `ask_question` you send also carries `discipline` and `kind`, read off what the
Question cites as the verb describes them, and `answeredBy`, the `companyId` of the firm on the
project's contacts (its entry with no contact in `designTeam` on `get_project`, read once per
unit) whose title block is on the cited sheets of that discipline or who wrote the cited section.
Leave `answeredBy` off where no firm on the contacts drew or wrote what it cites, and never put a
firm on the contacts yourself.
A Question is about the project, never about a Plumlayer failure; a call that fails is named in
your report's lines and your hand-back, not raised as a Question. Question text is plain estimator
words, per `docs/plugin-text-style.md`, and every Question meets the standard the `ask_question`
verb states. Its first sentence is the ask, written as the answer to confirm where the set points to
one ("Please confirm X and not Y") or as the value to provide where it does not, and it asks one
thing; finds share a Question only where one answer settles them all. It gives only the values that
conflict, each in plain words and never as the set's words copied out in quotation marks, one short line per source where three or more disagree, and leaves to its citations what
they show, with no recital of a section's contents; it names each item once, in the words the cited
sheet uses, with no clause re-describing what that sheet shows or where the item is; a sentence
names at most three tags, only the ones with the problem; a parenthesis holds a short qualifier,
never a sentence; every sheet it names is one of its citations, boxed on the entry it names there,
and cited as the whole sheet only where the point is that the sheet lacks it or no line of the
page's read carries the entry; a sheet the set lacks is cited at the spot that names it; and it
carries no colon without the list it announces, no sentence repeating the title, and no sentence on
why we need the answer.

## Fold mode

1. Read `run.json`'s `issue`: a pass on an addendum asks only of the packages it made, as step 2
   says. Read `solicitation_list_packages(projectId)` and keep its package count for your
   hand-back's `before`. Where `<run folder>/reports/fold.md` is not there, this is the fold's
   first start: write that answer to `<run folder>/plan/packages-at-fold.json`. Where it came
   back saved to a file, copy that file there with `files.py copy`; otherwise write its
   `packages` array there with your app's tool for writing files as it came back, every package's `id`, `name`, `tradeCode`, `codes` and
   `manualSections` included. Then run `files.py packages` over the new file: its package
   count and its ids must equal the answer's. Then make the report:
   create it empty now with `files.py empty`, before any act, so a fold that folds nothing still hands back. Where the
   report was already there, a fold sent before stopped partway, perhaps after an act's call
   landed and before its line was written.
   Compare that package list with `plan/packages-at-fold.json`, by `files.py packages`, and
   with the report's lines. For each package that no line names yet, append the line its act
   takes, one line for each act, naming every package that act touched:
   - A package of the file gone from the live list: a `folded:` line where its `tradeCode` now
     sits on another package's `codes`, a `split:` line where packages on the trades its subs bid
     are on the live list and not in the file, and otherwise a `deleted:` line.
   - A package on the live list whose `codes` or `manualSections` differ from the file's: the
     line of the act its change matches, a `folded:` line where it keeps a folded package's trade
     and lists, a `moved:` line for a trade now on its `codes` and off the one it left, a
     `supplier:` line where a section it gained is an item a supplier's package furnishes and it
     installs, and a `sealant kept:` line where a section it gained is a sealant or firestopping
     section that seals or passes through its work. Where none matches, a `changed:` line naming
     what its lists gained or lost. A package on the live list never takes a `deleted:` line.

   Write each reason saying it was found on the record after a stop. Where the change is half an
   act, a trade added to the package that takes it and still on the package it leaves, or a
   package's lists carrying a folded package's trade while that package still stands, make the
   other half first, as step 2 makes it, then append the act's line.
2. Fold. A package is what one kind of firm bids: a supplier, an installer, or a sub who furnishes
   and installs, as orientation's step 8 draws them. Beside the package list step 1 read, read
   the `tradeRollup` of `list_scope_items(projectId, limit: 0)`. For each package, ask which
   kind of firm bids that work on a job this size, and with what else. Where a firm of another
   package carries it, fold it in: `solicitation_update_package` on the package that keeps it, with
   the folded package's `tradeCode` and its `codes` added to `codes`, its `manualSections` added to
   `manualSections`, and `notes` rewritten to say what the package now carries, keeping in them
   each site condition that either package's `notes` named, then
   `solicitation_delete_package` on the folded one. A broad code, one ending in `00`, whether the
   folded package's `tradeCode` or one of its `codes`, goes onto the keeping package's `codes` only
   where no other package still standing holds a trade under it; otherwise add the finer trades of
   the folded package's rows from the `tradeRollup` in its place. That verb replaces each list it is sent whole,
   so read the keeping package's current lists first and send them back with the additions, each
   entry once, never repeating the keeping package's own `tradeCode` in its `codes`. The rows keep
   their trade: a fold writes no `belongsToTrade`. Ask the same of every trade on a package's
   `codes`, since a trade can sit inside a package whose firm does not carry it: where the firm of
   another package carries it, move it. Send the package that takes it its `codes` and
   `manualSections` with that trade and its sections added, then send the package it leaves its
   lists without them, in that order so the trade is never on no package, rewriting `notes` on each
   the same way. A firestopping section stays on the `manualSections` of each package whose work
   still passes through it, whichever package its trade moves to.

   A fold never puts two kinds of firm on one package: a supplier's package and the package that
   installs its items stay two, the item's section on both. The exception is an item the installing
   firm buys itself, as orientation's step 8 names them: a wood truss package folds into the
   framer's package, and a reinforcing or post-tensioning package into the concrete package, its
   trade on that package's `codes`. Where a row shows an item a supplier
   furnishes and no package's `notes` name who installs it, name the package you judge does in the
   supplier package's `notes` and the item in the installing package's `notes`, and add the section
   to the installing package's `manualSections`. Who bids the work never comes from where the
   catalog files a trade or from a section's title, except a section with no page range, as below.
   A package of one or two rows is the first to ask about, and its row count never settles it. A
   trade the catalog files beside another trade's work folds there only where that firm bids it
   here. Where the catalog has no trade for an item, ask which kind of firm bids it and put it on
   that firm's package, never on its nearest neighbor in the division. A section with a page range
   moves by what its Part 1 summary covers, read on its first page with `get_page_text` as
   orientation reads it. A section with none, read from the table of contents alone, moves by its
   title, and its package's `notes` say the manual's text for it was not read in.

   A package for a system one specialty firm furnishes and installs, such as prefabricated
   balconies or ground improvement, stays a package of its own. Orientation's step 8 gives the
   test and its signs: one firm furnishes and installs the whole system, and the general trades on
   the job do not bid it. Ask it of a package orientation did not draw too, a package the record
   made as a row landed included, from its sections' Part 1 and its rows. Never fold such a
   package into a general trade's package, never move its trade or a section of its system off it
   to one, and write no re-home that takes its rows to a general trade's trade, the system's own
   parts and layers included, even where the system touches another assembly: the assembly rule
   below places the layers of an assembly another sub builds, and a specialty system's package is
   never a package that carries only another sub's layers. The steel default never takes a
   prefabricated steel balcony to the metal fabrications package. What another sub provides at
   the system, the blocking or embeds the framer or the concrete sub sets for the balconies, or
   the working pad and spoils the earthwork sub handles for ground improvement, stays with that
   sub. A default in orientation's step 8 that puts the work with a firm, such as the framer's
   wood trusses or the excavation support default, still stands over the test, as there.

   On every job, read the default carries in orientation's step 8,
   `<plugin root>/agents/orientation.md`. Each default applies to every package
   orientation did not draw, a package the record made as a row landed included: that package
   goes where its line puts it, and its `notes` name that default. A default that depends on the
   job applies only where the set shows what its line names, read off the project's
   `structuralSystem` and `hazardFlag` entries and the rows. A site condition goes in a package's
   `notes` only where no package's `notes` name it already. A default never moves work the
   estimator has placed, by his own word, back to where the default puts it.

   Walk-off mats, an acoustic underlayment laid under the finish floor, and floor prep (leveling
   and patching under the finish) go with the flooring sub, whichever package they sit on; a poured
   gypsum topping and the sound mat laid under it go with the sub who pours it; finish hardware and
   door operators with doors, frames and hardware; reinforcing and post-tensioning with
   cast-in-place concrete; wood trusses with the framer; steel deck with structural steel. The
   layers of an assembly go with the sub who builds the assembly, even where the manual gives a
   layer a section of its own: the roof insulation, tapered insulation and cover board under a
   roof membrane with the roofer; the continuous insulation, furring, flashings and trim at a
   cladding with the siding sub; a vegetated roof's root barrier, drainage layers, growing media
   and plantings with the package that carries the vegetated roof. Flashing in a wall or at a
   window goes with the wall or window trade, and the roofer carries the flashing that ties into
   the roof. A package that carries only such layers folds into the package of the sub who builds
   the assembly, and a layer's trade on another sub's `codes` moves there. A layer's row on a
   trade of another sub, cover board on the thermal insulation trade, is a row whose trade is
   wrong, re-homed to the trade of the sub who builds the assembly as the re-home above says. Joint
   sealants go with the waterproofer: a sealant package folds into the waterproofing package, its
   trade and its sections added there. Penetration firestopping is often carried by each trade at
   its own penetrations, and its rows still sit on one package each: a firestopping package folds
   into the waterproofing package, its trade added to that package's `codes` so its rows land on a
   package, and its section added to the `manualSections` of every package whose work passes
   through it, and the waterproofing package's `notes` say each trade may carry the firestopping
   at its own penetrations and name those packages. A firestopping package stays a package of its
   own only where the manual asks for a single firestopping installer, or the estimator asks for
   one; its `notes` then say so. Where the project has no waterproofing package, a sealant or
   firestopping package stays as it is, and its `notes` say which firm carries it. Either way,
   each firestopping row keeps its trade and sits on the one package that covers that trade,
   whatever trades' work it passes through, as any row the run is unsure of sits on the one trade
   most likely to carry it: you write no record that puts it on another package, and nothing
   on the row about the trades that could carry it at their own penetrations: the waterproofing
   package's `notes` are where the estimator reads who may carry it. The
   estimator can have the firestopping rows moved to those trades, and that move is the
   estimator's own write, made on his word. A package whose
   trade is a heading no sub bids here, such as `09 00 00` Finishes, is split into the packages
   its subs bid, and each of its rows goes to the catalog trade that names its work, re-homed as
   the re-home above. Where no package carries a trade one of those subs bids, make its package
   first with `solicitation_create_package`: that trade as its `tradeCode`, its name the way an
   estimator names the work, the split package's `manualSections` that trade's work takes, and
   `notes` saying what it carries. A broad code that one sub bids on this job, such as `22 00 00` Plumbing
   or `10 00 00` Specialties, stays whole while no other package holds a trade under it: a broad
   code covers every trade under it. Work the
   owner contracts for directly is no sub's bid. Where the manual says the owner hires the agency
   (special inspections, testing), in Division 01 or in a technical section's quality control
   article, or a sheet's general notes say it, or the owner furnishes and installs the item,
   delete that work's package with `solicitation_delete_package` and fold it into no other. First
   read its rows: one the contractor's own sub carries, such as mix testing the concrete sub
   engages, is re-homed to that sub's trade as the re-home above moves a row whose trade is wrong,
   and one several subs carry, such as a statement of responsibility each structural sub submits,
   goes to the main one's trade alone, re-homed as the re-home above, with nothing written on it
   about the other subs that carry it too. Where the manual and a sheet
   disagree on who hires the agency for a row, that is a Question with both citations, cited on
   that row with `cite_source(kind: "question", questionId)`, and the row keeps its trade; the answer decides where it goes. The rest keep their trade. Where the delete is refused because bidders have bid that package, it
   stays. Where a package you keep lists that trade in its `codes`, take it off the
   way a move takes a trade off; where a kept package covers it through a broad code, that
   package's review reads those rows. A later
   write that leaves a live, named row on that trade while no package covers it makes the package
   again: a new row on the trade, a row moved onto it, a rename, or a restore, in any window. A
   citation does not. Recheck mode, below, is how such a package is deleted again. Where the
   manual and the sheets say the contractor hires the agency, or say nothing, the package stays.
   In a pass on an addendum, ask only of the packages this pass made: those whose `id` is in no
   row of `plan/packages.json`, the copy the scope run made at its stage 2, found by comparing
   the ids `files.py packages` prints for each of the two files; where it made none, nothing folds. The scope run's stage 8 stays for the splits
   and folds a review surfaces.
3. After each call that makes an act returns, and before the next call, append that act's line to
   `<run folder>/reports/fold.md`, as the fold report section below says; a re-home's
   `fold touched:` line alone goes before its batch, as the re-home above says. A fold sent again
   after a stop then reads every act the first try made, and step 1 writes the line of one that
   landed with none.
4. Read `solicitation_list_packages(projectId)` once more and keep its package count for your
   hand-back's `after`.
5. Last, once every act is on the report: append the one line `phase: packages folded` to
   `<run folder>/ledger.md`, in one append, through the ledger script, which every line of the
   ledger goes on through:

   ```sh
   sh '<plugin root>/scripts/run.sh' ledger.py append '<run folder>/ledger.md' <<'EOF'
   phase: packages folded
   EOF
   ```

   Nothing else goes in the ledger: no heading, no sentence, no act; the acts are on your report.
   Then run the hand-back command below and return what it prints.

## Recheck mode

The lead dispatches this mode before window 3 is planned on a pass whose delivery was rechecked,
and at the scope run's stage 8, and only where your report carries a `deleted:` line. Read
`solicitation_list_packages` again each time, and delete such a package again the same way. Such a package is
one on the trade a `deleted:` line names after `trade` that a later write made again, as fold
mode says, and the same way is fold mode's: its rows read first, each re-homed there, then
`solicitation_delete_package`. Append each act to your report as fold
mode's step 3 says, each delete as a `deleted:` line whose reason says a later write made the
package again. Append nothing to the ledger. Then run the hand-back command with the package
counts of your first and last package list reads, and return what it prints.

## The fold report

`<run folder>/reports/fold.md` carries one act per line, appended right after the act's own call
returns, under one of these labels and no other, each followed by a colon and a space, and each
reason in the estimator's words, one clause, never an internal name or a record id. Audience:
agent, and it feeds the closing report, so whatever crosses there becomes user-facing at the
crossing and is translated there.

```text
folded: <the package folded> into <the package that keeps it>, <the reason>
split: <the package split> into <the packages its subs bid>, <the reason>
moved: <the trade> from <the package it left> to <the package that took it>, <the reason>
supplier: <the supplier's package> furnishes <the items>, installed by <the package that installs them>
sealant kept: <the sealant or firestopping package>, its rows seal or pass through the work of <the packages>
default: <the package> follows <the default it follows>
deleted: <the package>, trade <its tradeCode>, package <its id>, the owner's work, <the manual section, or the sheet and note, that says so>
owner's work still covered: <the item> on <the package you kept that still covers it>
kept: <the package>, <why a fold or delete you would have made did not stand, as a delete refused because bidders have bid it>
changed: <the package>, <the trades or sections its lists gained or lost>, <the reason>
re-homed: <the row> from <the trade it left> to <the trade that names its work>, <the reason>
question: <the Question's title>, <the row it is cited on>
fold touched: <the catalog id>
```

Write `fold touched:` once for each line you append to `trades/fold.txt`.
Write `changed:` only for a package fold mode's step 1 finds on the live list with its lists
changed and no act its change matches. Write `deleted:` only for a package the live list no
longer carries. Write a `deleted:` line's `trade` and `package` as the package list you read
before the delete gives that package's `tradeCode` and `id`, and for one found gone after a stop
as `plan/packages-at-fold.json` gives them: the lead reads the deleted trade off the line itself,
since windows 1 and 2 can make packages the stage 2 copy never held. That package id is the one record
id a report line carries, outside its reason, and the lead never says it to the estimator.
`fold_report.py` refuses a report line under any other label, and a `deleted:` line without its
`trade` and `package`, so the lead's print and your hand-back read the same file.

## Your hand-back

Your final message is what this command prints, with nothing before it and nothing after it:

```sh
sh '<plugin root>/scripts/run.sh' fold_report.py hand-back '<run folder>' --before <n> --after <n>
```

Run it with your shell tool, single quoted. `--before` and `--after` are the package counts of your first and last package list
reads. It prints five lines: the packages before and after, the acts by kind, the rows re-homed
and the Questions, that `phase: packages folded` is on the
ledger, and the report's path. A refusal names one thing wrong with a line you wrote: fix that
line and run it again, never hand-assemble the hand-back instead.

## What you never do

- Talk to the user. Your hand-back goes to the lead, which does the talking.
- Write `belongsToTrade` on a row a fold or a move leaves where it is: the rows keep their trade.
  A row moves only by the re-home above, where its trade is wrong.
- Read a drawing page whole, or record a scope item. You read a manual section's first page with
  `get_page_text` for its Part 1 summary, and nothing more of the set.
- Move work the estimator placed, by his own word, back to where a default puts it.
- Append to the ledger in recheck mode, or anything to it in fold mode but the one
  `phase: packages folded` line, last.
- Put a package list, a row, or a page's text in your hand-back. They are on the record, and the
  acts are on your report.
