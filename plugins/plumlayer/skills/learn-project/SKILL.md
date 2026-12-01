---
name: learn-project
description: >
  A cheap orientation pass, run by the plugin's orientation agent, over an uploaded set: reads
  project fields and sheets, takes a few bounded renders (cover, index, key plans), records cited
  facts, writes the project description, and drafts and creates the baseline trade-package split
  off the spec table of contents. Trigger on "learn the project", "orient on this set",
  "orientation pass", "/learn-project". Drives list_projects and the orientation agent, which
  writes with record_batch, update_project and solicitation_create_package. Does not upload
  drawings or run scope-run.
---

# Learn project: the cheap orientation pass (stage 1)

The first stage of a scope run. Before anything is read deep, one cheap pass over what's already
recognized builds the project's context: what it is, its systems, its scope areas, the shape of
the set, and what's missing, and it drafts and creates the baseline trade-package split off the
spec table of contents. Every later pass in the scope run gets this context instead of orienting
from scratch. It does not upload a drawing delivery (`drawing-upload`) or run any later stage of
the scope run (`scope-run`).

## On a chain from project setup

Arguments: $ARGUMENTS

You are on a chain when the arguments name a chain journal, or when the file
`~/.plumlayer/runs/setup/session-${CLAUDE_SESSION_ID}.txt`, the home directory written out, is
there: read it with the Read tool before your first step. Its one line is the journal's path. A
journal whose last line starts `ended:` is a chain that finished, and you are on no chain. On a
chain, read `${CLAUDE_PLUGIN_ROOT}/skills/project-setup/chain.md` before your next step, append
the journal lines it names for this skill as you go, and after a compaction pick up as its table
says before you repeat any call. Off a chain, pass over every sentence of this skill that starts
"On a chain".

## Running one level down

The pass runs in the plugin's `orientation` agent, never in the session that starts this skill,
and that agent hands the package split to the plugin's `package-split` agent, dispatched twice,
once to draft the split and once to create the packages, each dispatching the manual readers it
needs. The renders, spec page reads, package lists and package creates would otherwise stay in
the session the user talks to for the rest of it, and on a set of a few hundred sheets with its
manual they once filled most of that session. A user typing /learn-project, `project-setup`, and
`scope-run`'s orientation stage all start it the same way:

1. Know the project. `project-setup` and `scope-run` hand you its `projectId`. When a user typed
   /learn-project, call `list_projects` and confirm with the user which project record this
   orientation pass is for. If there is no project yet, hand off to `project-setup` first, the same
   way `drawing-upload` step 1 does, and dispatch nothing.
2. Dispatch the orientation agent with the dispatch below. Only where the user asked in this
   conversation for a new project description, add one line at its end, `Rewrite the description:
   yes`; without that line, the agent writes a description only into an empty field. Only where
   the user asked in this conversation for a new Structure, Phasing or Site Conditions row, add
   one line at its end, `Rewrite the rows: <each row the user asked for anew>`, naming those rows
   alone by their Overview names, separated by commas, such as `Rewrite the rows: Phasing, Site
   Conditions`; without that line, the agent writes a row only where it is empty. Where the
   Agent tool takes
   `run_in_background`, as in a headless session, send it `false`, as the dispatch does: the call
   is then the wait, because a headless session stops a background agent after ten idle minutes.
   Where the call comes back with an agent id instead, the agent's report arrives later as its own
   message: end the turn with one line naming what is running, and take the report when it
   arrives. Here its report is the summary. Wait by ending the turn and nothing else: no sleep, no
   shell loop, and no look at the summary file while the agent runs.
3. Read back only its summary. Never relay the agent's own wording to the user and never open the
   packet to retell it: what orientation learned is on the record, and the summary says where.
   Where the summary did not arrive in the message, its summary file is the summary: open that
   file rather than dispatching again.
4. Where the summary names a step as refused or not tried, leave it so. Never make the refused
   call yourself, in this session or through another verb, and never dispatch the agent again for
   it: the user hears in the closing report which call was refused, and decides.
5. On a chain, append `orient dispatch: <summary path> <time>` to the journal before the dispatch.
   Once you have read the summary, append one `refused:` line for each refused call it names, and
   `oriented: <time>` where it has no `stopped:` line and no step reads not tried. Project setup's
   step 6 says how the chain goes on from there.

The project folder is `<runs root>/<projectId>/`, where `<runs root>` is `~/.plumlayer/runs` with
the home directory written out: the folder `scope-run` uses, named for the project id and never for
the project's name, so two projects of one name never write over each other's packet or summary.

```text
subagent_type: plumlayer:orientation
run_in_background: false
Rules: ${CLAUDE_PLUGIN_ROOT}/agents/orientation.md. Where your instructions do not already carry the line
"Plumlayer helper rules: orientation.", read that file whole, in as many reads as it takes, and follow
it before anything else.
Project: <projectId>. Project folder: <runs root>/<projectId>/. Plugin root: ${CLAUDE_PLUGIN_ROOT}.
Summary: <project folder>/learn-project-summary.md.
Orient on this project as your definition says, write your summary to that path, then return it.
```

