# Data Model

**Status:** Frozen. One Alembic baseline revision is generated from this schema. A second migration during the
hackathon means the freeze was broken — stop and escalate (see `CLAUDE.md §7`).

---

## 1. Principles

- SQLite, WAL mode, `foreign_keys=ON`.
- Every user-owned table carries `user_id` and is filtered **in the repository layer**, never in a route.
- IDs are ULIDs (`TEXT`) — sortable by creation time, safe to expose, no enumeration.
- Timestamps are UTC `TEXT` in ISO-8601. Display timezone is a frontend concern.
- JSON columns are used **only** for payloads whose shape is owned by a Pydantic schema and never queried by
  SQL. Anything filtered, sorted, or joined gets a real column.
- Append-only tables (`run_events`, `decisions`, `executions`) have **no** update or delete paths. The Ledger's
  value is that it cannot be edited.

---

## 2. Entity relationship diagram

```mermaid
erDiagram
    users ||--o{ refresh_tokens : "has"
    users ||--o{ source_items : "owns"
    users ||--o{ entities : "owns"
    users ||--o{ runs : "creates"
    users ||--o{ memories : "accumulates"
    users ||--o{ standing_decisions : "sets"

    entities ||--o{ entity_edges : "from"
    source_items }o--o{ entities : "item_entities"

    runs ||--o{ run_events : "emits"
    runs ||--o{ claims : "asserts"
    runs ||--o{ actions : "proposes"
    claims }o--o{ source_items : "claim_citations"
    actions ||--o| decisions : "receives"
    actions ||--o| executions : "produces"
    actions }o--o{ source_items : "action_evidence"
    runs ||--o| standing_decisions : "may originate"
```

---

## 3. Tables

### Identity

**`users`**
| Column | Type | Notes |
|---|---|---|
| `id` | TEXT PK | ULID |
| `email` | TEXT UNIQUE NOT NULL | lowercased on write |
| `display_name` | TEXT NOT NULL | |
| `password_hash` | TEXT NOT NULL | Argon2id — never returned by any endpoint |
| `workspace_seeded` | INTEGER NOT NULL DEFAULT 0 | idempotent demo seeding |
| `created_at` | TEXT NOT NULL | |

**`refresh_tokens`** — enables rotation and reuse detection
| Column | Type | Notes |
|---|---|---|
| `id` | TEXT PK | |
| `user_id` | TEXT FK→users ON DELETE CASCADE | |
| `family_id` | TEXT NOT NULL | all descendants of one login |
| `token_hash` | TEXT NOT NULL | SHA-256; the raw token is never stored |
| `expires_at` | TEXT NOT NULL | |
| `used_at` | TEXT NULL | set on rotation |
| `revoked_at` | TEXT NULL | |

> Reuse of an already-used token revokes the **entire family** — the standard defence against refresh-token theft.

Indexes: `(user_id)`, `(token_hash)` unique, `(family_id)`.

---

### The workspace (connector-sourced)

**`source_items`** — one record per email, event, document, or note
| Column | Type | Notes |
|---|---|---|
| `id` | TEXT PK | |
| `user_id` | TEXT FK | |
| `connector` | TEXT NOT NULL | `simulated` \| `google` |
| `kind` | TEXT NOT NULL | `email` \| `event` \| `document` \| `note` \| `task` |
| `external_id` | TEXT NOT NULL | id in the source system |
| `title` | TEXT NOT NULL | |
| `body` | TEXT | |
| `participants` | JSON | `[{name, email, role}]` |
| `occurred_at` | TEXT NOT NULL | sent / scheduled / modified time |
| `thread_key` | TEXT NULL | groups a conversation |
| `meta` | JSON | connector-specific |

Indexes: `(user_id, occurred_at DESC)`, `(user_id, kind)`, `(thread_key)`, unique `(user_id, connector, external_id)`.

**`entities`** — people, projects, documents, threads, meetings
| Column | Type | Notes |
|---|---|---|
| `id` / `user_id` | TEXT | |
| `kind` | TEXT NOT NULL | `person` \| `project` \| `document` \| `thread` \| `meeting` |
| `label` | TEXT NOT NULL | |
| `normalized_key` | TEXT NOT NULL | for deduplication |
| `meta` | JSON | |

Unique: `(user_id, kind, normalized_key)`.

**`item_entities`** — join
`(source_item_id, entity_id, role)` — PK on the pair. Indexed both directions.

