---
name: project-setup
description: >
  Set up a new pursuit end to end: create the project, seed the facts only you carry, read the
  drawings and the project manual in, orient and draft the baseline packages, and, when you say so
  at the start, go on to build the scope list. Trigger on "set up this project", "new project",
  "start a new bid or pursuit", "/project-setup". Drives create_project, record_batch, and the
  drawing-upload, learn-project and scope-run skills in full. Does not prepare the invitations
  (prepare-invitations), read sub proposals (bid-intake), or place takeoff measurements (takeoff).
---

# Project setup: stand up a new pursuit, end to end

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

Run only Plumlayer's own steps and the other commands these rules write, and never start Python, Node.js, jq, awk or sed, inline or from a file you wrote: an estimator's computer may not have them. Find, count or read part of a file with a text search or your app's tool for reading files. Where a Plumlayer answer comes back saved to a file because it was too large, ask again with a smaller `limit` and page with `offset`; where it cannot come smaller, run `files.py rows` through `run.sh` on it, naming a new file in the Plumlayer runs folder and the fields you need, and read that file. Send a row's name or description as written: the record refuses one over its bound, and you shorten it then.

A Plumlayer project has one project record, the cloud, entry-based model of that project as it
currently stands. This skill stands the pursuit up: it creates the project, puts what the user
knows (or can hand you in a file) into Overview's own fields and into **cited entries**, reads
the drawing delivery and the project manual in, and orients on what came back.

> **Doctrine (binds every step):** you read and judge; deterministic tooling grounds; nothing leaves
> unsigned and nothing enters untraced. What you seed here takes effect right away as the project's
> starting frame, credited to the user with your citation, and its source is what someone *told
> you*, not a drawing you read. When the drawings and specs are read later, an empty field is
> filled from them, and a sheet that says something different from what the user gave is named to
> the user, never written over it. Cite every entry, never invent a fact, and
> name what's uncertain to the user rather than seeding it.
>
> **Confidentiality:** project specifics live in the runtime and in the user's own scoped cloud project record
> (project isolation + private bucket + RLS), that's fine. They must never land in tracked or
> committed plugin/repo files.

---

## On a chain from project setup

Arguments: the words this skill was started with, if any.

You are on a chain when the arguments name a chain journal, or when the file
`~/.plumlayer/runs/setup/session-none.txt`, the home directory written out, is
there: read it with your app's tool for reading files before your first step. Its one line is the journal's path. A
journal whose last line starts `ended:` is a chain that finished, and you are on no chain. On a
chain, read `<plugin root>/skills/project-setup/chain.md` before your next step, append
the journal lines it names for this skill as you go, and after a compaction pick up as its table
says before you repeat any call. Off a chain, pass over every sentence of this skill that starts
"On a chain".

## Where this sits (read this before you start asking questions)

A skill is a step; what a user runs is a process. This skill is **New pursuit**, and it runs it end
to end: the shell, the seed facts, the delivery read in, and the orientation pass. Step 2 asks once
whether to build the scope list once the set is in. On yes, this same session goes on into the
scope run, its own skill (`scope-run`), as step 7 says, and on to the scope run's closing report;
on no, this skill ends at its own report, and the scope list is built later with `/scope-run`.
Getting the invitations ready is its own step too (`prepare-invitations`), callable any time after
setup; it does not wait for the scope run. When new paper arrives later (a bulletin, an addendum,
a re-issue), that is a different process and its first step is `drawing-upload` on its own.

**The load-bearing consequence, don't interrogate for what the set is about to tell you.** Almost
everything about a project is read off the drawings later in this same session, cited to the
sheet it came from. A user answering from memory gives you a restatement of what someone recalls;
a cover-sheet / title-block read gives you the value printed on the drawing, and fills the field
minutes later when it is still empty. A guess written now holds the field, and the read can only
name the difference to the user. So asking the user to guess the project type, the engineers, the
trades, or the square footage isn't just slow, it puts a recalled value where the printed one
belongs.
<!-- user-facing -->
Ask
only for what no drawing will ever carry; for the rest, say "I'll read that off the set next" and move
on.
<!-- /user-facing -->

**One turn, start to finish.** With the drawing set and the project manual in hand, and the user able
to answer the few ask-now questions, this skill should run start to finish in one turn. Ending the
turn to ask something in prose is the failure mode to avoid. The stop points inside `drawing-upload`
and `learn-project` are unchanged, and they are the only reasons to stop this session early. On a
chain the rule runs on through the scope run: no turn ends with nothing running, except at a stop
`chain.md` names or once the scope run's closing report is given.

---

## 1. Preflight

1. **Confirm the account.** Call `whoami`. State which account the project will be created under.
   Where your client loads a verb's schema before its first call, load `whoami`'s now and each
   later verb's when you are about to call it, that verb alone; never load a batch of verbs for
   steps you may not reach, such as this step's existing-project reads on a new project, or
   `record_batch` and `ask_question` before step 4 has a fact to write.
2. **Load user defaults (optional).** Read `~/.plumlayer/operator.json` if it exists (written by
   the `setup` skill), use its `defaults` to pre-fill and avoid re-asking. If it's missing and the
   user wants personalization, suggest running `/setup` first (optional, not required).
