Where the Agent tool takes `run_in_background`, send it
`false`, as the template does. Where the call comes back with an agent id instead, the agent's
report arrives later as its own message: end the turn with one line naming what is running, and
take the report when it arrives. There, the line names every unit running, and as each report
arrives you dispatch the next unit, keeping up to four running.
