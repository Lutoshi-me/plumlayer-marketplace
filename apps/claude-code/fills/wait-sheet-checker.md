A dispatch is one Agent call. Where the Agent tool takes `run_in_background`, as in a headless
session, send it `false`, as the template does: the call is then the wait, because a headless
session stops a background agent after ten idle minutes. Where the call comes back with an agent id
instead, the agent's report arrives later as its own message: end the turn with one line naming
what is running, and take the report when it arrives. That is the case in a terminal, the desktop
app or an editor, and page units still go one at a time there: dispatch a unit, end the turn,
and when its report arrives read it and dispatch the next. The line you end the turn on names the
unit. Where it also says where one of this skill's jobs stands, such as a manual's contents read that
filing started while the drawings were recognized, call that job's status verb just before you
write the line and quote that read with its time, as step 5 says; a state read before the unit
went out never goes on it. Wait by ending the turn and nothing else: no
sleep, no shell loop, no look in `reports/` or at an agent's output file, and no message to the
agent.
