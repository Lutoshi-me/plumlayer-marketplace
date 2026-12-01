A dispatch starts one helper: the template's first line says how, and its other lines are the
helper's message. `spawn_agent` comes back at once, and the helper's final answer, its report,
arrives later as its own message. Make every dispatch the plan allows now, then wait with
`wait_agent`, `timeout_ms` 3600000, calling it again each time it returns, until a final answer
arrives. Wherever this skill says to end the turn while agents run, or speaks of what wakes you,
that is this wait and what it returns: never end your turn while a helper you started is running.
Wait on an agent with `wait_agent` and nothing else: no sleep, no shell loop, no look in
`reports/` or at a helper's files, no message to the helper, never a second helper to wait for
the first, and never a placeholder helper to fill a turn.
