# Keyless AI — MCP server

**One Keyless key for AI agents. Provider keys stay in the vault; every call is checked and logged.**

Keyless AI lets Claude, Codex, Cursor and other MCP clients call AI models and APIs (OpenAI, Gemini, GitHub, Supabase, Stripe, Slack and more) through one Keyless key. The real provider keys stay in the Keyless vault and are not handed to the agent. Each call is checked against policy, budget, approval and balance before it runs, and is logged with who called what and what it cost.

- Website: https://www.keyless-ai.com/?utm_source=github&utm_campaign=mcp-directory
- Official install guide (macOS / Windows): https://docs.keyless-ai.com/install
- Remote MCP endpoint (Streamable HTTP, OAuth): `https://app.keyless-ai.com/api/mcp`
- MCP Registry name: `io.github.RICK-ORPHEN/keyless-ai`

## Tools

| Tool | What it does |
| --- | --- |
| `keyless_call` | Calls a provider API through a credential alias you are allowed to use. |
| `keyless_diagnose` | Checks an alias and route before spending credits. |
| `keyless_status` | Shows which aliases this key can call and the plugin/contract status. |

## Claude Code plugin

Install from this repository's plugin marketplace:

```
/plugin marketplace add RICK-ORPHEN/keyless-ai-mcp
/plugin install keyless-ai@keyless-ai
```

Or in one step (Claude Code 2.1.275 or later):

```
/plugin install keyless-ai --marketplace RICK-ORPHEN/keyless-ai-mcp
```

The plugin files live in `plugins/keyless-ai/` (tests and CI stay outside the shipped folder). The plugin adds the Keyless remote MCP server and a `keyless-ai` skill that explains how to use the tools. After installing, run `/mcp`, choose `plugin:keyless-ai:keyless-ai` → Authenticate, and sign in to Keyless in the browser. New to Keyless? Create an account: https://app.keyless-ai.com/signup?utm_source=claude-plugin&utm_medium=plugin&utm_campaign=plugin-readme

## Connect

The supported path is the official install guide above: add the Keyless plugin, paste your issued Keyless API key into the install page once, and run the generated command (macOS) or the Install ZIP (Windows). Your API key is not written into MCP config files.

Clients that accept a remote MCP URL with OAuth can also point to `https://app.keyless-ai.com/api/mcp`.

---

## 日本語

Claude・Codex・Cursor などの AI ツールから、Keyless のキー1本で主要な AI や外部の API（OpenAI・Gemini・GitHub・Supabase・Stripe・Slack など）を呼べる MCP サーバーです。本物のキーは KeylessAI が預かったまま AI には渡しません。実行の前にポリシー・予算・承認・残高を確かめ、誰が・何を・いくらで使ったかを記録します。

- サイト：https://www.keyless-ai.com/?utm_source=github&utm_campaign=mcp-directory
- 公式の導入手順（Mac・Windows）：https://docs.keyless-ai.com/install

This repository holds the public MCP Registry listing and the Claude Code plugin. © SQUAREONE Inc.
