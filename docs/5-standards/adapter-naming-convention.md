---
version: 1.1.0
last_updated: 2026-12-19
---

# Adapter Naming Convention

## Overview

The Adapter Indexer (`src/lumina/core/adapter_indexer.py`) automatically
discovers tool adapter JSON files by scanning standardized directory
structures within domain packs.  This document specifies the naming and
layout conventions the scanner expects.

## Directory Layout

```
model-packs/<domain>/
  modules/<module-name>/
    tool-adapters/
      <adapter-name>-adapter-v<version>.json
  controllers/
    runtime_adapters.py
    tool_adapters.py
```

## Tool Adapter JSON Files

### Naming Pattern

```
*-adapter-v*.json
```

Examples:
- `calculator-adapter-v1.json`
- `collar-sensor-adapter-v1.json`
- `algebra-parser-adapter-v1.json`

Files that do not match this glob pattern are **ignored** by the scanner.
Legacy `*-adapter-v*.yaml` files are not loaded: the scanner logs a
warning and `verify_repo` reports an error until they are converted to JSON.

### Required Fields

Every adapter file is validated against the JSON Schema and must contain:

| Field | Type | Description |
|---|---|---|
| `id` | string | Globally unique adapter identifier (e.g. `adapter/edu/calculator/v1`) |
| `domain_id` | string | The domain physics ID this adapter belongs to |
| `tool_name` | string | Human-readable adapter name |
| `version` | string | Semantic version |
| `description` | string | What the tool does and when it may be used |
| `input_schema` | object | JSON Schema for input payloads |
| `output_schema` | object | JSON Schema for output payloads |
| `authorization` | object | Who may call and whether entity consent is required |

See `standards/tool-adapter-schema-v1.json` for the full JSON Schema.

### Optional Fields

| Field | Type | Description |
|---|---|---|
| `$schema` | string | Path or URI of the schema, for editors |
| `call_types` | list[string] | Operations this adapter supports |
| `error_handling` | object | Failure strategy and fallback standing orders |

## Runtime Adapter Modules

The scanner discovers Python modules by exact name:

- `controllers/runtime_adapters.py` — Domain-specific state builder, domain step, and turn interpreter
- `controllers/tool_adapters.py` — Python implementations of tool adapter logic

These are keyed in the router index as `<domain>/runtime_adapters` and
`<domain>/tool_adapters`.

## Precedence

Explicit adapter declarations in `runtime-config.json` **always take
precedence** over auto-discovered entries.  The indexer provides a
supplementary discovery layer — it does not override manual configuration.

## Files

| File | Purpose |
|---|---|
| `src/lumina/core/adapter_indexer.py` | Scanner implementation |
| `src/lumina/core/runtime_loader.py` | Integration point (merges discovered adapters) |
| `standards/tool-adapter-schema-v1.json` | Canonical adapter schema |
