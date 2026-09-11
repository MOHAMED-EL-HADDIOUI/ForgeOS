# ADR-006 — OpenAI-compatible provider abstraction

Status: accepted. Date: 2026-09-11.

Context: the platform must support OpenAI, Anthropic, Gemini, Ollama, and
local gateways without code changes.

Decision: `ModelProvider` speaks OpenAI-compatible HTTP (`base_url`, `api_key`,
`model`) configured via env. Vendor SDKs are not imported in M1.

Consequences: any gateway that shims Anthropic/Gemini vagy local models to
the OpenAI wire format works today; native vendor features stay out of scope
until needed.