3. **The client and the helpers.** Run `codex --version` with your shell tool and
   keep the line it prints, or `not found`. Then run
   `sh '<plugin root>/scripts/run.sh' --ready` with your shell tool, single quoted, with a timeout of
   ten minutes, `<plugin root>` the plugin directory `<plugin root>` names, written out; the
   first time on a computer it fetches what the helpers run on, and it prints `ready`. Both run
   while the user is here, so any question the client asks about them comes up now. Step 2's look
   at the set and its scope list question need both: a version below 0.154.0, or anything but
   `ready`, leaves them out, and you say in one line that Codex needs updating first, or
   give the helper's last line as it stands. A version not found leaves them in, and the scope
   run's closing report names it.
4. **A chain an earlier session left.** Only where the pointer path in the section at the top of
   this file names a session id, which the app fills in; where it names `none`, skip this item
   and take no journal over. Where that section finds this session on no chain, look
   for a chain an earlier session stopped, before anything else:
   a text search, path `<runs root>/setup`, glob `*/journal.md`, output as content, pattern
   `^(folder|ended): `, `<runs root>` being `~/.plumlayer/runs` with the home directory written
   out. A journal whose `folder:` line names the folder this session started in, with no `ended:`
   line, is one an earlier session stopped; where several are, take the newest folder. Then say so
   in one line, write this session's pointer to that journal, append a `session:` line as
   `chain.md` says, and pick up as its table says, never at the existing-project stop below. No
   other skill of the chain takes a journal over this way.
5. **The project may already exist.** Call `list_projects`. When the project the user names is
   already there, create nothing. Read where they are and tell them, then stop:
   - `list_drawing_deliveries(projectId)`: which deliveries are registered, if any.
   - `search(projectId, predicate: "appearsOnPage", limit: 1)`: whether any sheet has been
     recognized yet.
   - `search(projectId, predicate: "inDivision", limit: 1)`: whether a project manual has been read.
   - `solicitation_list_packages(projectId, limit: 1)`, reading `total`: whether the baseline
     packages exist.
   - `search(projectId, subjectPrefix: "scopeItem:", limit: 1)`, reading `count`: whether the scope
     run has produced anything.
   Each read is a count, never the rows: this branch only says where the project stands.
<!-- user-facing -->
   Say where the project stands and what the next step is, in plain terms: the set is in and sorted
   by type but nothing is scoped yet, or a delivery is registered but was never read, or nothing has
   been uploaded at all. This branch reads and reports; it writes nothing and creates nothing.
<!-- /user-facing -->
   If the user genuinely wants a second, separate project rather than to carry on with this one,
   confirm that with them before creating it.

---

## 2. Ask for what only the user carries

The goal is a named shell plus only the facts the drawings won't supply, not a complete project
record. Never invent a fact. Mark each one `confirmed`, `uncertain`, or `conflicting` as you go.
A confirmed fact is written in step 4, into its Overview field or as a record entry. An
uncertain one, where the user is unsure or a document is unclear, is not seeded and is not a
Question: when it is one of the ask-now facts below, put it forward in that group; otherwise name
it in the closing report as left unseeded, and why. A conflicting one, where two handed-over
documents disagree, is not seeded either: it becomes one Question with `ask_question`, cited to
both documents, and only when it meets the standard. A Question is about the project, never about
a Plumlayer failure; a tool problem in this interview is reported in the conversation, not raised
as a Question. Question text is plain estimator words, and every Question meets the standard the
`ask_question` verb states: a title, a citation for every place it names, and only what is worth
the design team's time. Its first sentence is the ask, written as the answer to confirm where the
set points to one ("Please confirm X and not Y") or as the value to provide where it does not, and
it asks one thing; finds share a Question only where one answer settles them all. It gives only the
values that conflict, each in plain words and never as the set's words copied out in quotation marks, one short line per source where three or more disagree, and leaves to its
citations what they show, with no recital of a section's contents; it names each item once, in the
words the cited sheet uses, with no clause re-describing what that sheet shows or where the item
is; a sentence names at most three tags, only the ones with the problem; a parenthesis holds a
short qualifier, never a sentence; every sheet it names is one of its citations, boxed on the entry
it names there, and cited as the whole sheet only where the point is that the sheet lacks it or no
line of the page's read carries the entry; a sheet the set lacks is cited at the spot that names
it; and it carries no colon without the list it announces, no sentence repeating the title, and no
sentence on why we need the answer.

### Ask now vs. defer to the read (the triage that keeps this short)

**Ask now, user-only facts no drawing carries.** Even these: *offer, don't interrogate*, accept
"skip" freely.
- **Project name** *(required)*, the user's working name for the pursuit.
- **The drawing delivery and the project manual**, asked for together, in one breath: where the
  drawings are, and whether a project manual / spec book came with them. Give the one-line reason:
  the baseline package split anchors on the spec table of contents, so a manual handed over now
  saves re-running the split later. Local paths are all you need here; step 5 does the upload.
- **Whether to build the scope list once the set is in**, where "A look at the set before the
  group" below runs, with yes recommended.

**Never asked: procurement**, how the owner buys the job (a hard bid, a negotiated job). Never put
it to the user, and never offer the company's `owner_process` choices or a saved delivery method
default. When a document the user handed over with the set (an ITB, an RFP, a bid form) states how
the owner buys the job, you fill it from that document in step 4, the closing report names the
document and page, and the user corrects it on Overview if it is wrong. When the user says it
unasked, step 4 fills it as said. Otherwise the field stays empty for the user to fill on
Overview, and the closing report says nothing about procurement. The contract form (`contract_type`) is not asked; it is filled in step
4 when the user says it or a document states it, and otherwise the closing report says nothing
about it either.

