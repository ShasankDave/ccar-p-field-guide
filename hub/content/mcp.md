title: MCP and Skills
nav: MCP & Skills
pick: 8 Skills, open one
question: How do abilities and know-how reach the agent?
stance: MCP connects systems. Skills carry know-how. Most agents need a few of each, loaded only when they're needed.
finding: Loading 64 tools cost {{mcp|Load all 64 tools|tokens}} tokens on every request. Grouping them under 8 Skills cut that to {{mcp|8 Skills, open one|tokens}}, with one extra turn. A simple tool search with the user's own words had the right tool in its top 5 only {{mcp|Tool search, top 5|reach}}% of the time.
kind: Measured
method: A made-up catalogue of 64 payment tools on 8 servers, and 48 requests in everyday words. Search combines BM25 and small TF-IDF vectors. Token counts come from the definitions.
limits: For the two progressive options, 100% means that the right tool can be reached. The model still has to open the right one, and that isn't tested here. Real definitions are often longer, so the saving would be larger. A search written by the model, not the user, should also do better.
portable: MCP and Agent Skills are both open standards, so this layer moves well between models. Check which parts your client supports, because support varies.

### Start with
- Tools shown at once | up to 20 | more: descriptions first, details on request
- Skill description | one or two sentences, with when not to use it | it opens for the wrong requests
- Skill body | under 500 lines | longer: move details to linked files
- Review | every version, by hash | never skip it

### MCP server, plain function or Skill?
Choose: A plain function when one app uses it. An MCP server when several agents or clients share a system. A Skill when the gap is knowing how, not having access. [mcp] [skills]
Switch: Wrap a function as a server when the second client asks for it.
Avoid: A server for three lines of code that only you call.
Evidence: Who owns each server and Skill, and which version runs.

### How do you show a large toolset?
Choose: Everything, up to about 20 tools. Beyond that, load in stages: short descriptions first, details on request. Skills work this way by design. [skills]
Switch: Use tool search for hundreds of tools, and test it with real requests first. [toolsearch]
Avoid: Trusting a search that you haven't measured. A tool that isn't found doesn't exist for the agent.
Evidence: How often the right tool was within reach, on labelled requests.

### How do you trust a server or Skill?
Choose: An approved list, pinned versions and a review of descriptions and scripts. Both can carry instructions to your agent. [owasp]
Switch: Run it in a sandbox with no network when you need it but can't review it.
Avoid: Installing the newest version at run time.
Evidence: Origin, version, hash and reviewer for each one.

### Whose permissions does it use?
Choose: The user's own, with the narrowest scope, checked by the server on every call.
Switch: Use a service identity only for work that belongs to no user, and log it apart.
Avoid: Passing the user's token through to another system. The server must accept only tokens issued for it. [mcpsec]
Evidence: The user, server, tool and scope for each call.

### Practices
- Group tools by the job to be done. | Mirror every endpoint of the API.
- Keep a Skill short and link to the details. | Put the whole manual in one file.
- Test that a Skill triggers, and that it stays quiet. | Test only what it says once open.
sources: mcp mcptools mcpsec skills skillspec toolsearch together owasp
