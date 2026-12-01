Start the sizer as the template's first line says, its other lines its message, then wait for its
final answer with `wait_agent`, `timeout_ms` 3600000, calling it again each time it returns before
that answer has arrived. Wait with `wait_agent` and nothing else: no sleep, no shell loop, and no
look at the plan file while the agent runs.