Anything the user volunteers beyond this, an exclusion, a date, a strategy note, is still written
per step 4, but nothing of the kind is asked for.

**Defer to the read, do NOT interrogate.** Step 5's orientation pass reads these off the set:
it fills an empty address, project type and the firms on the contacts from the cover sheet and
title blocks, and the upload produces the set inventory. Note in one line that you'll read it,
then move on:
- Project **type** (cover sheet + index).
- **Parties** beyond any the user volunteers, owner, owner's representative, architect, structural EOR, MEP / civil engineers
  (title blocks + cover stamps). If an engineer is stamped nowhere, that's an upload-time finding / RFI,
  not an interview question.
- **Location** (cover sheet).
- The **drawing-set inventory**, which issues exist and their dates (the drawing index *is* this;
  the registration and recognition in step 5 produce it).

**Size** (gross area, floor and unit counts) is read off the set during orientation where a sheet
states it. Never ask for it; when the user volunteers it, step 4 records it.

### How the ask-now questions are put

Run, or stop and report; never create a consent step. The user's decisions in this skill are the
ask-now set above and nothing else. Ask them once, conversationally, in one short group. Where
you already hold an answer, put it forward as the answer with its source named (the profile, a
document they handed you, a cover sheet you can see), so the user corrects it rather than composes
it; a pre-filled answer is how their own context earns its keep. Only `name` is required;
everything else is "skip if you don't have it handy." Everything else this skill does is its own
work, recorded with who did it and when, and editable on plumlayer.com: never ask whether to proceed with it,
never ask the user to confirm a summary of what you are about to do, and never put your own next
step to them as a choice. The one exception is the scope list question in that same group, which
is how the user decides whether this session goes on into the scope run. Do not reconcile the user's saved defaults against this project here.
Package and trade-fit decisions belong to `scope-run`, not this step.

Put the ask-now group as a single choice question through the client's choice-question tool where
one exists (Codex offers one, `request_user_input`, only in its plan mode): one question per fact, each
with the held answer as the first, recommended option and its source named, plus a skip option. A
choice question keeps the turn alive; a prose ask ends it. Where the client has no such tool, ask in
prose with the default stated in the same shape. The starter-file offer (Mode B) is one more
question in that same group, "yes" recommended, never a separate prose ask.

### Mode A: interview (the ask-now set only)
When the Mode B look below finds nothing: ask the group above, pre-filled from user defaults
(`~/.plumlayer/operator.json`), and move on.

### Mode B: read what they already have (preferred when docs exist)
Being started in a folder, or being pointed at one, is a hand-over: the user put you there on
purpose, and what is in it is theirs to give. When the opening message names no path, look through
the folder the session was started in, a few levels down (three is enough), for the drawing set,
the project manual and any bid invitation (an ITB, an RFP, a bid form): PDFs, a drawings or specs folder, a project manual. Never look above that
folder, into siblings, or elsewhere on the machine, and never into a folder the user named as
somewhere else. Say nothing about the search itself.

Check whether the folder already holds `CLAUDE.md` or `AGENTS.md`, and check
`~/.plumlayer/operator.json` for `instructions.scaffold == "declined"`. If either is true, the
instructions offer below is off: offer nothing, write nothing, and never mention the offer, the
profile setting, or that you skipped it.

Otherwise, fold one more offer into this same ask, so it stays one question group, not a second
consent step: the folder has no standing instructions telling an agent how to work in it, a short
starter file means you behave the same way here from the first prompt of every future session and
never reorganize project files on your own, and the file carries no project specifics, so writing
it into a git repo is safe.
<!-- user-facing -->
Example choice-question content, once the drawings and manual are found: project name, pre-filled
from the folder name or a cover sheet / ITB found with the set when one names the job, otherwise a
short free-text entry; and, in the same group, "Write a short starter file so I work the same way
here every time?" with "yes" recommended. When the folder also holds files beyond the drawings, the
manual and any bid invitation (bid tabs, a budget), one more entry in the same group: "Also found
<files> here, use them too or leave them?" with "leave them" recommended.
<!-- /user-facing -->
The drawings and the project manual found are never put to the user as a question: they are named
in the question's framing as what will be uploaded. A bid invitation found with them (an ITB, an
RFP, a bid form) is not put to the take-or-leave question either: read it before the ask, as the
end of this step says. The choice group holds the project name (pre-filled when a held answer
exists, otherwise a short free-text entry), the starter-file offer, when other files exist, that
one take-or-leave question, and, where the look below runs, the scope list question: four at most.
Procurement is never in the group. The one ask with no held answer, when nothing at all is found,
is the exception the one-turn rule allows: a plain request for the drawings' path; the look and
the cover read run once the path comes back.

### A look at the set before the group

The group carries the scope list question only where preflight 3 left it in and the pointer path
in the section at the top of this file names a session id, which the app fills in. Where it names
`none`, leave out the question and the lines above it, and run as before. Before
the group, once the drawings and the manual are found:

1. Make this setup's folder, `<runs root>/setup/<stamp>/`, `<stamp>` the last word
   `sh '<plugin root>/scripts/run.sh' files.py now` prints, with
   `sh '<plugin root>/scripts/run.sh' files.py folder '<setup folder>'`.
