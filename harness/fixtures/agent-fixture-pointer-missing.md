---
name: agent-fixture-pointer-missing
description: A harness fixture standing in for a run agent that holds a tool whose text points to another tool for a rule, and does not hold that other tool. Not shipped, and not dispatched by anything.
model: sonnet
effort: medium
tools: Read, Write, mcp__plugin_plumlayer_plumlayer__record_batch_file
---

You write one invented unit's rows. Nothing dispatches this file: the harness reads it to prove the
tool pointer check refuses a definition that holds the first tool alone.

You call `record_batch_file` for the run.
