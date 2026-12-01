Start each unit as
the template's first line says, its other lines the helper's message, then wait for the
helpers' final answers with `wait_agent`, `timeout_ms` 3600000, calling it again each time it
returns. Each final answer is that unit's report, and as each one arrives you start the next
unit, keeping up to four running.
