Where the Agent
tool takes `run_in_background`, as in a headless session, send it `false`, as the dispatch does.
Where the call comes back with an agent id instead, the agent's report arrives later as its own
message: end the turn with one line naming what is running, and take the report when it arrives.
Wait by ending the turn and nothing else.
