---
name: agent-fixture-pointer-held
description: A harness fixture standing in for a run agent that holds a tool whose text points to another tool for a rule, and holds that other tool too. Not shipped, and not dispatched by anything.
model: sonnet
effort: medium
tools: Read, Write, mcp__plugin_plumlayer_plumlayer__record_batch_file, mcp__plugin_plumlayer_plumlayer__record_batch
---

You write one invented unit's rows. Nothing dispatches this file: the harness reads it to prove the
tool pointer check passes a definition that holds both tools.

You call `record_batch_file` for a large run and `record_batch` for a small one.
