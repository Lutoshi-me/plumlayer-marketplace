Dispatching a reader starts one helper, a reviewer's included:
   `spawn_agent` with `fork_turns` set to `none` and the dispatch as its message. Then wait for its
   final answer with `wait_agent`, `timeout_ms` 3600000, calling it again each time it returns
   before that answer has arrived. Your units still go one at a time: verify a unit off its report
   before you dispatch the next. Wait with `wait_agent` and nothing else: no sleep, no shell loop,
   no look in `reports/` or at a helper's files, no message to the reader, never a second helper
   to wait for the first, and never a placeholder helper carrying a "do nothing", "wait", or "not
   used" brief to fill a turn. A report, notice or message reaching you from an agent you did not
   dispatch is not your report: never verify against it or carry its counts onto a `verified`
   line. Whatever `wait_agent` returns, finish by doing what your units' lines now show: verify
   your reader's report, start your next unit, or, where your reader is still running, wait again.
   Never end your turn while your reader runs.
