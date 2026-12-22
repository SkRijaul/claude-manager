---
name: php-mcp-admin
description: Build a PHP admin API and an MCP server (stdio and remote Streamable HTTP) so Claude can manage an app's content. Use when adding admin endpoints, API docs, agent keys or MCP tools to a PHP backend, in any project.
---

# PHP admin API + MCP

Ideas adapted in our own words from Anthropic's `mcp-builder` skill (Apache-2.0, anthropics/skills).

## Shape
- One content layer (validation + CRUD) shared by the admin panel, REST API, CLI and MCP. Never duplicate rules.
- REST: `/api/admin/v1/<resource>` JSON, `{data}` / `{error, hint}`, proper status codes; document it as OpenAPI (`openapi.json`) plus a short Markdown page.
- Auth: admin session + CSRF for the browser; `Authorization: Bearer <key>` for agents. Store only the key's hash; show it once; allow revoke and several named keys with scopes (read / write).

## MCP (no SDK needed in PHP)
- stdio: one JSON-RPC message per line. Remote: **Streamable HTTP, stateless JSON**: `POST /mcp` with a JSON-RPC body, answer `application/json`; `GET` → 405; notifications → 202 no body. Batch arrays allowed.
- `initialize` returns `protocolVersion` (echo the client's), `capabilities {tools, resources?, prompts?}`, `serverInfo`, `instructions` (content rules for the agent).
- Tool names: snake_case with a service prefix (`myapp_list_items`). Clear descriptions with an example; JSON Schema inputs with limits.
- `annotations`: `readOnlyHint` on reads, `destructiveHint` on delete, `idempotentHint` on upserts.
- Return `structuredContent` plus a text copy; paginate (`limit`, `offset`, `has_more`, `next_offset`, `total`), default 20–50.
- Tool errors go in the result with `isError: true` and a next step ("Unknown section 'x'. Sections: ..."). Protocol errors use JSON-RPC codes (-32700, -32601, -32602).
- Security: validate `Origin` when present, rate-limit, never expose stack traces, keep personal data (students, phones) out of agent reach.

## Test
- curl `initialize`, `tools/list`, one `tools/call` with a good and a bad argument; check the HTTP codes.
- Claude Code: `claude mcp add --transport http <name> https://site/mcp --header "Authorization: Bearer <key>"`, then `/mcp`.