**`entity_edges`** — the graph that produces cross-source intelligence
| Column | Type | Notes |
|---|---|---|
| `src_entity_id` / `dst_entity_id` | TEXT FK | |
| `relation` | TEXT NOT NULL | `participates_in` \| `owns` \| `mentions` \| `depends_on` \| `attached_to` |
| `weight` | REAL NOT NULL DEFAULT 1.0 | |

PK `(src_entity_id, dst_entity_id, relation)`.

> **This is the smallest possible structure that produces "cross-application intelligence."** Two hops from
> *tomorrow's meeting* reach *a document you never shared*, via *a person who appears in both*. No vector database,
> no embeddings — a join.

---

### Runs

**`runs`**
| Column | Type | Notes |
|---|---|---|
| `id` / `user_id` | TEXT | |
| `goal_text` | TEXT NOT NULL | verbatim user input |
| `stage` | TEXT NOT NULL | current stage |
| `status` | TEXT NOT NULL | `running` \| `awaiting_approval` \| `executing` \| `done` \| `closed` \| `failed` \| `degraded` |
| `structured_goal` | JSON | INTERPRET output |
| `context_summary` | JSON | counts + retrieved item ids (bodies stay in `source_items`) |
| `brief_summary` | TEXT | rendered narrative |
| `failure_code` / `failure_message` | TEXT NULL | |
| `parent_run_id` | TEXT NULL FK→runs | set when re-running |
| `created_at` / `completed_at` | TEXT | |

Indexes: `(user_id, created_at DESC)`, `(user_id, status)`.

**`run_events`** — append-only; the stream and the audit trail are the same record
`id`, `run_id`, `seq INTEGER`, `type`, `payload JSON`, `created_at`. Unique `(run_id, seq)`.

> One source of truth for both purposes: a client that reconnects replays from `seq`, and the Ledger reads the same
> rows months later.

**`claims`** — sentences in the Brief
| Column | Type | Notes |
|---|---|---|
| `id` / `run_id` | TEXT | |
| `seq` | INTEGER | order in the Brief |
| `text` | TEXT NOT NULL | |
| `status` | TEXT NOT NULL | `verified` \| `unverified` — set by GROUND, never by the model |

**`claim_citations`** — `(claim_id, source_item_id, excerpt TEXT)`. PK on the pair.
Rows exist only for citations that **resolved**. A claim with no rows renders as `unverified`.

**`actions`**
| Column | Type | Notes |
|---|---|---|
| `id` / `run_id` | TEXT | |
| `seq` | INTEGER | |
| `kind` | TEXT NOT NULL | `send_email` \| `create_event` \| `update_event` \| `share_document` \| `create_note` \| `create_task` |
| `title` | TEXT NOT NULL | one line, imperative |
| `rationale` | TEXT NOT NULL | the "why", footnoted |
| `payload` | JSON NOT NULL | connector-executable; includes drafted content |
| `reversibility` | TEXT NOT NULL | `reversible` \| `time_boxed` \| `irreversible` — **from the connector manifest** |
| `blast_radius` | JSON NOT NULL | `{touches:[], preserves:[]}` — computed |
| `confidence` | REAL NOT NULL | computed (ADR-012) |
| `confidence_inputs` | JSON NOT NULL | the terms, so the UI can explain the number |
| `suppressed_by` | TEXT NULL FK→standing_decisions | set when a rule filtered it |
| `status` | TEXT NOT NULL | `proposed` \| `approved` \| `rejected` \| `deferred` \| `executing` \| `done` \| `failed` \| `undone` |

**`action_evidence`** — `(action_id, source_item_id, excerpt)`.

**`decisions`** — append-only
`id`, `action_id`, `run_id`, `verdict` (`approve`/`reject`/`modify`/`defer`), `reason_chip TEXT NULL`,
`original_payload JSON NULL`, `final_payload JSON NULL`, `evidence_snapshot JSON NOT NULL`, `decided_at`.

> `evidence_snapshot` freezes what the user could see **at the moment they decided**. Without it, the Ledger shows
> today's evidence next to yesterday's decision, which is not an audit trail — it is a rewrite of history.

**`executions`** — append-only
`id`, `action_id`, `attempt INTEGER`, `status`, `result JSON`, `undo_token TEXT NULL`,
`undo_expires_at TEXT NULL`, `verification TEXT NULL` (`verified`/`unverified`/`mismatch`),
`error_code`/`error_message TEXT NULL`, `started_at`/`finished_at`.