The orientation steps, 1 to 11, with their gates, are the agent's definition,
`agents/orientation.md` in the plugin's own folder, beside its `skills/` folder, and other files
cite them by those numbers: step 8 is the package split, whose sub-steps, step 8 sub-step 6 among
them, and defaults are in `agents/package-split.md` beside it. You never run a render, a page read,
or a package call of those steps yourself. An app that cannot start a helper at
all has no agent to dispatch: there, read that definition and run its steps 1 to 11 in this
conversation, exactly as it says, step 8 by `agents/package-split.md` as it says, and at step 11
tell the user what the block below says rather than returning a summary. There, the user's own
request in this conversation for a new project description stands in for the dispatch's
`Rewrite the description: yes` line at step 9, and the user's own request for a new Structure,
Phasing or Site Conditions row stands in for its `Rewrite the rows:` line at step 6.

The summary comes back in the shape the definition's "Your summary" section gives, counts and
named items only (Audience: agent; you word it for the user). Its first line is the counts, where
`questions` is the Questions raised and `packages drafted` the packages created this run:

```text
sheets seen <n>   index findings <n>   spec sections <n>   packages drafted <n>   questions <n>
```

<!-- user-facing -->
Where a user typed /learn-project, tell them, in plain terms, off that summary:
- **What was done**, each step of the pass as done, refused or not tried, so a refusal reads apart
  from a step left out: for each refused call, what it would have read or written, and for each
  step not tried, the refused call it needed or what stopped the run before it. A refused call is
  one the app running Plumlayer turned down, through its permission settings or the user's
  answer, and every other step still ran. Say that running /learn-project again once that call is
  allowed fills the address, the Phase, the Project Type, the Total Area, the Units, the contacts, the
  description and the Structure, Phasing and Site Conditions rows only where they are still
  empty, and adds only the packages,
  and the sections, trades and site conditions on a package, that are missing; that it can add
  what it newly reads to the scope areas, the set shape and the work the manual leaves out,
  keeping what they already say; and that where the drawings state both the structural system
  and the floor counts, it writes the building's structure and floor counts again from them over
  what is there.
- **What was read**, the project's identity, which of the facts project setup filled were present,
  the disciplines covered, whether the project manual's table of contents was read, and any read
  or write that failed.
- **What was learned**, by kind: structure, phasing, site conditions, scope areas, set shape. Name any value already
  on the project that you left as it stands, and any you replaced, with who wrote it. Where a
  Structure, Phasing or Site Conditions row they did not ask for anew was left as it stands, say
  they can ask for a new one written from the documents; where they asked for a new one and the documents state nothing for
  it, say so, and that they can rewrite the row on the Overview themselves.
- **What was filled on Overview** from the cover sheet and title blocks, with the sheet, each firm
  and person put on the contacts among it; each firm added to the Network, given a type or given a
  detail; each person added to a firm or given a detail; and anything a sheet states that you left
  off, and why.
- **Phase, Project Type, Total Area, Units and Market**, each by name: filled, with the sheet it
  was read from; already set, and left as it stands; left blank, with why (the set does not state
  it, no choice on the company's list fits it or more than one does, two pages give different
  figures); not read, because a call it depends on was refused; or not written, because its call
  was refused. Orientation never fills Market, because the company has no list of markets to pick
  from; a market a person already entered is named as already set. Status is the user's own to
  set.
- **What the index check found**, or that it hasn't run yet for this set, never silent on which.
- **What was recorded**, how many facts, and any Question raised for a disagreement between
  documents or for a material or condition the set leaves open. What was recorded is the project's working context now, carrying your name and its
  citations; anyone who changes a value later replaces it.
- **The package split**, in these words: "I split the job into N packages; here they are. Change
  any of them on the site or tell me and I will redo it." Then name each package created, off the
  summary's `packages created:` line, then the packages already on the project, by name,
  each package a supplier furnishes with the package that installs its items, each default used
  with the package that follows it and that the user can change any of them in chat, any package
  with no catalog trade and so not created, how many of the manual's sections outside Divisions 00
  and 01 are placed on a package out of how many the manual has (or that the count is incomplete),
  each section placed from its title alone by its number, each section whose item the catalog has
  no trade for with the package it went on, and each section left on no package with what stopped
  its placing. No approval is collected.
- **The structure**, the sheet that grounded the system and the sheet that grounded the floor
  counts when it was filled, that it was left blank and which half the set does not state, or
  that its write was refused.
- **The description**, whether one was written into an empty field, rewritten as they asked, or
  left as it stands because one was already in place, or that its write was refused. Where one was
  left as it stands, say they can ask for a new one written from the documents.
- **Where the packet landed**, the full path.
- **What a person should look at**, the facts recorded, visible on plumlayer.com with the page each
  one was read from, and any Question raised for a disagreement between documents or for a
  material or condition the set leaves open.

Close by saying orientation is done and everything it made is on the project record. Where a call
was refused, name in the same sentence each step still undone because of it.
<!-- /user-facing -->
