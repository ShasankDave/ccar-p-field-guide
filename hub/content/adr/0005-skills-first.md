# ADR 0005: Group 64 tools under eight Skills

- Status: example, for a made-up payment company
- Date: 2026-12-18
- Area: mcp

## Context

The operations agent reaches eight internal systems through MCP, 64 tools in all. Every request carries every definition, and the agent mixes up similar tools.

## What matters

- Keep every tool reachable.
- Cut the tokens sent on each request.
- Give each system's owner control of their part.

## Options

| Option | Right tool in reach, % | Tool tokens | Extra turns |
| --- | --- | --- | --- |
| Load all 64 tools | {{mcp|Load all 64 tools|reach}} | {{mcp|Load all 64 tools|tokens}} | {{mcp|Load all 64 tools|extra}} |
| Tool search, top 5 | {{mcp|Tool search, top 5|reach}} | {{mcp|Tool search, top 5|tokens}} | {{mcp|Tool search, top 5|extra}} |
| Router opens 2 servers | {{mcp|Router opens 2 servers|reach}} | {{mcp|Router opens 2 servers|tokens}} | {{mcp|Router opens 2 servers|extra}} |
| 8 Skills, open one | {{mcp|8 Skills, open one|reach}} | {{mcp|8 Skills, open one|tokens}} | {{mcp|8 Skills, open one|extra}} |

## Decision

Each system gets one Skill: a short description, the procedure and the list of tools. The agent always sees eight descriptions and opens the Skill it needs. MCP servers stay as they are underneath.

Tool search lost because everyday words often don't match tool names. It stays on the list for when we pass a few hundred tools.

## Consequences

- Good: owners write down how their system should be used.
- Bad: one more turn before the first call.
- Bad: if the agent opens the wrong Skill, it can't see the right tool. We measure that.

## How we'll check

- Run the 48 labelled requests and count the right Skill opened, with each model we support.
- Test that unrelated requests open nothing.

## Evidence to keep

- Skill and server versions, hashes and reviewers.
- Which Skill and tool each request used.

## Revisit when

- The right Skill opens in fewer than 95% of requests.
- The catalogue passes 200 tools.
