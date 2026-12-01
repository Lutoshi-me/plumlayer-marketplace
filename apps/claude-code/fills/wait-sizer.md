Where the Agent tool takes `run_in_background`, send it `false`, as the template does: the call is
then the wait. Where the call comes back with an agent id instead, the agent's report arrives later
as its own message: end the turn with one line naming what is running, and take the report when it
arrives. Wait by ending the turn and nothing else: no sleep, no shell loop, and no look at the plan
file while the agent runs.
