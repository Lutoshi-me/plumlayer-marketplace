Start the
   agent as the dispatch's first line says, its other lines the agent's message, then wait for
   its final answer with `wait_agent`, `timeout_ms` 3600000, calling it again each time it
   returns before that answer has arrived. Here its final answer is the summary. Wait with
   `wait_agent` and nothing else: no sleep, no shell loop, and no look at the summary file while
   the agent runs.
