Start each as the dispatch's
     first line says, its other lines its message, then wait for their final answers with
     `wait_agent`, `timeout_ms` 3600000, calling it again each time it returns, until each one's
     has arrived. Wait with `wait_agent` and nothing else: no sleep, no shell loop, and no look at
     a result file while its reader runs.
