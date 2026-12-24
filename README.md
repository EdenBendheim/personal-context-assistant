# Personal Context Assistant

A communication assistant that retrieves relevant conversation history and the owner's writing examples for a particular contact. The goal is a reviewable draft that sounds appropriate for the recipient and grounds factual claims in inspectable sources.

**December 20 source review.** Select **View cited source** beside a
generated quote to open its full source and provenance. Saving wording or
feedback keeps the reply inputs you have prepared for the next draft.
[Check timestamp and scheduling examples](#scheduling-review-hints)

**December 24 browser review.** Keep your unsaved wording when another tab
saves a newer revision. Compare the competing wording in history before
saving your changes. [Try the two-tab demo](#try-the-two-tab-review-demo)

**December 19 scheduling review.** The browser flags changed or omitted
time zones and dates paired with a different time in the cited quotes.
[See the supported formats and examples](#scheduling-review-hints)

**December 14 scheduling review.** The browser flags explicit dates and clock
times when they are missing from the quotes cited by that draft segment.
[Run the scheduling examples](#scheduling-review-hints)

**December 8 reviewer comparison.** The coordinator can compare complete
reviews from independently shuffled forms. The report identifies disputed
criteria and drafts whose supported-and-complete outcome changes.
[Compare two completed reviews](experiments/REVIEW-WORKFLOW-2026-11-17.md#compare-two-completed-reviews)

**December 5 reply diagnostics.** The coordinator can replay ratings to see
missed actions, mode-level outcomes, and gains or losses on matched cases.
The November 16 archive reproduces five gains and one loss across 18 pairs.
[Replay the diagnostics](experiments/REPLY-PROMPTS-2026-11-16.md#replay-action-counts-and-paired-outcomes)

**December 4 offline reply review.** The masked form shows pending drafts
and lets reviewers download and resume partial ratings. The held-out
source audit finds all required evidence in 10 of 10 contextual attempts.
Independent human ratings are still pending.
[Resume a review](experiments/REVIEW-WORKFLOW-2026-11-17.md#resume-a-partial-review) ·
[Replay source coverage](examples/reply_quality_evaluation/README.md#replay-required-source-coverage)

**December 3 import excerpts.** Inspect the first five new messages before
applying a browser import. Each excerpt shows the participants, normalized
time, and source identifiers. The preview count covers the entire import.
[Try the walkthrough](#try-a-browser-import)

**November 29 Discord imports** — Preview an outbound Discord CSV in the
browser with an explicit contact and channel. The preview shows the mapping
and reports malformed CSV records by line. The imported messages can be
cited in a draft. [Try the walkthrough](#try-a-browser-discord-import)

**November 24 MBOX imports** — Preview a small Gmail or standard MBOX export
in the browser, see why records were skipped, and draft from the imported
conversation. [Try the synthetic MBOX walkthrough](#try-a-browser-mbox-import)

**November 23 browser imports** — Start with an empty local database, preview
a JSONL export and import the reviewed messages. New contacts appear without a
page reload. The workspace preserves draft edits and checks whether imported
messages changed the sources for the open review.
[Try the synthetic walkthrough](#try-a-browser-import)

**November 22 staged imports** — CLI preview and apply stage normalized
records and duplicate decisions in a disposable local SQLite database.
A 20,000-message synthetic smoke run reproduced the previous preview digest,
imported all messages under a guard and rejected reuse of the stale digest.
[Import behavior and limits](#preview-before-importing)

**November 21 import preview** — JSONL inspection reports invalid UTF-8 and
duplicate JSON fields at their own record numbers. Preview checks only
export-relevant IDs and fingerprints. Pass the preview digest to guarded
apply to commit the reviewed plan after a transactional recheck.
[Preview and apply commands](#preview-before-importing)

**November 17 review workflow** — Try v5 through the draft CLI or review server,
and collect independent ratings in a local HTML form. Reviews can be resumed,
checked for completion and compared for specific disagreements. Two real local
requests verified the entry points and saved-review gate. Human ratings and
browser visual QA remain pending.
[Walkthrough, observed draft and limitations](experiments/REVIEW-WORKFLOW-2026-11-17.md)

**November 16 prompt study** — The experimental v5 prompt asks the model to
check each requested action. In a masked assistant review of six held-out
synthetic cases, v5 produced seven supported, complete replies in 18 attempts
versus three for v4. Invalid JSON, unsupported claims and independent
human ratings remain open. [Prompt study and replay](experiments/REPLY-PROMPTS-2026-11-16.md)

**November 15 reply quality audit** — The review CLI masks decoder labels,
records separate judgments for factual support and task completion, and retains
rejected and skipped attempts in the score. In an assistant audit of 27 archived
synthetic attempts, zero passed both checks. Six new held-out cases are ready
for a declared model run and independent review.
[Development ratings and replay](experiments/REPLY-QUALITY-2026-11-15.md) ·
[Held-out fixture](examples/reply_quality_evaluation/README.md)

**November 13 decoder comparison:** a flat schema and the union schema each
produced one draft for review in nine requests. The flat schema also produced
two mixed reply and abstention responses that the validator rejected.
Prompt-only output yielded seven drafts for review, with factual support and
task completion still open. [Results and examples](experiments/REPLY-UNION-2026-11-13.md).

**November 10 decoder diagnostic:** a paired local 7B development run isolated
Ollama's response-format constraint with identical prompts and sources. With
the constraint, eight of nine attempts abstained. With the schema only in the
prompt, seven drafts reached review and two failed citation checks. Inspection
found unsupported claims and missed reply goals. Human quality ratings remain
pending. [Protocol, evidence and next experiment](experiments/REPLY-FORMAT-2026-11-10.md).

**November 9 reply-task update:** the CLI and review browser accept an incoming
message and reply goal, saved with the packet while preserving legacy hashes.
Abstention reasons now survive in study reports. A paired local 7B development
diagnostic produced one draft requiring review out of nine explicit-task attempts,
versus none for topic-only input. Eight still abstained; the lone draft adds
assurance beyond its source. Useful personalized replies remain unproven.
[Inputs, outcomes, commands and limitations](experiments/REPLY-INTENT-2026-11-09.md).

**Status — November 2, 2026:** working ingestion, contact-scoped retrieval,
editable memory and persistent draft review. Bounded histories preserve unsaved
edits. Real local Qwen chat and Nomic embedding inference now run with pinned
identity/file receipts. Nomic ties the lexical baseline on 14 established
synthetic evaluation cases; the small chat model mostly abstains and produces
weak or unsupported drafts. Human review remains required. See the
[measured results and failures](experiments/LOCAL-INFERENCE-2026-11-01.md).
Contact removal is snapshot-bound and atomic; external exports, backups and
physical storage remnants remain outside database removal.

**November 2 evidence update:** opt-in CLI thread neighbors recover missing
followup details while retaining owner/source/thread/time boundaries and exact
seed provenance. On a separate fixed stress set, required-source coverage rises
from 0/6 to 4/6 evaluation contacts. A paired local 7B run still abstains on every
request: better source coverage has not demonstrated better replies. The browser
and saved-review defaults stay lexical. [Results and limitations](experiments/FOLLOWUP-EVIDENCE-2026-11-02.md).

**October 28 update:** memory summaries and correction histories now have bounded
cursor pages. The browser loads 25 at a time and preserves unsaved wording when
loading more; current memory inspection retains source and cutoff annotations.

**November 1 history update:** draft wording and feedback now have separate
owner-scoped cursor pages. The browser loads 25 at a time, preserving unsaved
draft/memory wording and review notes when loading more. Current inspection
avoids eagerly returning all ratings; compatibility full-history APIs remain.

## Working now

- Normalized JSONL, plain-text Gmail/standard MBOX, and outbound Discord export CSV ingestion.
- SQLite persistence, provider-ID and normalized-content deduplication, and atomic imports.
- Lexical retrieval restricted to the selected pair of participants, with an exclusive timestamp cutoff to prevent future conversation leakage.
- A separate view of the owner's outbound style examples, rather than treating another person's writing as the owner's style.
- Source, message ID, thread, participants, and timestamp retained on every retrieved result.
- Import preview counts valid, invalid, skipped, and duplicate records across JSONL, MBOX, and Discord CSV. Invalid files are rejected before any database writes.
- A versioned benchmark with disjoint development/evaluation conversations, source labels, exclusive cutoffs, and future/cross-contact distractors. CI fails on missing expected context or boundary violations.
- Human-reviewed facts/preferences scoped to one contact, with cited immutable revisions, correction history, explicit withdrawal, and stale-editor protection.
- Generic, context-only, and personalized review packets; a deterministic extractive provider, literal-quote citation checks, insufficient-history handling, and context-change detection before returning a draft.

This first retrieval baseline deliberately needs no API key, model download, or external service. It provides a measurable comparison for the embedding-based version.

### Inspect an installed local model

`python -m personal_context.local_identity --model EXACT_INSTALLED_TAG
--confirm-local-only --capability completion` (one line) records the loopback
runtime version, exact inventory digest, capabilities and a hash of show metadata.
Use `--expected-digest SHA256` to refuse a changed tag. Optional paired
`--model-directory DIR --manifest FILE` verifies every local blob and binds either
a direct manifest or an exactly equivalent retained registry manifest. Paths and
model bytes are omitted from the receipt. No model is pulled or inference run by
this command; no redirects/proxies/cloud fallback. Cloud-disabled configuration
still needs independent confirmation ([Ollama FAQ](https://docs.ollama.com/faq)).
These are integrity receipts, not producer authentication or model-quality scores.
Chat/server and embedding CLIs also accept `--expected-model-digest SHA256`.
Pinned providers retain the inspected identity in provenance, recheck it around
every inference request and require the response to name that model. A changed
tag, runtime or show receipt fails without fallback. Unpinned compatibility
behavior is retained; pinning does not automate factual or style review.

### Optional embedding search

`neighbors.NeighborSearch(store, window=1)` is a separate opt-in lexical adapter.
It keeps lexical hits first, then adds up to one preceding/following message per
hit in the same provider/thread, within 24 hours. All messages are filtered by
the owner/contact pair and exclusive cutoff before expansion; a 128-candidate
cap fails explicitly. Results keep source IDs and identify the originating seed.
The total result limit still applies, so seeds can consume the entire budget.
Neighbor scores are inherited seed scores, not relevance or factual confidence.
No unmatched conversation is added, and outbound style selection stays unchanged.
The draft CLI, evidence audit and live reply-study CLI accept
`--neighbor-window 1` (or 2) to use it explicitly. The result records the retrieval
policy, and neighbor evidence retains the exact originating seed in provenance.
`0` preserves the original lexical packet fingerprints. Saved reviews and the
browser keep their current retrieval policy; no stored packet is migrated.
The draft CLI can initialize memory schema as before; it is not a read-only tool.

`python -m personal_context.frozen_retrieval select examples/benchmark/manifest.json
runs/development-freeze.json --model TAG --expected-model-digest SHA256
--confirm-local-only` selects from cosine thresholds 0.2/0.4/0.6/0.8 using only
development cases (one line). It requires zero boundary violations and maximizes
the harmonic mean of macro precision/recall, then precision, then threshold.
The exclusive-create receipt records every candidate, exact provider settings,
benchmark and Python source hashes. Run the same command with `evaluate` to use
the frozen threshold on evaluation cases; changed setup or receipts are refused.
The receipt detects accidental changes, not malicious rewriting. These established
synthetic cases are regression evidence, not fresh real-user reply evaluation.

`embeddings.EmbeddingProvider` defines an explicit batch encoder interface.
`embed_validated` bounds inputs and checks one nonzero finite vector per text,
consistent dimensions and normalized cosine scoring. It preserves the caller's
input list. This module contains no learned model or network client; synthetic
vector checks are contract tests, not semantic retrieval or reply-quality results.

`semantic.EmbeddingSearch(store, provider)` is an opt-in cosine retriever with
the same source/participant/exclusive-cutoff result contract. It filters history
before encoding, rechecks sources afterward, retains outbound-only style examples,
and fails if more than 128 eligible messages would need encoding. It does not
silently truncate history or cache vectors. The lexical baseline remains unchanged.
Synthetic synonym vectors demonstrate routing/boundaries, not learned model quality.

`local_embeddings.OllamaEmbeddingProvider` implements this interface through
Ollama's [`POST /api/embed`](https://docs.ollama.com/api/embed). It requires an
explicit model name and confirmation that the local daemon has cloud disabled.
Only a literal loopback HTTP endpoint is allowed; there are no proxies, redirects,
model downloads or fallbacks. Requests disable input truncation, use bounded
timeouts, unload afterward and reject malformed/oversized responses. Tests use
a synthetic HTTP fixture. The first real Nomic run ties the lexical baseline;
its development freeze, exact model receipts and limitations are in the report above.

After importing the synthetic demo, an **already installed** embedding model can
be tried separately from the default lexical CLI. First configure your Ollama
daemon with cloud disabled; `--confirm-local-only` records your confirmation,
not an automated inspection of its settings. Replace `YOUR_INSTALLED_MODEL`:

```sh
PYTHONPATH=src python3 -m personal_context.embedding_cli 'demo' \
  --db data/demo.sqlite --model YOUR_INSTALLED_MODEL --confirm-local-only \
  --owner owner@example.invalid --contact alex@example.invalid \
  --before 2026-09-04T00:00:00Z --min-score 0.2
```

This opens an existing database read-only and prints source-bearing results plus
requested provider/threshold settings. It creates no database, persists no vectors
and returns an error without lexical fallback if inference fails. The default
threshold is untuned; cosine scores are not probabilities. Drafting and the review
UI still use lexical retrieval. Large-history batching/indexing remains pending.

### Compare retrieval on fixed cases

With the same already installed, cloud-disabled local embedding model:

```sh
PYTHONPATH=src python3 -m personal_context.retrieval_comparison \
  examples/benchmark/manifest.json --model YOUR_INSTALLED_MODEL \
  --confirm-local-only --split development --min-score 0.2
```

The paired report evaluates both backends on identical source records, cases,
cutoffs and limits. It retains the benchmark fingerprint, requested model/settings,
threshold, per-case missing/unexpected IDs, boundary violations and metric deltas.
It omits message bodies. Exit 1 means at least one backend missed an expected
result, returned an unexpected result or violated a boundary; inference/config
errors exit 2 without a successful report. Failed scores are not hidden.

Choose settings on development cases, freeze the configuration, then use
`--split evaluation`. Do not tune on evaluation results. Current checks use
handwritten synthetic vectors to exercise the comparison, including a worse
embedding result. They are not evidence of learned retrieval improvement. A real
run must additionally record the model weights/runtime; a requested model name
alone does not establish reproducibility or model identity. This benchmark does
not measure reply quality, style or factual entailment.

## Try the synthetic demo

Python 3.11+; no runtime dependencies. All demo participants and messages are invented.

```sh
export PYTHONPATH=src
python3 -m personal_context.cli --db data/demo.sqlite import examples/synthetic.jsonl --preview
python3 -m personal_context.cli --db data/demo.sqlite import examples/synthetic.jsonl
python3 -m personal_context.cli --db data/demo.sqlite search demo \
  --owner owner@example.invalid --contact alex@example.invalid \
  --before 2026-09-04T00:00:00Z
python3 -m personal_context.cli --db data/demo.sqlite style \
  --owner owner@example.invalid --contact alex@example.invalid \
  --before 2026-09-04T00:00:00Z
python3 -m unittest discover -s tests -v
```

Reimporting the fixture inserts zero additional messages. The October message is excluded by the cutoff; Riley's conversation never enters Alex's context. Both `search` and `style` open an existing database read-only. A missing or unsupported store returns exit 2 without creating directories, creating an empty database or migrating its schema; only an explicit import can create a store.

## Preview before importing

Preview leaves a missing database and parent directory absent. For an
existing database it uses one read-only snapshot and indexed lookups for
provider IDs and normalized fingerprints encountered in the export. Reports
contain exact counts and the first 100 record numbers and generic reasons.
`errors_omitted` reports additional errors. `skip_reasons` gives exact counts
by reason for skipped records. JSONL and CSV use
physical line numbers. MBOX counts mail items, which can produce multiple
directed messages.

Malformed JSONL lines are reported individually, including invalid UTF-8,
duplicate JSON fields and malformed Unicode strings. A malformed record or
changed provider ID blocks the import. `valid` includes structurally valid
duplicate and conflicting records. `would_insert` counts unique candidates,
even in a blocked plan. Blank JSONL lines, HTML-only MBOX mail and empty
outbound Discord messages are skipped. Ordinary import reports the actual
`inserted` count, which can differ from the preview after concurrent changes.

For a guarded import, preview first, inspect the counts, then copy its
`preview_sha256` into the second command. Run with the same database path,
format and import options.

```sh
python3 -m personal_context.cli --db data/demo.sqlite import examples/synthetic.jsonl --preview
python3 -m personal_context.cli --db data/demo.sqlite import examples/synthetic.jsonl --expect-preview SHA256
```

The digest covers the resolved database path, normalized input records and
their insert, duplicate or skip decisions. A blocked preview returns a null
digest. Guarded apply checks for a match before creating a missing database
and checks again under the write lock. A mismatch, including a conflict on a
previously duplicate alias, leaves the messages as they were. Unrelated
database changes and formatting changes that preserve the normalized records
can keep a preview valid. A successful guarded import that inserted messages
requires a fresh preview before reimport.

CLI preview and both apply modes stage the parsed rows, duplicate keys and
candidate positions in a disposable SQLite database in a private temporary
directory. The application parses the source once per command and streams
verified candidates into one destination transaction. Scratch space grows
with the export and is removed when the command exits normally or handles an
error. Parsing still requires space for individual records and the MBOX
reader retains its mail index. The Python `plan_import` convenience API still
returns a list of candidates. Keep exports and previews local.

In a single local smoke run with 20,000 synthetic JSONL messages, preview
peak process memory was 28.7 MiB, compared with 48.9 MiB at the November 21
revision. Preview took 0.75 seconds versus 0.42 seconds in that run. These
figures describe this fixture and machine.

## Import contract

JSONL requires string fields `id`, `source`, `thread`, `author`, `recipient`, `timestamp`, and `body`. Timestamps must carry a timezone. Each record describes one directed message. Participant identifiers are case-folded; use stable account identifiers rather than display names.

MBOX import skips HTML-only mail and excludes attached and encapsulated mail from message bodies. A nonempty export must start with a `From ` envelope, and corrupt Base64 or undecodable plain text blocks apply. It emits one record per `To` recipient and uses `X-GM-THRID` or the first `References` ID when available. Other mail headers, group-chat membership, rich text, and HTML conversion are outside this first version. Quote cleanup is a heuristic and should be inspected when building an evaluation set.

Discord CSV import expects `ID`, `Timestamp`, and `Contents`, with explicit `--owner`, `--contact`, and `--thread`. The preview binds the normalized owner, contact, and channel even if every row is skipped. Run a fresh preview for older Discord CLI digests. The account's export contains its own messages; this importer does not invent missing incoming messages. Naive Discord export timestamps are treated as UTC. Prefer normalized JSONL if your export differs.

Real exports belong in ignored `exports/` or `data/` directories. Only synthetic fixtures belong in the public repository. The CLI imports local files and displays context; it has no message-sending integration.

## Run the fixed retrieval benchmark

```sh
export PYTHONPATH=src
python3 -m personal_context.evaluation examples/benchmark/manifest.json
python3 -m personal_context.evaluation examples/benchmark/manifest.json --split development
```

The fixture contains **31 invented messages in seven conversations**, with six development cases and 14 held-out evaluation cases. Cases specify the owner, contact, conversation, cutoff, query, expected source/message pairs, expected outbound examples, and forbidden records. The benchmark includes a contact with only incoming history and a case with no history before the cutoff. It uses an in-memory database and needs no private export, provider, or API key.

Reports include per-case recall/precision, missing source IDs, outbound-example coverage, boundary violations, and a SHA-256 fingerprint of the manifest plus fixture. Empty relevant sets have undefined recall (`null`); returning nothing scores precision 1 only when nothing is relevant. Aggregate recall averages cases with positive labels. Reports omit message bodies. The command exits 1 for a retrieval regression; CI runs both partitions with `--split all`.

The current lexical baseline retrieves all labeled context with no boundary violations on this small fixture. These are transparent regression cases, not a blind real-user study or evidence that generated replies sound like anyone. The conversation partitions are for future fitting/comparisons; this baseline performs no training. Growing a sufficiently diverse reply benchmark and evaluating drafting quality remain necessary.

## Real-provider synthetic reply study

`python -m personal_context.live_generation examples/local_reply/manifest.json
--local-model EXACT_TAG --expected-model-digest SHA256 --confirm-local-only
--split development` (one line) runs four invented situations in three modes.
The evaluation conversations are disjoint and should be run after freezing model,
prompt and generation settings. Inputs are bounded, use invented participants,
and the command does not save reviews or send messages. Rejections, abstentions,
provider-call counts and end-to-end latency remain visible; a rejected attempt
makes the CLI exit 1. Reference facts support human inspection, not an automated
semantic or style score. This separate study does not replace the 13 scripted
contract cases or demonstrate owner-style imitation.

## Evaluation direction

[A separate twelve-case followup stress set](examples/reply_followups/PROTOCOL.md)
declares a fixed window-0/window-1 comparison, intentional no-seed/time-gap/thread
limits and a larger local model before inspecting outcomes. `--validate-only` on
the evidence audit checks source labels and fixture hashes without running
retrieval or inference; CI validates these inputs. It is not a broad real-user set.

`python -m personal_context.evidence_coverage examples/local_reply/manifest.json
examples/local_reply/coverage.json --split all` (one line) audits whether each
reply packet contains its author-labeled required source IDs. The annotations
bind the unchanged study bytes and reject foreign, future, unknown or duplicate
sources. This exposes the equipment/tripod retrieval omission separately from
model output. Exit 1 means missing contextual evidence; no model is run, message
bodies are omitted, and coverage is not reply quality or precision over extra sources.

Compare generic drafting, lexical context, embedding context, and contact-specific examples on the same held-out reply situations. Split by thread and time. Track source support, recipient/style preference in blinded comparisons, useful edits, latency, and cost. A low retrieval loss alone does not establish that drafts are better.

## Review and edit cited memory

`MemoryWorkspace.page(contact=..., before=..., limit=25, cursor=...)` returns
`items` and `next_cursor`, with current revisions and source/cutoff annotations
but no full revision histories. Limits are 1–100. Order uses immutable creation
time and ID, so an edit cannot move an unseen item behind the cursor. Cursors
must belong to the owner's selected contact; removed cursors require a reload.
`get(id, before=..., include_history=False)` inspects one current revision.
These reads preserve caller transactions and share a source-consistent SQLite
snapshot. The older list/get contracts remain available.

`history_page(id, limit=25, cursor=REVISION)` returns at most 100 revisions,
newest first, with `items` and an optional integer `next_cursor`. New corrections
do not shift an older page. Each revision includes its cited sources and their
current availability; another contact's moved source body stays hidden. Core
memory writes now retrieve only the revision they appended. Compatibility APIs
that explicitly return complete histories remain unbounded.

The owner-fixed local API exposes `GET /api/memory/page?contact=...&before=...`
with optional `limit` and memory-ID `cursor`, `GET /api/memory/ID/current?before=...`,
and `GET /api/memory/ID/history/page?limit=...&cursor=REVISION`. The paged routes
return `items` and `next_cursor`. All require the launch token, reject owner
overrides/repeated parameters, and retain moved-source body redaction. Older
routes keep their compatibility response shapes.

The memory panel offers **Load more memories**, **Refresh memories**, and
**Load older memory revisions**. Loading another page preserves the selected
memory, unsaved memory wording and unsaved draft. Opening an item loads current
sources and 25 recent revisions; older revisions are inspected explicitly.
Refresh keeps an edited old item selected even if it lies outside the first
page. Changing contacts clears page state after the unsaved-edit prompt. Legacy
write/detail responses can still contain complete histories; large-export
streaming and real-model quality evaluation remain separate pending work.

Memory is an explicitly reviewed fact or preference, not an automatically extracted claim. Each active revision must cite at least one existing `(source, message_id)` in the exact owner/contact conversation. The store pins each source's content fingerprint; removed or changed messages invalidate the memory in context. Provenance records let a person inspect support; they do not automatically prove that a sentence follows from its citations.

Run the complete synthetic correction/withdrawal walkthrough without writing a database:

```sh
export PYTHONPATH=src
python3 -m personal_context.memory_demo
```

For a local database imported using the earlier demo commands:

```sh
python3 -m personal_context.memory_cli --db data/demo.sqlite add \
  --owner owner@example.invalid --contact alex@example.invalid --kind fact \
  --text 'The Thursday demo should include a retrieval example.' \
  --source gmail 1 --source gmail 2 --reason 'Reviewed the demo discussion'
python3 -m personal_context.memory_cli --db data/demo.sqlite list \
  --owner owner@example.invalid --contact alex@example.invalid \
  --before 2026-10-05T00:00:00Z
```

The add/list result contains `memory_id` and `revision`. Use that ID with `history ID`, `update ID --expected-revision N --text ... --source PROVIDER ID --reason ...`, or `revoke ID --expected-revision N --reason ...`. Update/revoke require the revision the editor reviewed; a concurrent newer revision is rejected. Edits are atomic and do not commit unrelated pending message changes. Scope and kind are immutable; a revoked item cannot be restored through update. Create a new reviewed item if necessary.

Revisions default to the current UTC time; `--at` supplies an explicit timezone-aware effective time for imported history or controlled evaluations. Supporting messages cannot be later than their revision, and revision times must increase strictly. Context chooses the latest revision **strictly before** `--before`, so a later correction cannot leak backward. Withdrawal overrides historical retrieval too, preventing reuse of a memory the owner has explicitly withdrawn.

Withdrawal is an exclusion tombstone, **not permanent erasure**: history retains previous text, reasons, and source IDs for review. Current database removal is a separate explicit preview/confirmation workflow below; raw-export deletion remains planned. Memory is local SQLite data; keep its database in ignored `data/`. There is no automatic memory extraction or message sending.

## Build a draft for review

```sh
export PYTHONPATH=src
python3 -m personal_context.draft_demo
python3 -m personal_context.draft_cli --db data/demo.sqlite \
  --owner owner@example.invalid --contact alex@example.invalid \
  --before 2026-09-04T00:00:00Z --query demo --mode personalized
```

The demo uses invented messages in memory. The CLI reads an existing imported store; it does not create a missing database or send anything. Reports contain `draft_text`, `citations`, an inspectable `packet`, its fingerprint, review notes, and a status:

- `generic`: a template using the supplied topic; no conversation or memory retrieval.
- `context`: matching past messages from the selected participant pair.
- `personalized`: matching messages plus reviewed, valid memory and the owner's outbound writing examples for that contact. These examples are available to the provider, but the current extractive provider does not imitate their style.
- `needs_history`: contextual/personalized mode has no factual evidence, even if style-only examples exist. The provider is not called and the draft is empty.
- `needs_review`: a template with at most three labeled historical quotes and a place for the person to add a response or next step. This status does not mean ready to send.

`QuoteProvider` accepts an isolated copy of the review packet and returns `CitedQuote` selections. Unknown references, style-only citations, nonliteral quotes, duplicates, and oversized proposals are rejected. Each quote retains message provenance or a memory revision with its supporting source IDs. The engine rebuilds the packet after provider selection: source edits, withdrawals, or changed retrieval during that call require a new review. The fixed retrieval benchmark remains unchanged; drafting has separate synthetic development tests and a CI walkthrough.

This is an **extractive template baseline**, not a generative reply model. Literal matching establishes where a quote came from; it does not prove that a truncated quote preserves meaning, that old information is still true, or that a reviewed memory is entailed by its sources. A language-model provider needs additional semantic support checks and reply-quality evaluation. There is no API request or paid service. Reports include message bodies and memory text, so real output belongs in ignored `drafts/`, `runs/`, or `data/`, never a public fixture.

See [PLAN.md](PLAN.md) for milestones and [DEVLOG.md](DEVLOG.md) for actual completed work.

## Save and revisit draft reviews

`Reviews(store).create(DraftRequest(...))` saves a generated packet and its original citations in the local SQLite store. `get(id, owner=...)`, `edit(id, owner=..., expected_revision=N, text=...)`, `history(id, owner=...)`, and `list(owner=..., contact=...)` provide owner-scoped access. Edits preserve whitespace, the immutable original, and earlier wording. A stale editor is rejected; saving unchanged wording adds no revision. A cold-start result is returned without saving an empty review.

Each loaded review reports `context_current`: the same contact/topic/cutoff packet is rebuilt and compared with the original fingerprint. Saved history remains inspectable when source content changes; it is not permanently erased. Private drafts remain in the ignored database, and saving is not sending. The browser interface below uses this persistence layer.

### Record feedback on the wording you reviewed

`feedback(id, owner=..., expected_revision=N, decision="usable"|"needs_work"|"rejected", retrieval="useful"|"incorrect"|"not_rated", style="appropriate"|"needs_edit"|"not_rated", notes="...")` records a local assessment. Marking stale-context drafts usable is rejected; rejection/needs-work feedback still helps diagnose failures. This is a review label, not sending or automatic factual validation of edited prose.

`feedback_history` preserves earlier assessments. `summary(owner=..., contact=...)` counts only the latest assessment of each current draft revision whose source context is still current, so re-rating cannot inflate the sample and an edit needs a new rating. Deleted or edited sources and withdrawn memory exclude earlier ratings from current decision/retrieval/style/support totals. Separate `stale_context_reviews` and `stale_context_ratings` counts explain exclusions; feedback history remains inspectable. Memory changes refresh these counts in the browser. It also counts changed drafts and reports word multiset overlap against the original template. Overlap ignores word order; these subjective development measurements do not establish held-out reply quality. Empty samples report a null overlap.

## Local review API

```sh
export PYTHONPATH=src
python3 -m personal_context.review_server --db data/demo.sqlite \
  --owner owner@example.invalid --port 8765
```

The server opens an existing database by default. Pass `--initialize` to create an empty database in an existing directory. The server binds only to `127.0.0.1` and prints its URL and a random per-launch bearer token to the local terminal. Requests use `Authorization: Bearer TOKEN`. Keep that token local. `GET /api/contacts` lists only this owner's conversations. `GET /api/reviews?contact=...`, `GET /api/reviews/ID`, and `GET /api/summary?contact=...` inspect saved work. `POST /api/reviews` takes contact/before/query and optional mode/limit; `/api/reviews/ID/edit` and `/feedback` use the fields described above. The owner is fixed at launch; a request cannot override it. `GET /api/reviews/page?contact=...` provides 25 saved reviews at a time (configurable `limit` from 1 to 100), topic/mode/revision metadata and an optional `next_cursor`. Supply that review ID as `cursor` for the next page. The cursor must belong to this owner/contact. Ordering uses creation time plus review ID, so new reviews do not shift an in-progress page. A removed cursor requires a list reload. The older `/api/reviews` route remains capped at 100 for compatibility.

Responses are uncached. Unexpected Host/Origin headers and unauthenticated API reads/writes are rejected; there is no cross-origin access. JSON bodies are bounded and each request uses its own SQLite connection. Conflicting edits/usable labels return HTTP 409. An authenticated `GET /api/reviews/ID/state` checks the owner’s saved revision and source freshness without returning wording or citations. Traffic paths and message bodies are not logged. This local single-user server is not an internet deployment service. There is no sending endpoint.

## Review in the browser

Start the server using the command above and open the printed `http://127.0.0.1:PORT/` URL. The page obtains its API token from a per-launch, uncached bootstrap; no token goes in a URL or browser storage.

1. Select a contact, topic, exclusive ISO cutoff, and draft mode; create a review. Saved-review labels include their topic and revision; use **Load older reviews** to browse beyond the first page without discarding open or unsaved wording.
2. Inspect historical message/memory snippets, source provenance, and separate outbound writing examples.
3. Edit and save wording. Save unsaved wording before rating. If another tab saves a newer revision, choose **Open latest and keep my wording** to carry your changes into the latest editor and inspect the saved wording history.
4. Record a decision plus retrieval/style feedback. Reopen the saved review after a restart to inspect revisions and earlier ratings.

Contact changes and navigation protect unsaved wording. The interface uses text nodes for message content, a restrictive content-security policy, no external assets, and a responsive layout. A changed-context review cannot be marked usable until rebuilt. Citations still describe the original extractive quotes; they do not automatically validate your edited prose. Cited memory can be created, corrected, and withdrawn in the same workspace.

### Try the two-tab review demo

Run from the repository root.

```sh
PYTHONPATH=src python3 -m personal_context.review_conflict_demo
```

The demo seeds a temporary database with invented messages, prints its
loopback URL, and removes the database on a normal exit. It uses the
built-in extractive draft engine.

1. In the first tab, select `alex@example.invalid`, enter `demo` as the
   topic and `2026-09-04T00:00:00Z` as the cutoff, then create a review.
2. In a second tab, open the same URL and reopen the saved review. Change
   the wording and save revision 2.
3. In the first tab, enter different wording and click **Save wording**.
   The notice identifies the newer revision and keeps what you typed.
4. Choose **Open latest and keep my wording**. Compare your edits with
   revision 2 in **Wording history**, then save revision 3 and review it
   before recording feedback.

### Try a browser import

From the repository root, start with a fresh temporary database.

```sh
demo_dir=$(mktemp -d)
PYTHONPATH=src python3 -m personal_context.review_server \
  --db "$demo_dir/messages.sqlite" --owner owner@example.invalid --port 0 --initialize
```

1. Open the printed local URL. In **Import messages**, choose
   `examples/synthetic.jsonl` and click **Preview import**. The preview shows
   five new messages. Open **Message excerpts (5 of 5 new)** to compare a
   message's sender, recipient, time, source, ID, and thread with the export.
2. Click **Import reviewed messages** to add all five. The contact picker
   now lists Alex and Riley.
3. Select `alex@example.invalid` and enter `Thursday demo` with a cutoff of
   `2026-09-04T00:00:00Z`. Click **Create review** and inspect the cited
   September messages. Riley's messages and Alex's October message fall outside
   this review's contact or cutoff.
4. Select the same file again and preview it. The report shows five duplicates
   and leaves the import button disabled. The excerpt list is empty.

For larger imports, the preview shows the first five new messages in
export order. It shows up to 160 characters of each normalized body.
Long source fields also end with an ellipsis. The import adds every new
message in the count when the reviewed plan still matches. If another
import changes that plan, preview it again before applying.

### Try a browser MBOX import

From the repository root, copy the example to a temporary directory and start
the local review server.

```sh
demo_dir=$(mktemp -d)
cp examples/synthetic-mail.mbox.example "$demo_dir/demo.mbox"
PYTHONPATH=src python3 -m personal_context.review_server \
  --db "$demo_dir/messages.sqlite" --owner owner@example.invalid --port 0 --initialize
```

1. Open the local URL and select **Gmail or standard MBOX** under **Import
   messages**. Choose `demo.mbox` from the temporary directory and preview it.
   Expect three new directed messages and three skips. Two records fall outside
   the owner’s conversation history and one has an HTML-only body.
2. Import the reviewed messages, select `alex@example.invalid`, and create a
   review for `Thursday demo` with a cutoff of `2026-09-02T00:00:00Z`. The
   draft cites the two imported messages for Alex.
3. Preview the same MBOX again to see three duplicates and zero new messages.

### Try a browser Discord import

Start the local review server with a fresh temporary database.

```sh
demo_dir=$(mktemp -d)
PYTHONPATH=src python3 -m personal_context.review_server \
  --db "$demo_dir/messages.sqlite" --owner owner@example.invalid --port 0 --initialize
```

1. Under **Import messages**, select **Discord CSV** and choose
   `examples/synthetic-discord.csv`. Enter `alex@example.invalid` for the contact
   and `demo-channel` for the channel ID.
2. Preview the file and check the displayed mapping. Expect two new messages
   and one empty outbound record skipped. Click **Import reviewed messages**.
3. Select Alex and create a review for `Thursday demo` with a cutoff of
   `2026-09-02T00:00:00Z`. Inspect the Discord sources, including the multiline
   agenda.

For a real package, choose the CSV for one direct conversation and enter
its channel ID. Reuse the same contact identifier across imports for that
person. Discord’s package supplies the owner's outbound messages only.
The server uses the launch owner as the author. Changing the contact or
channel requires another preview.

Browser imports accept raw normalized JSONL, MBOX, or Discord CSV files up
to 1 MiB. Extract MBOX and CSV files from their archives before uploading.
MBOX uses `From` and `To` to select mail involving the launch owner. An outbound
message can add one record per `To` recipient, and an inbound message adds the
owner’s copy. HTML-only mail is skipped, and attached or encapsulated mail is
excluded from quoted bodies. CLI MBOX imports include all `To` recipients.

Errors and conflicts block apply. The preview gives up to 100 diagnostics
with line numbers for JSONL, starting line numbers for CSV, and mail item
numbers for MBOX. CSV parsing stops at a quoting or field-size error because
the next record boundary may be unclear. For larger files, use the CLI.
[CLI import commands](#preview-before-importing)

For local API clients, POST raw bytes to `/api/import/preview` and
`/api/import/apply` with `application/x-ndjson`, `application/mbox`, or
`text/csv` as the content type. Supply URL-encoded `contact` and `thread`
query parameters for CSV. Both calls require the bearer token. Apply also
requires the preview's `preview_sha256` in `X-Import-Preview`. The server
rechecks the format, normalized records, owner, mapping and duplicate
decisions inside the write transaction. HTTP 409 requires a fresh preview.

### Edit memory in the workspace

Create a draft with source history, then choose supporting messages in **Reviewed memory**, write a fact/preference and a reason, and save. Select an existing item to inspect its revisions and current supporting message text, correct its wording/citations, or withdraw it with a reason. The selected kind/contact stays fixed. Source text is inspected only within the owner's exact conversation; a removed, changed, or moved source is marked unavailable/invalid.

Browser edits use the real current time and expected revision numbers. The panel distinguishes the latest editable revision from the revision eligible at the selected draft cutoff. Use **Use current time as draft cutoff** and create a new review to include a new correction. Withdrawal also suppresses historical reuse and marks affected saved draft context stale. The immutable saved packet and memory audit still retain previous text; withdrawal is not erasure. The interface lists the latest 100 memory items/reviews per contact; history is unpaginated in this prototype.

API equivalents: `GET /api/memory?contact=...&before=...`, `GET /api/memory/ID`, `POST /api/memory` with contact/kind/text/sources/reason, `POST /api/memory/ID/edit` with expected_revision/text/sources/reason, and `POST /api/memory/ID/withdraw` with expected_revision/reason. Sources are `[provider, message_id]` pairs. The owner is always the launch owner.

### Architecture and next work

Local exports → normalized SQLite messages → contact/time-limited retrieval + reviewed memory → immutable cited draft packet → saved wording revisions → human feedback. The browser talks only to the local owner-scoped API. No external scripts or message-send integration are involved.

The review path supports the default extractive baseline and an opt-in local
generative provider, now exercised with real local inference on invented messages.
Next: improve source-complete retrieval and measure semantic support/usefulness
on a larger reply set. Real-user preference/style evaluation and removal of
external exports/backups remain pending.

## Generated wording contract (development API)

`personal_context.generation.generate(engine, request, provider)` accepts a separate
generative provider, leaving the extractive baseline unchanged. A proposal contains
up to 12 fact/social/question segments or an explicit abstention. Factual segments
must cite literal support from the retrieved evidence; outbound style examples
cannot serve as factual citations. Support and draft lengths are bounded. The
engine passes an isolated packet and rechecks source/memory state after generation.

All generated wording requires human semantic review. A real quote can support a
false paraphrase, and a model can mislabel a factual sentence as social/question
text. These structural checks do not establish entailment, truth, style imitation
or reply quality, and never authorize sending. No model service is called by this
contract alone.

The versioned `grounded-draft-v1` prompt puts instructions in a system message and
the selected packet/schema in a separate JSON data message. It distinguishes
historical evidence from outbound style examples and asks for abstention instead
of invented facts. The response parser rejects duplicate keys, extra fields,
markdown wrappers, nonfinite constants and oversized content. Prompt formatting
is not a demonstrated defense against model prompt injection; human review and
source checks still apply.

### Local model adapter

An opt-in `OllamaProvider(LocalModelConfig(...))` uses Ollama's
[structured chat API](https://docs.ollama.com/api/chat) and
[JSON-schema response format](https://docs.ollama.com/capabilities/structured-outputs).
The client accepts only literal `http://127.0.0.1:PORT`, uses no proxy or redirects,
limits prompt/response bytes, timeout and output tokens, and never pulls models.
It rejects incomplete/tool-call responses and never silently falls back to a
successful template if inference fails. Requested settings are retained with the
review; they do not verify the daemon's model weights.

Before enabling it, run Ollama with cloud disabled (`OLLAMA_NO_CLOUD=1`), choose
an already installed local model and explicitly confirm local-only setup. See
[Ollama's local-only configuration](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features).
Loopback alone cannot prove that a separately managed daemon will not proxy data.
Adapter tests use synthetic HTTP servers; a separate real-model study and browser
smoke now verify local inference. Its poor reply outcomes do not establish useful
generation or style imitation. No paid service was used.

Generated results can be persisted with `Reviews(store).create(request, provider=...)`.
Inference runs outside the SQLite writer transaction; context is revalidated
before saving. Abstentions and provider failures create no review. Original
segments, quotes and provider settings remain immutable through edits.

Generated reviews require `feedback(..., decision="usable", support="supported")`
for the exact current wording revision. Other support ratings are `needs_check`,
`unsupported` and `not_rated`; an edit needs a fresh assessment. This is the
person's recorded judgment, not an automatic entailment result or permission to
send. Existing feedback is migrated with `not_rated`, preserving its history.

### Enable local generation explicitly

Both `personal_context.draft_cli` and `personal_context.review_server` accept
`--local-model MODEL --confirm-local-only`, plus optional `--model-endpoint`,
`--model-timeout`, `--model-max-tokens` and `--model-seed`. To try the measured
v5 configuration, also pass `--draft-prompt grounded-draft-v5 --response-format
prompt_only`. This is experimental; the default remains v4/union-schema. Both
formats use strict response validation and human support review. Saved provenance
records the exact choice. Keep the usual
DB/owner/contact/topic/cutoff arguments. Without a model, the default remains the
extractive baseline. Model-only flags without a model are rejected. No service
is started, model installed, or cloud setting changed by these commands.

The review server fixes its provider at launch; browser requests cannot replace
it or specify another endpoint. Authenticated `GET /api/config` reports the active
mode and requested configuration. Inference outages return HTTP 503 and save no
review; explicit abstentions return `provider_abstained`, also without a saved
review. The support rating is accepted by the feedback endpoint. This prototype
server handles requests serially, so an inference request may occupy it until
completion or the configured socket timeout.

### Review generated wording in the browser

The mode badge identifies the active provider. A generated review shows every
segment, its provider-suggested kind, linked literal quotes, and requested model
configuration. Review social/question segments too: their labels do not rule
out unsupported claims. Source text is rendered as text, never inserted as HTML.

**Factual support of saved wording** starts unchecked. The usable option stays
disabled until the reviewer explicitly checks all saved wording against sources;
the API enforces the same requirement. Saving an edit resets this assessment and
explains that the segment list still describes the original model draft. Earlier
revision assessments remain in history but do not approve the new wording.
Provider abstentions display a reason without creating an empty review. No
sending control or integration has been added.


## Scripted drafting regression suite

```sh
PYTHONPATH=src python3 -m personal_context.generation_evaluation examples/drafting/manifest.json
```

Thirteen fixed, invented cases check generated-response parsing, citation
availability, contact/time exclusions, abstention and cold starts. Every generated
wording result must require human support review. CI runs this separately from
the unchanged 20-case retrieval benchmark. The manifest/message bytes have a
reported SHA-256; reports omit message bodies and generated wording.

This suite supplies scripted responses, not language-model predictions. All 13
contract cases currently pass. Two intentionally contradicted wordings still
reach human review: a false paraphrase citing a real quote and a factual claim
mislabeled as social. These are explicit limitations, not semantic-check success.
Fixture labels come from the author; elapsed times measure infrastructure only.
The November 1 real-model study is separate from this scripted suite. Its public
receipts record actual local model/runtime downloads and inference failures;
no style-quality improvement or paid service is claimed.

### Scheduling review hints

In **Generated wording and support**, look for **Check these dates or times
against the sources**. The hint lists calendar dates written as `YYYY-MM-DD`
and clock times such as `14:00` or `2 p.m.` that are missing from that
segment's own cited quotes. It appears on the original wording, including
after edits. Review the saved revision against its sources before marking it
usable.

Clock comparisons include an explicit zone when present. UTC and GMT
prefixes compare by numeric offset. The check compares common U.S.
standard and daylight abbreviations as written. For example, `2 pm UTC`
and `14:00 GMT+00:00` match, while `2 pm UTC+02:00` needs review.
The check also flags phrases such as `2026-09-03 at 4 pm` when the date
and time appear separately in the citations but no single quote pairs them.
It recognizes `4 pm on 2026-09-03` as the same pair. A timestamp such as
`2026-09-03T16:00:00Z` matches `4 pm UTC on 2026-09-03`. A timestamp
with nonzero seconds must match those seconds.

The check uses local clock values and a limited set of date and time formats.
Time-zone conversions, relative dates, changes of plan, and negation still
need human review. A quote saying “Please do not arrive at 16:00” contains
the same clock time as “Please arrive at 4 pm.”

```sh
PYTHONPATH=src python3 -m personal_context.generation_evaluation examples/schedule_checks/manifest.json
```

Eleven synthetic cases cover clock equivalence, unmatched scheduling details,
changed and omitted zones, a swapped date and time, and a matching time in
a negated quote. The cases also check clock-first phrasing and timestamp
precision. The report gives hint counts and whether they matched the fixture.
It omits message bodies and draft wording.

## Preview contact data removal

`Privacy(store).preview(owner=..., contact=...)` in `personal_context.privacy`
returns counts and a snapshot-bound `plan_sha256` without message text. It
accounts for all stored revisions and packet copies in this contact scope,
including drafts that no longer match current sources. Retained source copies
in another scope block removal instead of deleting another owner's records.
Unknown application tables, incomplete schema groups or pending writes are
refused. Preview works with `Store(path, readonly=True)` and writes nothing.
`Privacy(store).apply(owner=..., contact=..., expected_plan_sha256=...,
confirm=True)` rechecks the exact plan under a writer transaction and removes
all selected live records atomically. Any store change requires a new preview;
other-scope copies block applying. Pending caller writes are never committed.
SQLite secure delete is enabled for the operation and restored afterward.
This does not remove external exports,
backups, browser copies or provider logs and cannot guarantee physical erasure.

### Preview-first privacy CLI

```sh
PYTHONPATH=src python3 -m personal_context.privacy_cli --db data/demo.sqlite \
  --owner owner@example.invalid --contact alex@example.invalid
```

To remove the reviewed current database records, repeat those arguments with
`--apply-plan EXACT_PLAN_SHA256 --confirm-delete`. A stale plan fails without
removal; preview and review again. Both the digest and confirmation are required.
Missing stores are never created and the CLI never unlinks source exports.
There is no undo in this store after commit. Reimport can restore data, so manage
original exports and backups separately. This CLI makes no physical-erasure claim.

### Rebuild the local SQLite indexes

```sh
PYTHONPATH=src python3 -m personal_context.maintenance \
  --db data/demo.sqlite --rebuild-indexes
```

This existing-store-only command runs integrity checks before and after
`REINDEX`, within a writer transaction. Application rows and their privacy-plan
fingerprint must remain identical; failures roll back. It works after contact
removal and does not restore deleted records. This is SQLite maintenance, not
vector-index rebuilding: embedding search currently retains no persistent index.
It does not compact the file or delete exports/backups/storage remnants.

### Remove contact data in the local workspace

Choose **Preview removal** to inspect counts. Removal stays disabled until you
type the selected contact’s full identifier. A final confirmation explains the
irreversible database action. Changing contacts or making another local write
clears the preview; server-side snapshot checks also reject concurrent changes.
After success the page reloads, dropping its rendered packets and refreshing
contacts. No messages are sent. Another already-open tab may still display copies.

Authenticated `GET /api/privacy?contact=...` returns the preview;
`POST /api/privacy/remove` requires `contact`, `expected_plan_sha256` and literal
`confirm: true`. The owner is fixed at server launch, not supplied by the request.
Contacts with only saved drafts or memory remain selectable even if raw messages
are already missing. Other-scope cited copies block removal. Uncited free-text
copies elsewhere cannot be detected; manage those and original exports separately.

Synthetic checks cover full-copy removal, owner/auth boundaries, stale plans,
blocked shared sources and contacts with orphaned saved copies. A real browser
check verified preview counts, typed-identifier gating and clearing on contact
switch; no personal data was used or removed. This does not demonstrate model
quality or guaranteed physical erasure.

### Independent reply review form

Export an anonymous local HTML form from a fixed synthetic study. For example,
run the following command and open the resulting file locally.

```sh
PYTHONPATH=src python3 -m personal_context.reply_quality_cli form \
  examples/reply_intent_development/manifest.json \
  experiments/reply-union-2026-11-13/results.json \
  examples/reply_intent_development/criteria.json \
  --seed 17 --output runs/review.html
```

The form shows eligible history, requested actions and anonymous candidate
wording. Choose factual support, check the completed actions and explain each
judgment. Record reviewer type and prior exposure. Download the ratings JSON
before closing the tab. Downloads can contain unfinished ratings; the scorer
requires every draft and reviewer field. Use the same inputs and seed with
`reply_quality_cli score --ratings PATH --output NEW_PATH`.

The HTML contains synthetic conversation text but no coordinator key, model
labels, external scripts or network calls. Keep real conversation exports and
ratings private. Use “Resume saved ratings” to reopen a downloaded file for this exact packet.
Invalid or mismatched files leave current work intact. Imports replace the
ratings in the tab after validation. The form has no automatic persistence or
sending integration.

Use `reply_quality_cli progress` with the same arguments as `score` to validate
an unfinished download. It lists pending drafts and missing reviewer fields
without computing quality scores. A blank factual-support choice or note stays
pending. An unchecked action is a judgment of incompleteness, not missing data.

Compare two completed reviews of the same study with
`reply_quality_cli compare --ratings FIRST.json --second-ratings SECOND.json`.
Use the first form's original `--seed` and add `--second-seed` if the second
form used another seed. The report counts each distinct wording once per case
and identifies disagreements in factual support, action criteria, and the
supported-and-complete outcome. Human ratings remain to be collected.
[Full command and report fields](experiments/REVIEW-WORKFLOW-2026-11-17.md#compare-two-completed-reviews)
