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

## Connect

The supported path is the official install guide above: add the Keyless plugin, paste your issued Keyless API key into the install page once, and run the generated command (macOS) or the Install ZIP (Windows). Your API key is not written into MCP config files.

Clients that accept a remote MCP URL with OAuth can also point to `https://app.keyless-ai.com/api/mcp`.

---

## 日本語

Claude・Codex・Cursor などの AI ツールから、Keyless のキー1本で主要な AI や外部の API（OpenAI・Gemini・GitHub・Supabase・Stripe・Slack など）を呼べる MCP サーバーです。本物のキーは KeylessAI が預かったまま AI には渡しません。実行の前にポリシー・予算・承認・残高を確かめ、誰が・何を・いくらで使ったかを記録します。

- サイト：https://www.keyless-ai.com/?utm_source=github&utm_campaign=mcp-directory
- 公式の導入手順（Mac・Windows）：https://docs.keyless-ai.com/install

This repository only holds the public MCP Registry listing. © SQUAREONE Inc.
