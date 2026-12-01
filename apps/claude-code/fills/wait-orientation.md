Where the
   Agent tool takes
   `run_in_background`, as in a headless session, send it `false`, as the dispatch does: the call
   is then the wait, because a headless session stops a background agent after ten idle minutes.
   Where the call comes back with an agent id instead, the agent's report arrives later as its own
   message: end the turn with one line naming what is running, and take the report when it
   arrives. Here its report is the summary. Wait by ending the turn and nothing else: no sleep, no
   shell loop, and no look at the summary file while the agent runs.
