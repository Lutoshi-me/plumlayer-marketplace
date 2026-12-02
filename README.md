# Plumlayer marketplace

Private plugin marketplace for the Plumlayer plugin. Plumlayer connects your Claude Code or
Codex agent to your Plumlayer project record, the cloud record of a construction project, and gives
it the precon workflow skills to work that record directly: upload and index drawing sets, build a
grounded scope list for the job, level sub bids, and place takeoffs, all from inside your agent
session.

## Setup: Claude Code

```
/plugin marketplace add Lutoshi-me/plumlayer-marketplace
/plugin install plumlayer@plumlayer
```

On first use of a Plumlayer tool, Claude opens your browser to authorize against your own
Plumlayer account (OAuth). After that, Claude can read and record entries on your own
projects, scoped to you; you never see anyone else's.

Plumlayer's own steps run on their own. They change files only in the Plumlayer folder on this
computer and send only to your Plumlayer account. Anything else Claude does works as it did before
you installed Plumlayer.

> If you already added the MCP manually (`claude mcp add plumlayer …`), remove it first
> with `claude mcp remove plumlayer` so the plugin's connector is the one in use.

## Setup: Codex

To run Plumlayer from Codex on your own ChatGPT plan, follow [Set up Plumlayer in Codex](SETUP-CODEX.md).
It covers installing Codex, Git on Windows, adding the plugin, signing in to Plumlayer, the two Codex settings a scope list run needs, and starting a project.

The rest of this section is for working on the plugin from a local checkout.

Codex uses the repo-local marketplace file at `.agents/plugins/marketplace.json` and the
Codex plugin manifest at `plugins/plumlayer-codex/.codex-plugin/plugin.json`. Codex installs its
own package, `plugins/plumlayer-codex`, built from the same source as Claude Code's (see
"Changing the plugin" below).

From a local checkout of this repo:

```powershell
codex plugin marketplace add .
codex plugin add plumlayer@plumlayer
```

If you are registering the marketplace from another working directory, pass the absolute path to
this repo instead:

```powershell
codex plugin marketplace add C:\path\to\plumlayer-marketplace
codex plugin add plumlayer@plumlayer
```

Verify the install:

```powershell
codex plugin list
codex mcp get plumlayer
```

Start a fresh Codex thread after install or update so Codex picks up newly installed skills and
MCP tool wiring. Running threads may keep the tool/skill set they started with.

Current Codex packaging note: `.codex-plugin/plugin.json` intentionally does not declare
`mcpServers`. The shared plugin-root `.mcp.json` remains in the Claude-compatible shape, and current
Codex installs/discovers it from the plugin root. Do not rewrite `.mcp.json` into a Codex-only shape
unless Claude compatibility is handled separately.

## What's in the plugin

A hosted MCP connector to your Plumlayer project record
(`api.plumlayer.com/mcp`), auto-wired on install with no manual `claude mcp add`,
and nine skills that use it.

A skill is a step; what you run is a process. There are five:

- **New pursuit**: `project-setup` stands the whole thing up in one session, and when you answer yes
  at the start, the same session goes on into `scope-run` and builds the scope list; answer no and
  you run `scope-run` later.
- **New paper**: `drawing-upload`, every time a bulletin, an addendum, or a re-issued set arrives.
- **Invite**: `prepare-invitations`, any time after project setup: reads the bidding requirements
  into the invitations; you review and send on plumlayer.com.
- **Buyout**: `bid-intake`, once proposals come back.
- **Measure**: `takeoff`, whenever you want something counted or measured off the sheets.

Plus two utilities you reach for directly: `project-record` and `setup`.

### New pursuit

- **`project-setup`**: runs the whole first session of a new pursuit. It creates the project record,
  takes in the few facts only you carry (or reads them out of an invitation to bid or a project
  summary you already have), uploads and reads in the drawing delivery and the project manual, then
  orients on what came back. On a project that already exists it tells you where you are instead of
  creating a second one. Before you leave, it asks whether to build the scope list once the set is
  in, under a few lines on what you handed over; answer yes and it goes on through `scope-run` to
  the scope list's closing report in the same session, stopping only where it cannot go on without
  you. When the job is going out to bid, it offers `prepare-invitations` at its close.
