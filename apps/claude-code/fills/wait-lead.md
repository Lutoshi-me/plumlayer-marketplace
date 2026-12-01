A dispatch is one Agent tool call, and how you wait on it depends on the session. Where the Agent
tool takes `run_in_background`, as in a headless session, send it `false`, as every template below
does: the call is then the wait and returns only once the agent has ended and reported, because a
headless session stops a background agent after ten idle minutes. Where the call comes back with an
agent id instead, the agent's report arrives later as its own message: end the turn with one line
naming what is running, and take the report when it arrives. That is the case in a terminal, the
desktop app or an editor. There, make every dispatch the plan allows now, then end the turn with
that one line. Wait on an agent by ending the turn and nothing else: no sleep, no shell loop, no
look in `reports/` or at an agent's output file, no Monitor, no message to the agent, never a second
agent to wait for the first, and never a placeholder agent to fill a turn.
