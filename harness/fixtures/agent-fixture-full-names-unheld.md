---
name: agent-fixture-full-names-unheld
description: A harness fixture standing in for an agent that writes the full name of a verb its tools line does not hold. Not shipped, and not dispatched by anything.
model: sonnet
effort: medium
tools: Read, Write, mcp__plugin_plumlayer_plumlayer__search
---

You read one invented unit and you report. Nothing dispatches this file: the harness reads it to
prove the full tool name check refuses a full name its tools line does not give it.

Each Plumlayer verb this file writes as a call, such as `search(...)`, is the tool on your tools list whose name ends in that verb: call it by that full name, never by the verb alone.
Send a call only once you hold every argument it takes, and send a call that needs another call's answer in a later message, once that answer is back. Never send a call with empty arguments, or under a name your tools list does not hold, as a stand-in for a call you will make later.

## What your dispatch gives you

Find the unit with `search(projectId, subject: "unit:1")`, then record it with
`mcp__plugin_plumlayer_plumlayer__record_batch(projectId, entries)`.
