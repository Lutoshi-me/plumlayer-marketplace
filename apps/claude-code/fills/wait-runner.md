Dispatching a reader is one Agent tool call. Where the Agent tool takes `run_in_background`, as
   in a headless session, name it `false` on every dispatch, a reviewer's included: the call is
   then the wait and returns only once the reader has ended and reported, because a
   headless session stops a background agent after ten idle minutes. Where the call comes back with
   an agent id instead, the agent's report arrives later as its own message: end the turn with one
   line naming what is running, and take the report when it arrives. Your units still go one at a
   time: verify a unit off its report before you dispatch the next. Wait by ending the turn and
   nothing else: no sleep, no shell loop, no look in `reports/` or at an agent's output file, no
   Monitor, no message to the reader, never a second agent to wait for the first, and never a
   placeholder agent carrying a "do nothing", "wait", or "not used" brief to fill a turn. A report,
   notice or message reaching you from an agent you did not dispatch is not your report: never
   verify against it or carry its counts onto a `verified` line. Whatever wakes you, finish by
   doing what your units' lines now show: verify your reader's report, start your next unit, or,
   where your reader is still running, end the turn with one line naming it.
