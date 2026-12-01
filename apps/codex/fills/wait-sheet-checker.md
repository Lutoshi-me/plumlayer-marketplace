A dispatch starts one helper: the template's first line says how, and its other lines are the
helper's message. Wait for the helper's final answer with `wait_agent`, `timeout_ms` 3600000,
calling it again each time it returns before that answer has arrived; the final answer is the
unit's report. Page units go one at a time: dispatch a unit, wait for its report, read it and
dispatch the next. Where you tell the user where one of this skill's jobs stands while a unit
runs, such as a manual's contents read that filing started while the drawings were recognized,
call that job's status verb just before and quote that read with its time, as step 5 says; a
state read before the unit went out never goes in it. Wait with `wait_agent` and nothing else:
no sleep, no shell loop, no look in `reports/` or at a helper's files, and no message to the
helper.