- **`learn-project`**: the orientation pass `project-setup` runs at the end of that session. It reads
  the cover sheet, the drawing index, and the key plans, records what it found so every other skill
  starts from a shared picture of the project, and drafts and creates the baseline trade-package
  split off the spec table of contents, so a package already exists for every trade before
  `scope-run` starts. It also runs on its own against a set that is already uploaded.
- **`scope-run`**: started by `project-setup` when you answer yes at the start, or by you later.
  Reads the drawing set and builds one
  complete, cited scope list for the whole job, checks it for gaps, then amends and tags the trade
  packages. Draws on a bundled reference set of 45 trade packages (see below) so each split follows
  how that trade actually bids and scopes work in the market.

### New paper

- **`drawing-upload`**: takes a drawing delivery in any packaging (a new set, a bulletin, an
  addendum, a permit set) and turns it into a searchable, indexed set of sheet records, no manual
  conforming and no local spreadsheet step. It asks first whether the delivery is changed sheets only
  or a full re-issue, and on a full re-issue it names the sheets from the old set that are still
  showing.

### Invite

- **`prepare-invitations`**: gets a job's invitations ready without waiting for the scope run. It
  reads the bidding requirements in the project manual (the invitation to bid, the instructions to
  bidders, the wage requirements) and anything you hand it, then sets on the invitations only what
  those documents state: union or prevailing wage, the job's state in the places they go to, the
  owner bid date, site visits and pre-bid meeting, and the address when the project has none. It
  asks you once for your subcontractor bid due date when the project has none, and reports where
  each value came from and how many companies each trade reaches. Nothing is sent: you review and
  send on plumlayer.com.

### Buyout

- **`bid-intake`**: reads a trade's sub proposals and turns them into bid records against the
  matching trade package, so you can level bids side by side with the amounts, quantities,
  inclusions, and exclusions each sub actually quoted.

### Measure

- **`takeoff`**: turns a plain request like "count the doors on the level 2 plans" or "measure the
  retaining wall" into placed marks or measurements on the actual sheets, the same as if you had
  drawn them yourself.

### Utilities

- **`setup`**: a one-time interview that captures your company profile and defaults, stored only
  on your machine, so every other skill is personalized without any confidential config living in
  the shared plugin.
- **`project-record`**: the general-purpose skill for reading, searching, and adding to a project
  record directly: the sheet and set grid, open questions, and scope and takeoff data.

## Updating

### Claude Code

Push changes here, then in Claude Code:

```
/plugin update plumlayer@plumlayer
```

### Codex

During local Codex iteration, validate the Codex manifest and reinstall from the local marketplace:

```powershell
python "$env:USERPROFILE\.codex\skills\.system\plugin-creator\scripts\validate_plugin.py" plugins\plumlayer-codex
codex plugin add plumlayer@plumlayer
```

If Codex does not pick up a same-version local edit, add a Codex cachebuster to
`plugins/plumlayer-codex/.codex-plugin/plugin.json`, reinstall, and start a fresh thread:

```powershell
python "$env:USERPROFILE\.codex\skills\.system\plugin-creator\scripts\update_plugin_cachebuster.py" plugins\plumlayer-codex
codex plugin add plumlayer@plumlayer
```

## Changing the plugin

Every skill, agent rule and helper program is written once, under `src/`, the same for every app.
`python build.py` writes one package per app from it: Claude Code's at `plugins/plumlayer`, where it
has always been, and Codex's at `plugins/plumlayer-codex`. Never edit a package by hand: the harness
fails on any file a package holds that the source does not build.

Each app's folder under `apps/` holds what differs between apps, and nothing else:

- `apps/<app>/app.json`: where the app's package goes, and each agent's settings lines for that app
  (its model and tool list), which the build adds to the agent's frontmatter. An app that names a
  helper's model where the lead starts it, as Codex does, gives `helper models` instead: the words
  for each helper's model and reasoning effort, one for every agent and one for `general`, which its
  start fill-ins carry as `{model}` or `{model:<helper>}`.
- `apps/<app>/files/`: the app's configuration, copied into its package as it is: its manifest, its
  server connection, and for Claude Code its hooks.
- `apps/<app>/fills/`: the app's own words for a fill-in, only where the app works differently.

Write a rule in words any app can follow first. Where a rule cannot be written that way, the source
writes a fill-in, `{{name}}` or `{{name:value}}`, and `fills/<name>.md` at the repo root holds its
default: plain words any app can follow, naming no app and no app's own tool. An app's
`apps/<app>/fills/<name>.md` takes the default's place for that app alone, and only where the app
really does something its own way: how it starts a helper and waits for it, what it cannot do, a
limit it sets. A default may leave a small piece to each app through a fill-in of its own, as the
waits leave `wait-call` and `wait-only`.

To add an app, give it a folder under `apps/` with its `app.json`, its manifest and server
connection under `files/`, and three fill-ins no default covers: `app.md` (its name), `version-cmd.md`
(the command that prints its version) and `version-number.md` (the oldest version the plugin runs
on). The defaults make a whole package from that. Then give it its own words where the defaults do
not fit it, such as the `start` and `wait-call` fill-ins for how it starts and waits on a helper.

Claude Code still gives its own words for nearly every fill-in: the exact wording its scope runs were
measured on. Move it onto a default only once a Claude Code scope run on the default's words matches
the last one.

`copies.json` names passages the build copies word for word from one source file into another, so a
helper carries the rules it applies from other helpers' files in its own file and opens none of
theirs: each passage's heading, the file it comes from, and the lines it starts and ends at. The
copy goes in place of the one `{{copied-rules}}` line of the file it goes into, before the fill-ins
are filled in. The harness check `copied-rules` proves each copy equals its source and opens and
ends on the lines it pins for it. Change a passage only in its own file, then run the build.

`VERSION` holds the plugin's version. The build writes it into every manifest and into both version
fields of `.claude-plugin/marketplace.json`, so a release bumps one file and runs the build.

Every dispatch template starts its helper through a fill-in and then carries a `Rules:` line naming
the helper's own file under `agents/`, so an app that does not load the plugin's agent files still
hands each helper its rules. Every agent file opens its body with `Plumlayer helper rules: <name>.`,
the line a helper that already holds its rules finds, so it does not read them twice.

## Structure

```
.claude-plugin/marketplace.json     # Claude marketplace manifest (lists the plugin)
.agents/plugins/marketplace.json    # Codex marketplace manifest (lists Codex's package)
SETUP-CODEX.md                      # the setup page for running Plumlayer from Codex
VERSION                             # the plugin's version, written into every manifest by the build
build.py                            # writes each app's package from src/ and apps/
copies.json                         # passages the build copies word for word from one source file into another
docs/                               # authoring contracts for this repo's shipped text
fills/                              # each fill-in's default, plain words for any app
apps/claude-code/, apps/codex/      # each app's configuration and its own fill-ins
src/                                # the skills, agent rules and helper programs, written once
plugins/plumlayer/                  # Claude Code's package, built: never edit by hand
plugins/plumlayer-codex/            # Codex's package, built: never edit by hand
plugins/plumlayer/
  .claude-plugin/plugin.json        # Claude plugin manifest
  .mcp.json                         # the hosted MCP connector
  skills/
    project-setup/SKILL.md
    learn-project/SKILL.md
    scope-run/SKILL.md
    drawing-upload/SKILL.md
    prepare-invitations/SKILL.md
    bid-intake/SKILL.md
    takeoff/SKILL.md
    setup/SKILL.md
    project-record/SKILL.md
```
