# Scope run: recheck the scope items on a new delivery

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

Read from `SKILL.md` stage 6 step 6, on a pass whose delivery precondition 7 found sized, with its
plan approved. Every stage this file names is a stage of `SKILL.md`, and every rule there applies
here unchanged: the non-negotiables, the dispatch and wait rules, the ledger's fixed shapes, the
stops, and the words the user reads.

The carry put each reference that read the same onto the new page, and this pass cited the new
pages it read. What is left is each scope item's reference on a page the delivery replaced that
nothing cited again on the new page, which the comparison names open. The recheck reads those, one
sheet at a time, and for each row cites the item on the new page, updates the row naming what it
replaces, reads it as removed with the sheet that shows it, or names it as not found. Where the new
drawings drop a row's work with nothing on them saying it was removed, no cloud, revision note,
addendum item or value engineering log entry, and draw no other work at that spot, the rechecker
asks the design team to confirm the removal in a Question, one per change. Then it retires the
items each of whose open rows reads removed with a note, holds on the estimator's list every item
it asked about, and lists for the estimator every row it could not find. Where the delivery came with its project manual, the comparison also lists each
scope item citing a section of an earlier manual, and the recheck reads those one section at a time
against the new manual the same way. After it, no scope item rests only on a replaced page or an
earlier manual unless it is listed for the user.

The plan the user approved said the recheck does this, so their approval is its go-ahead and the
ask the retires rest on: no further question is put to them before it starts. It runs on a new set and on
an addendum alike, right after `phase: packages folded`, and before stage 7. What it did goes to
the closing report. The ledger lines of the recheck carry window `r`.

## 1. The comparison is complete

`compare_delivery_status(projectId, deliveryId, kind: "scopeItem", limit: 1)`, reading `complete`.
Where it is false, a box was added on a replaced page since the sizing: call
`compare_delivery(projectId, deliveryId)` and poll `compare_delivery_status(projectId, deliveryId,
limit: 1)` until its `job.status` is `succeeded` or `failed`, with the wait mode between polls,
bounded as the skill's stops section says, then read `complete` again. A refusal, a failed job, or `complete` still
false stops the run, as the skill's stops section says for a window that cannot be planned: say
in one sentence that the comparison could not be finished and why.

## 2. Copy the rows

Send one fresh agent, whose whole job is this and which then ends, with the copy below, `Rows to:
rows-before`. Read its one line and nothing else. Start it as the template's first
line says, its other lines its message. Wait for the helper's final answer with `wait_agent`, `timeout_ms` 3600000, calling it again each time it returns before that answer has arrived.

```text
spawn_agent: a fresh general helper, model gpt-6.2-sol, reasoning_effort medium,
fork_turns none, task_name <a new name of lowercase letters, digits and underscores> (where
spawn_agent refuses that model, start it with no model)
Copy the recheck's rows for project <projectId> to disk. This is your whole job. Do nothing else,
and end when it is done.
Rows to: <rows-before or rows-after>.

1. Call compare_delivery_status(projectId: "<projectId>", deliveryId: "<deliveryId>", kind: "scopeItem", limit: 200, offset: 0),
   then again at offset 200, 400, and so on, until the rows you have seen cover both the response's
   own `referenceRows.total` and its `manualRows.total`. Put each response in `<run folder>/recheck/<the folder Rows to: names>/`,
   named `page-000.json`, `page-001.json`, and so on in call order.
2. Only where Rows to: reads rows-before: call list_files(projectId: "<projectId>") and put the
   response at `<run folder>/recheck/files.json`, then solicitation_list_packages(projectId:
   "<projectId>") and put it at `<run folder>/recheck/packages.json`.
3. Where a call's result came back as a path to a file on disk, copy that file into place with
   `sh '<plugin root>/scripts/run.sh' files.py copy '<that file>' '<its place>'`, the plugin root written out. Copy it. Never retype it: a model retyping a grounded read is an unrecorded rewrite
   of it. Where a call's result came back inline instead, write the whole response object to the
   same place yourself with your app's tool for writing files, as JSON, and say so in your returned line.
4. Return exactly one line: pages fetched, rows on disk and bytes as
   `sh '<plugin root>/scripts/run.sh' files.py rows '<the file>'` prints them for each file, and
   copied or transcribed for each file. No account of what the rows are, no subjects, no sheet
   numbers.
5. Where a call cannot be made, because Codex refused it, your sign-in failed, or Plumlayer
   did not answer after one try more, stop and return exactly one line instead:
   `blocked: <tool> <sign-in, refused by the client or server>`.
6. Run no program but the commands above: never Python, Node.js, jq, awk or sed.
```

## 3. Plan the recheck

```sh
sh '<plugin root>/scripts/run.sh' recheck.py plan --run '<run folder>' \
  --delivery-plan '<plan file>' --deliveries '<project folder>/deliveries.json'
```

`<plan file>` is the delivery's plan file precondition 7 read. Read back only its bounds line: the
rows read and open, the units, one per sheet, the passes, and the ids kept. A refusal names one
thing wrong: a page of another delivery or rule version, a comparison not complete, a page missing,
a manual row naming no section, or a drawing file of no delivery on the list. Copy the rows again, as step 2 says, or take the delivery
list again as precondition 3 does, and plan again; never plan by hand. A refusal that comes back
after the rows are copied again is a stop, as step 1's is. Where it reads `units 0`, no
row is open: go straight to step 6.

