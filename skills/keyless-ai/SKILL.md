---
name: keyless-ai
description: Use when the user wants to call an external AI model or API (OpenAI, Gemini, GitHub, Supabase, Stripe, Slack and others) through Keyless AI, check which Keyless aliases they can use, or set up Keyless. Uses the keyless-ai MCP tools; never asks for raw provider API keys.
---

# Keyless AI

Keyless AI lets you call provider APIs with one Keyless key. The real provider
keys stay in the Keyless vault and are never shown to you or written to files.

## Rules

- Use only the `keyless-ai` MCP tools: `keyless_status`, `keyless_diagnose`,
  `keyless_call`. Tool names may carry a host prefix; match by the declared name.
- Never ask the user to paste a provider API key or a Keyless key into the chat,
  never write keys into code, config or environment files, and never search the
  disk for keys.
- Use only the exact aliases returned by `keyless_status` (or `tools/list`).
  Do not guess an alias and do not reuse an alias from another account.

## Steps

0. If the `keyless-ai` server shows "Needs authentication", ask the user to run
   `/mcp`, pick `plugin:keyless-ai:keyless-ai` and choose Authenticate. They sign
   in to Keyless in the browser; never complete the sign-in for them.
1. Run `keyless_status` to see which aliases this connection can call.
2. Before a paid call, run `keyless_diagnose` with the alias to check the
   route, scope and credential state.
3. Run `keyless_call` with:
   - `alias`: the exact alias,
   - `method`: the provider endpoint path (for example `chat/completions`),
   - `body`: the request body,
   - `purpose`: a short business purpose for the audit log (no prompts,
     secrets or personal data).
4. Report the result. If a call is refused by policy, budget or approval, tell
   the user what was refused and why. Do not work around it.

## Not set up yet

If `keyless_status` shows no aliases, or `keyless_call` returns install
guidance, the connection is not linked to a Keyless account yet:

1. Create a Keyless account:
   https://app.keyless-ai.com/signup?utm_source=claude-plugin&utm_medium=plugin&utm_campaign=plugin-directory
2. Follow the official install guide (macOS / Windows), which links this
   connection to your Keyless key without writing it into MCP config files:
   https://docs.keyless-ai.com/install?utm_source=claude-plugin&utm_medium=plugin&utm_campaign=plugin-directory
3. More about Keyless AI: https://www.keyless-ai.com/?utm_source=claude-plugin&utm_medium=plugin&utm_campaign=plugin-directory