---

### Memory

**`memories`** — what Praxis learned
| Column | Type | Notes |
|---|---|---|
| `id` / `user_id` | TEXT | |
| `kind` | TEXT NOT NULL | `project` \| `contact` \| `preference` \| `style` \| `fact` |
| `key` | TEXT NOT NULL | stable identity, for upsert |
| `statement` | TEXT NOT NULL | **plain English, shown verbatim to the user** |
| `payload` | JSON | structured form for retrieval |
| `source_run_id` | TEXT NULL FK | provenance |
| `confidence` | REAL NOT NULL DEFAULT 0.5 | |
| `created_at` / `last_used_at` | TEXT | |
| `revoked_at` | TEXT NULL | soft-delete for audit, filtered from every read |

Unique `(user_id, kind, key)`.

**`standing_decisions`** — the differentiating feature
| Column | Type | Notes |
|---|---|---|
| `id` / `user_id` | TEXT | |
| `statement` | TEXT NOT NULL | e.g. *"Never propose calendar changes after 18:00."* |
| `applies_to_kind` | TEXT NOT NULL | action kind, or `*` |
| `condition` | JSON NOT NULL | machine-evaluable predicate |
| `effect` | TEXT NOT NULL | `suppress` \| `require_individual_approval` \| `prefer` |
| `source_run_id` | TEXT NULL FK | which run produced it |
| `evidence_count` | INTEGER NOT NULL | how many times the pattern was observed before asking |
| `created_at` | TEXT | |
| `revoked_at` | TEXT NULL | revoking is instant and permanent from the user's view |

> Both a **sentence** and a **predicate** are stored deliberately. The sentence is what the user reads and consents
> to; the predicate is what the engine enforces. If the two ever disagree, the sentence is the contract and the
> predicate is the bug.

---

## 4. Indexes

| Table | Index | Serves |
|---|---|---|
| `source_items` | `(user_id, occurred_at DESC)` | retrieval time-window scan |
| `source_items` | `(user_id, kind)` | per-source counts |
| `item_entities` | `(entity_id)`, `(source_item_id)` | graph traversal both ways |
| `entity_edges` | `(src_entity_id)` | one/two-hop expansion |
| `runs` | `(user_id, created_at DESC)` | workspace + ledger lists |
| `run_events` | `(run_id, seq)` unique | stream replay |
| `actions` | `(run_id, seq)` | deck ordering |
| `decisions` | `(run_id)`, `(action_id)` | ledger joins |
| `memories` | `(user_id, kind)` partial `revoked_at IS NULL` | active memory read |
| `standing_decisions` | `(user_id, applies_to_kind)` partial `revoked_at IS NULL` | grounding filter — hot path |

---

## 5. Retention & privacy

| Data | Retention | User control |
|---|---|---|
| Source items | Lifetime of the account | Deleted with the account |
| Runs, claims, actions | Permanent | Not deletable — that is what makes it a ledger |
| Decisions & executions | Permanent, append-only | Not deletable |
| Memories | Until revoked | **Delete, individually, immediately** |
| Standing decisions | Until revoked | **Revoke, individually, immediately** |
| Refresh tokens | 7 days | Revoked on logout |
| Passwords | Argon2id hash only | — |

**Never stored:** raw model prompts containing user content beyond what is already in `source_items`, API keys in
any table, plaintext refresh tokens, third-party OAuth tokens (not applicable to the MVP connector).

The asymmetry is intentional and explained in the UI: **memory is yours to delete; the record of what you approved
is not.** Deletable accountability is not accountability.

---

## 6. Seeding the demo workspace

`SimulatedConnector` seeds from `backend/app/connectors/simulated/fixtures/*.json` on first login, guarded by
`users.workspace_seeded`.

- Deterministic: a fixed seed, dates generated **relative to "today"** so the demo never goes stale.
- ~40 source items across mail, calendar, documents, notes — enough for retrieval to have to discriminate, small
  enough to reason about.
- Contains one deliberately planted, discoverable connection: an unfulfilled commitment, a document that exists but
  was never shared, and a meeting agenda item that depends on both — reachable only by traversing the entity graph.
- Writes go back into `source_items`, so an executed action genuinely changes the workspace and the outcome diff is
  real rather than staged.