## 4. Run the sheet passes

As stage 4 runs a window's passes, with window `r` in every call: `lead_pass.py passes`, one runner
per pass that `start now:` names, your one `count_entries` call over the prefixes when it hands
back, which reads 0 under each since the recheck creates nothing, and `lead_pass.py record '<run
folder>/ledger.md' r <pass id>`. The runner dispatch:

```text
spawn_agent: the scope-round-runner helper, model gpt-6.2-sol, reasoning_effort medium,
fork_turns none, task_name <a new name of lowercase letters, digits and underscores> (where
spawn_agent refuses that model, start it with no model)
Rules: <plugin root>/agents/scope-round-runner.md. Where your instructions do not already carry the line
"Plumlayer helper rules: scope-round-runner.", read that file whole, in as many reads as it takes, and follow
it before anything else.
Project: <projectId>. Window: r.
Pass: <"recheck-<pass id>" or "retire-<pass id>">.
Delivery: <deliveryId>, label <the delivery's label>. Plan file: <plan file>.
Run folder: <path>. Scripts: <path to the plugin's scripts directory>.
Mark: <run folder>/runners/<session>/<pass id>.<stamp>.txt, off the `out` line sent with this dispatch.
Run your pass as your definition says.
```

The `out` line and the dispatch go in one response, as stage 4 step 1 says.

`recheck-<pass id>` runs a pass whose `reads for:` reads `the recheck`; `retire-<pass id>` one that
reads `retiring`.

As in the windows, a unit whose two reads both failed their check is skipped, its hand-back names
it on `skipped:`, and the record script records its pass with it among the units skipped. The
recheck goes on. Every row on that sheet reads as not confirmed: step 5 retires no item with a
row there, and the recheck's report names each such row for them. Where they ask for that sheet to
be read again before step 5 begins, ask for it as the skill's section on reading again what was
skipped says; once the rows are copied again for step 5, it is not read again, and those rows
stay named as not confirmed.

<!-- user-facing -->
As each pass is recorded, tell the user one line naming the sheets in plain words with the line
under its `pass:` line: "I've rechecked the first architectural sheets: 14 rows cited again on the
new sheets, 2 read as removed, 1 I could not find."
<!-- /user-facing -->

## 5. Retire what the delivery removed

When every sheet pass is finished, send the copy of step 2 again with `Rows to: rows-after`, then:

```sh
sh '<plugin root>/scripts/run.sh' recheck.py retire --run '<run folder>' --delivery-plan '<plan file>'
```

Read back only its bounds line: the items to retire, the items theirs to settle, the items held on a
Question to the design team, and the items kept on a current page. It retires an item only where each of its open rows reads removed and none of its
rows now cites a current page: none reads `open: false`, and none reads `itemOnCurrentPage: true`,
which says the item holds a source other than one index_citations wrote on some page of the
current set, such as a sheet its work moved to. Those items count with the items kept on a current
page. Where rows-after holds rows the comparison wrote before it gave `itemOnCurrentPage`, the
bounds line counts them, and for those rows only `open: false` keeps an item off the retire. An
item with a row not found is never retired, and goes on the list for them, and so is an item with a
row on a sheet step 4 skipped, since what the recheck found there is not confirmed. An item with a
row the rechecker asked the design team about is never retired here either: it is held on their
list, apart from the items theirs to settle, until the user retires it on the site or tells you to
once the design team answers. Every sheet unit is settled, verified or skipped, before it runs. Each retire carries their approval's words as its basis, the reason naming the sheet
it was on and the delivery that dropped it, and the sheet that shows the removal as its source.
List the passes again and run the retire passes as step 4 runs the sheet passes, with
`retire-<pass id>`. A retire unit whose two reads both failed is skipped too: none of its items
counts as retired, and the report names each for them to check.

## 6. Close the recheck

When every pass is finished:

```sh
sh '<plugin root>/scripts/run.sh' recheck.py report --run '<run folder>' --delivery-plan '<plan file>'
```

Its first line is `phase: recheck complete` with the recheck's figures: append it to the ledger as
printed, once, through the ledger script as every line goes on. Nothing else goes in the ledger,
and you read nothing more of what it prints: the closing report takes the recheck's figures by
package off the same script. Then dispatch the package folder in mode `recheck` where the fold
deleted a package, as the skill's stage 6 step 5 says, and go to stage 7.

<!-- user-facing -->
Where the recheck ran no pass, say in one line that no scope item on the sheets the delivery
replaced needed a recheck.
<!-- /user-facing -->

## 7. Resume

On a start, the ledger's lines say where the recheck stands:

- `phase: packages folded` and no line of window `r`: the recheck starts at step 1.
- A `dispatch r` or `pass: r` line and no `phase: recheck complete`: run step 3's plan again with
  the same arguments, which keeps every id and marks the units verified; where
  `<run folder>/recheck/rows-after/` holds pages, run step 5's retire again after it. Then list the
  passes and start what the listing names. A pass already summed is not run again, and a unit
  whose two reads both failed stays skipped unless they asked for it to be read again.
- `phase: recheck complete`: stage 7 step 1, after the folder's recheck mode where step 6 says.
