# Project setup: the chain to the scope list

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

Read from the section "On a chain from project setup" at the top of `project-setup`,
`drawing-upload`, `learn-project` and `scope-run`, whenever that section finds this session on a
chain: the estimator answered yes in project setup's first group of questions, so this one session
goes on from setup through the upload and the orientation into the scope run, to its closing report.
Every step this file names is a step of the skill that owns it, and every gate there applies here
unchanged. Off a chain, nothing here applies.

## The journal and the pointer

Project setup writes the journal on yes, at `<runs root>/setup/<stamp>/journal.md`, `<runs root>`
being `~/.plumlayer/runs` with the home directory written out (Audience: agent). It is appended to
and never rewritten: every line goes on with
`sh '<plugin root>/scripts/run.sh' files.py append '<journal>'`, run with your shell tool, single
quoted, the plugin root written out and the line in a quoted heredoc (`<<'EOF'`). It is read with
a text search or your app's tool for reading files, never whole where a few lines answer. Nothing else goes in the
journal. The journal is not the scope run's ledger. Nothing else goes in the ledger than what
scope-run's own steps write there; nothing here writes on it.

The pointer is `<runs root>/setup/session-<session id>.txt`, one line, the journal's path, written
with your app's tool for writing files before the first skill start of the chain. The session id is the one the top
section's pointer path names. The pointer is how every skill of the chain finds the journal again
after a compaction, whether or not a skill started from another skill was handed its arguments.

The lines, each written by the skill named, at the moment named:

```text
folder: <the folder setup was handed>                         project-setup, first
session: <session id> <time>                                  project-setup, one per session that takes the chain
asked: name "<name>" | drawings <paths> | manual <paths or none> | other files <paths used, or left> | starter file <written <path>, declined, or not offered> | scope list yes   project-setup
client: <the line codex --version printed, or not found>     project-setup
look: <look.txt path>   cover: <cover report path, or not read> project-setup
project: <projectId> <time>                                   project-setup, once create_project returns
left off: <fact> | <what was given> | <why>                   project-setup step 4, one per fact
seeded: <time>                                                project-setup, once step 4's writes are done
source: <local path> | <drawings, manual or left out> | <why>  drawing-upload step 2, one per file, before step 3
sources done: <time>                                          drawing-upload step 2, last, in the same append as its source lines
delivery: <deliveryId> label "<label>" issuedOn <date or left out> sequence <n or left out>   drawing-upload step 3
file: <fileId> <filename> <drawing or document>               drawing-upload step 4, one per file once sorted
job: <jobId> <recognize or spec> <fileId> <time>              drawing-upload steps 5 and 8, one per job started
ended job: <jobId> <succeeded, failed or stale> <time>        drawing-upload, when a job's poll ends
dispatch: <unit> <report path> <time>                         drawing-upload, before each unit's first dispatch
issue: <set> <time>                                           drawing-upload step 5b
upload done: <time>                                           drawing-upload, once its closing report is given
manual: <read, read failed <file>, or none>                   drawing-upload step 8
orient dispatch: <summary path> <time>                        learn-project, before the dispatch
refused: <step> <call> <what it would have done>              learn-project, one per refused call on the summary
oriented: <time>                                              learn-project, once the summary is read and no step reads not tried
bid: <yes and the reason step 7 found, or no>                 project-setup step 7
report given: <time>                                          project-setup step 7
scope run: <run folder> <time>                                scope-run, once stage 2 is done
stopped: <what> <time>                                        any skill of the chain, at a stop
ended: <time>                                                 scope-run, after `phase: closed out`
```

Each `<time>` is the time `sh '<plugin root>/scripts/run.sh' files.py now` prints after `now`.

## Live, or taken over

- Live: this session's pointer names the journal, and the journal's last `session:` line names this
  session. That is a compaction. Agents this session dispatched may still be running.
- Taken over: project setup took the journal over in a new session, as its preflight says. No agent
  of the earlier session is running.

The difference sets only how long you wait. It never decides whether a write is made again; the
check of the record in each row below does.

## Where you pick up

After a compaction, or in a session that took the chain over, read the journal. Where its last line
starts `stopped:`, take the last row. Otherwise exactly one row's stage matches the journal: take
that row. Never repeat a call before the row's check.