2. Measure every PDF found, the drawings and the manual, with one run, single quoted:

   ```sh
   sh '<plugin root>/scripts/run.sh' pdf_look.py look '<file>' '<file>' --out '<setup folder>/look.txt'
   ```

   It prints one line per file, with its page count and how Plumlayer sorts it once uploaded, and a
   total line. Read those lines and nothing else.
3. Take the drawings' cover and index pages out into a small file of their own, so they can be
   read whatever the size of the drawing file. The drawing file is the one whose name says cover,
   general or index, or else the first drawing file in name order. Run, single quoted:

   ```sh
   sh '<plugin root>/scripts/run.sh' pdf_look.py pages '<drawing file>' 1 2 --out '<setup folder>/cover.pdf'
   ```

   It prints one line. Where the line starts `took out pages`, the file to read is
   `<setup folder>/cover.pdf` (Audience: agent, read by the sheet checker; the user hears of it
   only through the lines item 4's dispatch returns), and the pages to read are only the ones the
   line names before `of`, under the same numbers: pages 1 and 2 for `took out pages 1, 2 of 40`,
   page 1 alone for `took out pages 1 of 1`. Where it starts any other way, the file to read is the
   drawing file itself, pages 1 and 2, or page 1 alone where item 2's line gives that file one
   page. Never put the pages anywhere but the setup folder.
4. Send one sheet checker over the cover and index, so no page lands in this conversation. Write
   `<setup folder>/cover-pages.txt` with your app's tool for writing files, one line for each page item 3 names to
   read, in the line shape `drawing-upload` gives a local PDF, `<local path>` the file item 3 names
   to read. For pages 1 and 2:

   ```text
   local | <local path> | 1 | none | none | local cover | none
   local | <local path> | 2 | none | none | local cover | none
   ```

   Then dispatch it, with `lines 1-1` in place of `lines 1-2` where the file holds one line:

   ```text
   spawn_agent: the sheet-checker helper, model gpt-6.2-sol, reasoning_effort medium,
   fork_turns none, task_name <a new name of lowercase letters, digits and underscores> (where
   spawn_agent refuses that model, start it with no model)
   Rules: <plugin root>/agents/sheet-checker.md. Where your instructions do not already carry the line
   "Plumlayer helper rules: sheet-checker.", read that file whole, in as many reads as it takes, and follow
   it before anything else.
   Project: none. Mode: pages.
   Delivery: none, label none, issued none, sequence none, issue none.
   Jobs: none, a local file has no fileId.
   Pages file: <setup folder>/cover-pages.txt lines 1-2.
   Index pages: none.
   Since: none.
   Upload folder: <setup folder>. Plugin root: <plugin root>.
   Report: <setup folder>/reports/cover.md.
   Check your unit as your definition says, write your report to that path, then return it.
   ```

   Start it as the template's first line says, its other lines its message, and say "Looking over
   the set." Then wait for its final answer with `wait_agent`, `timeout_ms` 3600000, calling it again each time it returns before that answer has arrived. Its final answer is the report. Read only the report's `files:` line, and
   put the group to the user once it is in.

<!-- user-facing -->
Above the group, a few short lines, never a paragraph, off those two reads alone. For example:

```text
Here is what you handed me:
- Drawings: 512 pages in 3 files, with architectural, structural, plumbing, mechanical, electrical and civil sheets
- Project manual: 1,148 pages
- The job: a four-story, 96-unit apartment building over a parking garage
```

Where the look left some files' pages unknown, say "Drawings: <k> files; the page count comes once
they are uploaded", giving the pages of the files it counted. Where the cover's pages print no
index, drop the disciplines. With no manual, say "Project manual: none found here". Where the
cover was not read, leave the job line out; never fill it from the folder name.

The question, in the same group as the name:
- Header: "Scope List". Question: "Build the scope list once the set is in?"
- "Yes (Recommended)": "I upload the set, sort the sheets, draft the packages and build the scope
  list in this session. It takes several hours. Keep this computer on and awake until it
  finishes."
- "No": "I stop once the set is in and the packages are drafted. Build the scope list later with
  /scope-run."
<!-- /user-facing -->

When the user says to use the other files, each is a handed-over document, read as the end of this
step says: seed what it plainly states, cited to it, and pass any that belongs to the drawing
delivery or the project manual (an addendum, another volume) to step 5 with the rest. A file that
carries neither, a bid tab or a budget, is named in the closing report as read with nothing
seeded. Left, nothing reads them.

The drawings and the project manual are the job, and step 5 uploads them. Never walk above the
folder you were handed, into siblings, or into a folder you merely happen to be running in when the
user named a different one.

**If they accept the starter file,** write the scaffold below, verbatim, to whichever file the
client actually running this session reads: `AGENTS.md`, unless Codex reads another file in its place. Write exactly one
file, never two.
<!-- user-facing -->
Say in one line what was written and where, and that it is theirs to edit.
<!-- /user-facing -->

```
# Project instructions

This folder is the working directory for a construction project.

## Project files

Project drawings, specifications, addenda, estimates, bids, correspondence,
and other records may be stored in this directory and its subdirectories.
Use the actual project documents as the source for project-specific facts.
Do not infer contractual requirements, scope, pricing, or document precedence
from these instructions.

## Plumlayer

This project may be connected to Plumlayer.
Use the Plumlayer tools when they provide structured project information or
construction-specific capabilities that are more appropriate than manually
processing files.
When citing drawings, specifications, or other project records, preserve the
source reference whenever possible.

## Working behavior

Inspect available project context before asking the user to provide information
that may already exist in this workspace or in Plumlayer.
Do not modify, delete, rename, or reorganize project files unless the user
explicitly requests it.
```

**If they decline,** merge `{"instructions": {"scaffold": "declined"}}` into
`~/.plumlayer/operator.json` with your app's tool for writing files, the home directory written out, preserving
every other field already there. If the file doesn't exist
yet, write it fresh, carrying only `instructions.scaffold` and `_meta` (version 2), so the next
setup does not offer it again either.
<!-- user-facing -->
Say in one short line that you won't offer it again.
<!-- /user-facing -->

### On yes to the scope list

In this order, all before you tell the user they can leave, so nothing after that line waits on
them:

1. Write the starter file where they accepted it, and the declined setting where they declined,
   as above.
2. Read the other files where they said to use them, as above.
3. Read `chain.md` beside this file. Write the journal at `<setup folder>/journal.md` with its
   first lines, `folder:`, `session:`, `asked:`, `client:` and `look:`, then the pointer, as it
   says.
4. Tell the user they can leave, in one line:

<!-- user-facing -->
"You can leave now. I'll keep going until the scope list is built, and the report will be here."
<!-- /user-facing -->

Then go on to step 3 in the same turn. On no, write no journal and no pointer, and run as before.

Reading a document they handed you is not interrogation, it's the high-value path. Good sources:
- An **ITB / invitation-to-bid** or project summary → name, type, parties, key dates.
- A **drawing index** the architect or the transmittal supplied (a drawing list in the ITB, a
  transmittal sheet) → the set inventory + disciplines.
- A **spec TOC** → divisions/trades in scope.

Seed what a handed-over document plainly states, cited to that document (it is the entry's
source, never a bare fact), and say what you seeded from where. Do not ask the user to confirm a
fact the document states. Anything the source leaves unclear is `uncertain`, and anything two
sources disagree on is `conflicting`; neither is ever a seed, and each is handled as the top of
this step says. Defer the gaps to the read rather than interrogating for them. A bid invitation
found with the set (an ITB, an RFP, a bid form) is read before the ask, so what it states fills its
fact in step 4.

---

## 3. Create the project record shell

Call the `create_project` MCP tool with the confirmed `name` (required) and optional
`description`. Capture the returned `projectId`: every write in step 4 below is scoped to
it.

> **Fallback if `create_project` isn't available** (older plugin/server without the verb): ask the
> user to create the project on plumlayer.com (one click), then call `list_projects` and resolve
> the new `projectId` from the list. The rest of the skill is unchanged.
>
> **If the client refuses the call** (its permission check, or the user declining it), nothing was
> created: say so, quote the refusal, and stop. Never send the write again in another shape or
> through another verb; once the user allows it, `/project-setup` starts over from step 1.

<!-- user-facing -->
Confirm back to the user: "Created project **<name>** (`<projectId>`)."
<!-- /user-facing -->
One project = one project record. On a chain, append `project: <projectId> <time>` to the
journal.

---

## 4. Fill Overview and seed the rest

A confirmed fact Overview has a field for goes into that field, through the same verb a person's
edit on Overview goes through, and reads as the user's own write. The rest are record entries.
An uncertain or conflicting fact is written to neither (step 2), and every fact written has a
source: what the user said, or a document they handed over. The fields keep who set them and when,
not what from, so the closing report names where each field's value came from.

### Overview's fields

Fill only what the user said or a handed-over document states; a sparse project is the correct
early state.

- **Project type, procurement, contract.** Call `list_project_options` once here. For each fact
  given,
  pick the option on its list (`project_type`, `owner_process`, `contract_type`) whose label
  plainly names what was given, and send the picked ids together:
  `update_project(projectId, projectTypeId, ownerProcessId, contractTypeId)`, only the ones
  picked. When no label plainly names what was given, leave that field empty and name the fact and
  what was given in the closing report. Never create an option, and never pick a near match: a
  contract given as "design-build" against a list of Lump sum, GMP and Cost plus fills nothing.
  Procurement is given only by a handed-over document that states how the owner buys the job, or
  by the user saying it unasked, never by a saved default. Where neither gives it, leave
  `ownerProcessId` out and say nothing about procurement in the closing report.
- **Phase.** Where the user names the phase the number is for, pick the option on the `stage`
  list of `list_project_options` whose label plainly names it and send
  `update_project(projectId, stage: { optionId: "<that option's id>", source: { asked: "<the
  user's words>" } })`, with `replaces` left out, since the project step 3 created holds no
  phase. The phase history keeps the user's words as where it came from. Never ask for the phase,
  and never take it from the name of a drawing set or a file. Where only a handed-over document
  states it, leave it to orientation, which sets it from the cover sheet or a title block with
  the sheet cited. Where no label plainly names what the user gave, leave it empty, raise no
  Question for it, and name it in the closing report with what was given.
- **The address.** `update_project(projectId, location: "<the address as given>")`, in the same
  call when the options went out together.
- **The owner's bid date.** The day the bid is due to the owner:
  `set_project_date(projectId, kind: "owner_bid", onDay: "YYYY-MM-DD")`, with `atTime` (`HH:MM`, 24-hour) only
  when a time was given, and always with its `timeZone`; a time whose zone nobody stated and the
  address does not settle is left off and named in the closing report. A date given only for
  subcontractors' bids is not this one: leave it for `prepare-invitations`, which asks for it.
- **The owner, the owner's representative, the architect, the engineers.** Each goes on the
  project's contacts as a firm from the Network, the owner first. What a firm is on the job is its
  type in the Network, so the owner is the firm typed Owner, and the owner's representative is
  typed Consultant, never Owner. A representative that is the owner's own firm is that one firm,
  and any other representative the Network already types Owner stays off, whether or not the
  owner went on, named in the closing report. For each firm named:
  1. Find it: `directory_list_companies(sameNameAs: "<the firm's name as given>")`, which reads
     past capitals, punctuation, spacing and company endings. One company in `companies` is that
     firm, unless what you were given names a state other than the one that company holds; a blank
     state on either side, or another city in the same state, is still the firm. Several in
     `companies`, that one company in another state, or none in `companies` with any in
     `nearMatches`: leave the firm off and name it in the closing report; never pick one. None in
     either: the firm is not in the Network.
  2. Its type and details: `directory_list_company_types` lists the account's types. Take the one
     whose label plainly names the role (Owner for the owner, Consultant for the owner's
     representative, Architect for the architect, Engineer for a structural, MEP or civil
     engineer), as the list spells it. A firm not in the
     Network is added with `directory_add_company(name, vendorKind: [<that type>], phone, website,
     address1, address2, city, state, zip)`, each detail only as the user gave it or a document
     prints it. Where that verb refuses, the refusal names the firms of that name: read them as
     step 1's answer. Send `differentFrom` only when the user says it is a different firm. A firm
     already there is read with `directory_get_company(companyId)`. Without that type it gets the
     type beside the types it has, `directory_update_company(companyId, vendorKind: [<its types>,
     <that type>])`, since `vendorKind` replaces the whole list. The same verb fills `phone` and
     `website` when each is blank. It fills the blank parts of the address (`address1`,
     `address2`, `city`, `state`, `zip`) when every part the firm holds matches what you were
     given; where a part differs, the whole address stays as it is. A detail it holds that differs
     from what you were given stays, and the closing report names both. When no type on the list
     names the role, the firm goes on with the types it has, and the closing report says so; never
     add a type to the list.
  3. Put it on: `project_set_design_team_company(projectId, companyId)`, the firm alone.
  4. Its people: each person the user names at the firm, or a document lists in the firm's entry,
     as that firm's own person, with an email or a phone beside the name. Someone printed near a
     firm's name, whom the document does not show as working there, stays off, as do a person with
     neither an email nor a phone and a general address such as `info@`, unless the user named
     him. Read the firm's people from `directory_get_company`:
     - The same email, in any capitals, is the same person.
     - Failing that, one person with the same whole name, read from `fullName`, or from
       `firstName` and `lastName` where `fullName` is empty, is the same person, unless he holds
       an email and you were given another.
     - Several with that name, or that one with another email: leave the person off and name him
       in the closing report.
     - Nobody by that email or name: someone new.

     Someone new is added with `directory_add_contact(companyId, fullName, title, email, phone)`,
     with `receivesBidInvitations` left out. Someone already there gets only a blank `title`,
     `email` or `phone` filled with `directory_update_contact(contactId, ...)`; a value he holds
     that differs stays, and the closing report names both. Then
     `project_set_design_team_company(projectId, companyId, add: [contactId])`.

### The facts recorded as entries

Map the remaining confirmed facts to entries and record them. Prefer the `record_batch` MCP tool,
one call with
`projectId=<the new project>` and an `entries` array of all the confirmed-fact seed entries (it's
atomic: one bad entry rejects the batch and names the index). **Fallback:** if `record_batch` isn't
available (older server), call the `record` tool once per entry, batched in parallel (many per
message).

**Entry shape** (matches the entry atom: `subject — predicate — value` + evidence):
- `sourceInstrument` = `project-setup-interview` (interview) or the uploaded file name (read-in).
  This correctly marks the entry as low-instrument / user-asserted.
- `evidence` = `{ source: "<user-interview | filename>", method: "human", snippet: "<what was
  said / the source line>" }`.
- **Uncertain or conflicting fact:** don't seed it as an entry. An uncertain one is named to the
  user; a conflicting one is one Question cited to both documents, per step 2.

**What to seed** (skip any the user didn't give, never fabricate):

> At this point the table is often mostly empty, a sparse shell is the correct early state, not a
> failure. Seed only what the user volunteered or a handed-over document supports; the set read fills the
> rest. Never ask a question just to populate a row.

| Fact | subject | predicate | value |
|---|---|---|---|
| Size | `project` | `grossArea` / `unitCount` / `floorCount` | e.g. `42,000 SF` / `84` / `6` |
| Trade in scope | `project` | `tradeInScope` | one entry listing every trade |
| Known set | `set:<id>` | `issueStatus` | `conformed` / `permit` / `bulletin-02` / … |
| Set date | `set:<id>` | `issueDate` | ISO date |
| Known exclusion | `project` | `knownExclusion` | one entry listing every exclusion the user named |

The project type, procurement, contract, address, owner's bid date and the firms on the contacts
are never recorded as entries; they go into Overview's fields above. Keep values literal and
sourced. Every entry carries a `sourceInstrument` and evidence, no exceptions.

On a chain, append one `left off:` line for each fact the closing report will name as not filled or
recorded, as you decide it, and `seeded: <time>` once this step's writes are done. A refused write
here is named in the closing report and the chain goes on.

---

## 5. Read the delivery in

Run the `drawing-upload` skill now, in full, with this `projectId` and the local paths the user
gave you in step 2. It owns the whole read: what kind of delivery this is, registration, the cloud
upload, sheet-number recognition, the pages the pass could not name, sheet typing, the project
manual's table of contents, and the reconciliation gate. Every gate in it applies unchanged.

- **Run it, don't restate it.** None of its steps are copied here, condensed here, or run partially
  from here. When a step in it calls for a decision, make that decision there, on its own terms.
- **Run it here, in this conversation.** Its questions are put to the user here and its jobs are
  polled here, so the user stays in the loop for the whole read and every report of a job's state
  is first-hand. The one part that runs one level down is the page reading it sends to its sheet
  checker, as its "Who reads the pages" says. Never hand a question or a job to an agent, and never
  answer its questions on the user's behalf in a brief so that an agent will not need them.
- **The context this skill supplies:** the `projectId` from step 3, so its step 1 lists no
  projects, and that this is the project's first delivery. What follows from that is stated once,
  in `drawing-upload` step 1b, the file that owns the rule.
- **Come back here** once it has emitted its closing report, and carry on at step 6.
- **On a chain**, start it with Codex's way of starting a skill (or its SKILL.md under `<plugin root>/skills/`, opened and followed) and the arguments `chain <journal path>; project
  <projectId>`. Its questions to the user are then only its stops; everything else it would ask
  it settles as its own "On a chain" sentences say and names in its closing report.

---

## 6. Orient and draft the baseline packages

Run the `learn-project` skill now, in full, then return here for the closing report. It runs one
level down: start it as its own "Running one level down" section says, handing its orientation
dispatch the `projectId` from step 3, and read back only its summary. The orientation agent reads
the fields and facts step 4 wrote and the sheet inventory, takes a small number of bounded
renders, records cited project-level facts, and drafts and creates the baseline trade-package
split off the spec table of contents; its renders, its spec page reads and its package calls stay
in that agent.

Its preconditions 1 and 2 (a project exists, the set is recognized) hold by construction on this
path: step 3 created the project and step 5 read the set in. If either check fails anyway, its
summary's `stopped:` line names it, and that is a real finding out of step 5, not a precondition
to wave through.

On a chain, start it with Codex's way of starting a skill (or its SKILL.md under `<plugin root>/skills/`, opened and followed) and the same arguments as step 5. Its summary decides how
the chain goes on: a `stopped:` line, or a step not tried because a write's count did not match, is
a stop as `chain.md` says, with no `oriented:` line; a step refused goes on, one `refused:` line
for each refused call, and the closing report names each; otherwise `oriented:` goes on and so does
the chain.

---

## 7. Report

Before the report, decide whether the job is going out to bid, from what this session already
holds and never from a new question. Any one of these is enough: the user called it a bid (a hard
bid, out to bid, a new bid); a document they handed over is an invitation to bid, a bid form, or
instructions to bidders; an owner's bid date was given or filled; or the project manual's
Division 00 carries bidding requirements, which one `search(projectId, subjectPrefix:
"specSection:00", predicate: "hasTitle")` shows (an invitation or advertisement for bids,
instructions to bidders, a bid form). With none of these, the close names the scope run alone.

<!-- user-facing -->
One closing report for the whole session, in plain terms. Read every count back from the record
rather than restating it from what an earlier step said:
- **Created:** project name + `projectId`.
- **Filled on Overview:** each field filled and where its value came from, what the user said
  or the document and page: the project type, procurement, contract, the phase, the address, the
  owner's bid date, each firm put on the contacts with the type it carries, and each person put on with his
  firm.
- **Changed in the Network:** each firm added to the Network, each firm already there that was
  given a type (Owner, Architect, Engineer) or a phone, website or address, with what was added,
  and each person added to a firm or given a detail.
- **Recorded:** how many other facts were recorded, broken down (size / trades / sets /
  exclusions).
- **Not filled or recorded:** each fact left off and why (the user was unsure, a document was
  unclear, no choice on the company's list names what was given, a firm the Network holds more
  than once, the one firm by that name in another state, a name that is only a near match of a
  firm in the Network, a firm or person holding a different detail, a person's name matching more
  than one person or one with another email, a time with no time zone),
  listed here in the conversation with what was given. These
  are not on the site, since nothing was written for them; this list is the one place they are
  named. Procurement and the contract form are on this list only where the user said one or a
  handed-over document states one and it could not be filled; a field nobody gave is not a fact
  left off, so never list either as left blank, nothing given or not stated.
- **The set:** the delivery that was read in, how many sheets were recognized, how many pages were
  read for a closer look, how many sheets carry a type and how many were left for a closer look, how
  many spec sections were found (or that no project manual came with it), and what the index check
  found.
- **Orientation:** off its summary, in your own words: each of its steps as done, refused or not
  tried, so the user can tell a refusal from a step left out, with each refused call and what it
  would have read or written, each step not tried with the refused call it needed or what
  stopped the run before it, and what running /learn-project once that call is allowed does, in
  the words the `learn-project` skill's closing report gives; what it learned,
  any Question it raised, the baseline packages that now exist by name, the ones it created and the ones already on the
  project (their count is `solicitation_list_packages(projectId, limit: 1)`'s `total`, which the
  two lists of names add up to), each package a supplier furnishes with the package that installs its
  items, each default used, how many of the manual's sections are placed on a package, each
  section placed from its title alone by its number, each section whose item the catalog has no
  trade for with the package it went on, and each left on no package with what stopped its
  placing, whether the structure and the description were written, what
  it filled on Overview from the cover sheet and with which sheet, each firm and person it put on
  the contacts, each firm it added to the Network or gave a type or detail, each person it added
  to a firm or gave a detail, anything a
  sheet states that it left off and why (a sheet that names
  something different from what the user gave is said here plainly), and where the packet landed.
  Name each of Phase, Project Type, Total Area, Units and Market in the words the
  `learn-project` skill's closing report gives: filled with its sheet, already set and left as it
  stands, left blank with why, not read because a call it depends on was refused, or not written
  because its call was refused. Orientation never fills Market, because the company has no list of
  markets to pick from; a market a person already entered is named as already set.
- **What a person should look at on plumlayer.com:** any Question raised for two documents that
  disagree, among the project's Questions; the fields filled on Overview, each carrying your
  name and the time; and the facts recorded, each carrying your name, the time, and what you read
  it from. What you filled and recorded is the project's starting frame now; anyone who changes a
  value later by hand replaces it, and a drawing read fills only what is still empty.
- **Next:** on a chain, say "Going on to the scope list now." and nothing more here; the offer of
  the invitations comes at the end of the scope run. Otherwise, when the job is going out to bid,
  offer `/prepare-invitations` as the next step in this same session: it reads the bidding
  requirements into the invitations in about a minute and does not wait for the scope run, and the
  user starts it by typing it now or any time later. Then name `/scope-run`, which builds the scope
  list. When nothing you hold says the job is going out to bid, say plainly that setup is done and
  name `/scope-run` alone.
<!-- /user-facing -->

On a chain, append `bid: <yes and the reason above, or no>` and `report given: <time>` to the
journal, then start `scope-run` with Codex's way of starting a skill (or its SKILL.md under `<plugin root>/skills/`, opened and followed) and the arguments `chain <journal path>;
project <projectId>`, in the same response as the report: the report is never the last thing
said in a turn on a chain.

---

## Gates (non-negotiable)

- **One turn, start to finish.** With the set and the manual in hand and the ask-now questions
  answerable, run this session to completion in one turn; only the stop points inside
  `drawing-upload` and `learn-project` end it early, and on a chain those of `scope-run` too.
- **Cite everything.** Every seeded entry carries `sourceInstrument` + evidence. No citation → don't
  seed it. An Overview field is filled only from what the user said or a document states, and
  the closing report names which.
- **Fill the fields, never a look-alike.** A project type, procurement or contract is an option on
  the company's own list whose label plainly names what was given, or the field stays empty. Never
  create an option or a company type, and never pick a near match or one of several Network
  firms.
- **Never invent a fact.** If the user didn't say it and no file shows it, don't seed it. An
  uncertain fact is named to the user and a conflicting one between two documents is one Question
  with `ask_question`; neither is silently resolved, seeded as fact, or dropped.
- **Seeds come from what the user told you.** They take effect as the starting frame, cited to what
  the user said. A drawing read later never writes over an Overview field the user gave; it names
  a sheet that disagrees. A recorded entry a later read replaces is named by it in `supersedesId`.
  Never present one as a fact read off the documents.
- **One project = one project record.** Always seed within the correct `projectId` returned by `create_project`.
- **An existing project is read, never re-created.** Step 1's branch reports where the project
  stands and ends there; it writes nothing.
- **The two sub-skills run in full, where each says.** `drawing-upload` runs in this conversation
  and sends its page reads to its sheet checker; `learn-project` runs one level down, as its
  "Running one level down" says, and its summary is all this session reads of it. On a chain,
  `scope-run` runs in full after them, in this conversation. None is restated here, run
  partially, or swapped for a shortcut through its tools.
- **Run, or stop and report; never create a consent step.** The user's decisions are the ask-now
  set in step 2, put once with a pre-filled answer and its source where you hold one, the scope
  list question among them. Nothing else is put to the user as a question or a confirmation. Procurement is never put to the user, and
  the company's procurement choices are never offered: step 4 fills it only from a handed-over
  document that states it, cited to that document and page, or from the user saying it unasked,
  and otherwise the field stays empty and the closing report says nothing about it.
- **Look inside the folder you were handed, quietly.** When no path was named, look through the
  folder the session started in, up to three levels down, for the drawing set, the project
  manual and any bid invitation; never above that folder, never siblings, never elsewhere on the machine, and never into a
  folder the user named as somewhere else. Say nothing about the search itself; what is found
  becomes the pre-filled answer in the ask-now question. Whatever is read is the citation of what it
  seeds.
- **Every count in the closing report is read back from the record**, never carried across from a
  sub-skill's own report or from memory.
- **Invitations are offered, never run from here.** `prepare-invitations` is named at the close
  when the job is going out to bid, at the end of the scope run on a chain, and this skill never
  starts it. Reading an invitation to bid in
  step 2 for the identity facts it fills (name, type, procurement, the owner, architect and
  engineers, the address, the owner's bid date) is this skill's; setting what the invitations go out under (labor,
  places, site visits and the project's other dates) is `prepare-invitations`'.
- **The instructions offer never overwrites.** Never write `CLAUDE.md` or `AGENTS.md` over one that
  already exists, never write either file without the user's yes, and write only the one file that
  matches the client running the session.
- **Data hygiene.** Project specifics may live in the cloud project record and in the user's cwd config; they
  must never be written to a tracked/committed plugin or repo file.