| The journal's stage | Check first | Then |
|---|---|---|
| no `project:` | `list_projects`: a project with the `asked:` name created after the first `session:` time | Found: journal it and go to project-setup step 4. Not found: project-setup step 3 |
| `project:`, no `seeded:` | `search(projectId, subject: "project", limit: 1)` and `search(projectId, subjectPrefix: "set:", limit: 1)`, each `count`: nothing but step 4 writes there before `seeded:` | Step 4 again, leaving out the `record_batch` where either count is above 0. The Overview and contact verbs find before they add. `left off:` lines already there are kept, never written twice |
| `seeded:`, no `upload done:` | the upload's checks below, in order | The first check below that is not done, then drawing-upload on from there |
| `upload done:`, no `orient dispatch:` | none | project-setup step 6: start `learn-project` with Codex's way of starting a skill (or its SKILL.md under `<plugin root>/skills/`, opened and followed) |
| `orient dispatch:`, no `oriented:` and no `refused:` after it, the summary file there | a file search for the summary | Read the summary and journal it as learn-project's point 5 says, then project-setup step 6 decides how the chain goes on |
| `orient dispatch:`, no `oriented:` and no `refused:` after it, no summary file | a file search for the summary | Live: wait as below and look again, up to 3 hours, and take the summary once it is there. Taken over, or past 3 hours: dispatch again. A second run fills only empty fields and adds only missing packages. A call on a `refused:` line is never sent again |
| `oriented:` or `refused:`, no `report given:` | none | project-setup step 7. Its counts come from the record; the facts left off come from the `left off:` lines |
| `report given:`, no `scope run:` | none | Start `scope-run` with Codex's way of starting a skill (or its SKILL.md under `<plugin root>/skills/`, opened and followed). Its preconditions and stage 2 read or run only what is not yet done |
| `scope run:`, its ledger without `phase: closed out` | none | scope-run's own table in its windows section, unchanged |
| `scope run:`, its ledger with `phase: closed out`, no `ended:` | none | Append `ended:` and say nothing more |
| `stopped:` last | none | When the estimator says go on, the operation it names |

The upload's checks, for the row `seeded:`, no `upload done:`, in this order:

1. No `sources done:` line: drawing-upload step 2 again, which writes the whole selection in one
   append. `source:` lines with no `sources done:` after them are passed over: only the lines of
   the append that ends in the latest `sources done:` are the selection.
2. No `delivery:` line: `list_drawing_deliveries(projectId)`, then drawing-upload step 3, which
   reuses a delivery with the label.
3. A file the selection marks drawings or manual with no `file:` line: `list_files(projectId)`,
   then upload only those files not registered under the delivery, by step 4's retry for one file.
   A file marked left out is never uploaded.
4. A `job:` line with no `ended job:` line: that job's status verb, and poll it.
   `recognize_sheets` and `extract_spec_toc` answer `alreadyActive` with the same job.
5. The jobs ended and no `issue:` line: `list_drawing_deliveries(projectId)`, and step 5b where its
   `issue` is still null.
6. A `dispatch:` line with no report file: a file search for the report. Report there: take it.
   Live: run the wait below and look again, up to 30 minutes, then dispatch once more with `Since:`
   set to the time its `.dispatched` file holds. Taken over: dispatch once more with that `Since:`
   at once. The second miss stops as drawing-upload says.
7. Step 9's recording, where the journal shows step 9 reached: `reconcile_set(projectId, record:
   true)` is safe to send again, since what open Questions already ask is left out.
8. Otherwise, the drawing-upload step after the last one the journal shows done.

The wait: run, with your shell tool in the foreground, single quoted, with a timeout of 300000
milliseconds,

```sh
sh '<plugin root>/scripts/run.sh' lead_pass.py wait 280
```

It returns by itself. After each wait, look for the file again before the next. Where an agent's
report arrives while you wait, take it as its skill says.

Once `scope run:` is on the journal, the scope run's ledger is the authority, and this table hands
over to scope-run's own.

## A stop on the chain

A stop on the chain is one where a step cannot go on without the estimator: the step's own stop,
and nothing else. Append `stopped: <what> <time>`, give the step's own message, and add this line:

<!-- user-facing -->
"Tell me to go on once that is settled, or start /project-setup in this folder again if this session
has closed."
<!-- /user-facing -->

Everything else that a skill of the chain would put to the estimator goes on, and its closing report
names it.

## When the chain ends

The chain ends with the scope run's closing report, once `phase: closed out` is on its ledger:
append `ended: <time>`. A journal whose last line starts `ended:` is no chain, for any skill.
