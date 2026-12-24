# Development log

## December 24, 2026

- The browser checks the saved revision without loading wording. When a
  second tab saves first, the stale editor keeps local text and disables
  saving and rating. Reopening the newer revision carries local wording
  into the editor and displays saved wording history for comparison.
- The CLI and browser now share MBOX envelope and text validation. CLI
  Discord preview digests bind the normalized mapping even when all
  rows are skipped.
- Bounded synthetic reply inputs reject repeated JSON keys, duplicate IDs,
  and duplicate normalized content. Source annotation files reject repeated
  keys before a label can overwrite another.
- Playwright reproduced the conflict and saved recovered wording as
  revision 3 against a disposable synthetic workspace. All 254 Python
  tests, six JavaScript tests, 20 retrieval cases, 13 drafting cases and
  11 scheduling cases passed. Held-out source coverage was complete for all
  10 applicable drafts, and the archived November scores reproduced
  byte for byte. Edited prose still needs a human support check, and
  independent ratings remain open.
  [Run the two-tab demo](README.md#try-the-two-tab-review-demo)

## December 20, 2026

- The scheduling check matches clock-first dates and dated timestamps
  with explicit offsets. Three new scripted cases check clock-first
  phrasing, swapped dates, and changed timestamp seconds.
- Saving wording or recording feedback keeps the topic, cutoff, mode,
  incoming message, and reply goal queued for the next draft.
  Playwright verified this with an unfinished cutoff and confirmed that
  the edited revision still requires its own support judgment.
- Every generated citation label appears on its source card. Playwright
  opened the same message and its provenance from two distinct quotes
  using the keyboard.
- Scripted evaluation bounds fixture reads, rejects duplicate JSON fields,
  and validates expected scheduling hints. The live study rejects a
  participant pair split across development and evaluation in either
  direction. The offline progress indicator now uses the coordinator's
  blank-note rule.
- All 245 Python tests, six JavaScript tests, 20 retrieval cases,
  13 drafting cases, and 11 scheduling cases passed. The November 16
  archived score reproduced byte for byte. Independent reply-quality
  ratings and semantic interpretation of scheduling details remain open.
  [Scheduling examples](README.md#scheduling-review-hints)

## December 19, 2026

- Scheduling hints now catch explicit zones added, removed or changed
  in a draft. A date and time paired in the draft also need to appear
  together in one cited quote to avoid a hint.
- In a synthetic browser review, both hints appeared beside the
  original segments. They stayed with the original after a wording
  edit, and the new revision still required a factual support check.
- All 238 Python tests, five JavaScript tests, 20 retrieval cases,
  13 drafting cases and eight scheduling cases passed. The fixtures
  cover literal checks. Time-zone conversion, relative dates, and
  independent reply-quality ratings remain open.
  [Scheduling examples](README.md#scheduling-review-hints)

## December 14, 2026

- Added a hint when a generated segment contains a calendar date or clock
  time missing from its own cited quotes. Equivalent clock formats match.
  Questions and social segments get the same check.
- In a Playwright run with synthetic messages, the browser surfaced both
  unmatched times alongside their original segments. After a wording edit,
  the page kept the original hints and required a source check for the
  new revision before enabling the usable decision.
- All 233 Python tests, five JavaScript tests, four scheduling cases, 13
  existing drafting cases and 20 retrieval cases passed. The memory and
  draft walkthroughs passed and the archived November reply scores
  reproduced byte for byte.
- Time zones, relative dates and meaning still need human review. The
  synthetic negation case deliberately produces no hint even though the
  draft reverses the source. Independent reply ratings remain open.
  [Reproduce the four scheduling cases](README.md#scheduling-review-hints)

## December 8, 2026

- Added `compare --second-seed` for two complete reviews of the same study.
  The coordinator checks both packet fingerprints before aligning exact
  wordings within each case. The comparison retains both draft IDs.
- Added per-case support and checklist disagreement counts and per-criterion
  counts for actions checked by either reviewer. The report identifies
  judgments that change whether a reply is supported and complete.
- The scripted replay matched all 24 archived wordings after 22 IDs changed.
  It reproduced the archived condition counts and flagged one deliberate
  outcome disagreement. The coordinator also rejects duplicate JSON fields
  in study and criteria files.
- Independent human ratings remain open. Interview explanation. “I can give
  two reviewers differently shuffled drafts and compare their judgments
  against the same evidence, down to the specific action they disagreed on.”
  [Compare two completed reviews](experiments/REVIEW-WORKFLOW-2026-11-17.md#compare-two-completed-reviews)

## December 5, 2026

- Added `diagnose` for action and mode counts and `contrast` for matched
  case and mode outcomes. The original score and reviewer packet formats
  still replay.
- The archived assistant ratings yield five gains, one loss, two pairs
  passing on both prompts, and ten passing on neither. Each prompt has
  18 attempts. No model requests or new ratings were needed.
- The coordinator rejects ambiguous JSON in either ratings input. The
  regression reproduced silent overwrite on duplicate candidate IDs and
  passed after the parser fix. The archived replay and synthetic suite passed.
- Independent human ratings and real-conversation quality remain open.
  Interview explanation. “The overall score tells me whether a prompt did
  better. The matched report tells me where it gained and what it broke,
  while keeping every original attempt in the denominator.”

## December 4, 2026

- The masked reply form shows per-case progress, missing reviewer fields,
  and a jump to the next unrated draft. A recent file selection takes
  precedence during restore. The form asks before replacing unsaved ratings.
- Chrome downloaded and restored one synthetic judgment from the 24-draft
  study at a 390-pixel layout. Canceling kept the current note, and a
  different packet was rejected. Restore worked with the browser offline.
  The coordinator counted 23 pending drafts and refused partial scoring.
- Added required-source annotations for the six held-out cases. Both
  retrieval configurations cover all ten fact-bearing contextual attempts.
  Window 1 reproduces the packet and source evidence for all 36 archived
  attempts. The archived quality scores replay exactly.
- Independent human ratings and real-conversation evaluation remain open.
  Interview explanation. “I separated a missing source from a weak reply by
  replaying the exact evidence packets, then made the blinded ratings
  resumable for another reviewer.”

## December 3, 2026

- Added up to five candidate excerpts to successful browser import previews.
  Each includes normalized text, participants, time, source, and identifiers.
  Apply checks the full plan, including messages beyond the sample.
- In Chrome at 390 pixels, a seven-message upload showed five excerpts and
  rendered markup as text. A concurrent insert made the old preview stale.
  After a fresh preview, the other six messages imported and supported
  a cited draft. Duplicate-only and blocked files showed no excerpts.
  Editing the Discord channel cleared its sample and disabled apply.
- Local checks passed for 213 Python tests, three JavaScript tests, the
  20-case retrieval benchmark, 13 scripted drafting cases, 12 source
  annotations, and the synthetic memory, draft, and CLI demos.
- The browser sample shows the start of the file and omits duplicate
  messages. Uploads remain capped at 1 MiB. Independent human reply
  ratings are pending.
- Interview explanation. “The preview comes from the same normalized
  import plan as the count. Users can check a few messages and their
  sources, and the writer still rechecks every record before committing.”

## November 29, 2026

- Added browser import for outbound Discord CSV. The launch owner supplies
  the author, and the contact and channel mapping are bound to the preview.
  Editing either field clears the preview.
- CSV diagnostics reject duplicate headers, report invalid UTF-8 by row,
  and report malformed quoting at the start of the failing record.
- The Chromium walkthrough imported two synthetic messages, skipped an
  empty row, and cited both Discord messages in a draft. A mapping edit
  disabled apply until another preview. The HTTP test verifies duplicate
  previews and Discord source provenance.
- All 212 Python tests, three JavaScript tests, 20 synthetic retrieval
  cases, 13 scripted drafting cases, 12 source annotations, synthetic
  demos and CLI CSV preview passed.
- Browser uploads accept up to 1 MiB and the Discord package provides
  outbound history. Independent human reply ratings are pending.
- Interview explanation — “Discord exports give me my own messages, so I
  ask the user to map each file to the right contact and channel. The app
  previews that mapping and rechecks it before the messages become draft
  sources.”

## November 24, 2026

- Added a bounded MBOX import to the local review API and browser. Changing
  formats clears the previous preview. The writer rechecks the selected
  format and the import plan in one transaction.
- Excluded attached and encapsulated emails from plain-text bodies. The
  browser filters From and To addresses before body and date validation for
  unrelated mail. Previews show separate skip counts for unrelated records
  and mail without supported plain text.
- In Chromium, a synthetic MBOX imported three directed messages, skipped
  three records, populated two contacts and produced a draft citing two
  messages for the selected contact. A repeat preview reported three
  duplicates. Checked the import panel at a 390-pixel viewport.
- All 206 Python tests, three JavaScript tests, 20 synthetic retrieval cases,
  13 scripted drafting cases, 12 source annotations, synthetic demos and
  CLI MBOX preview passed.
- Browser uploads accept up to 1 MiB. HTML conversion and Cc/Bcc ingestion
  remain outside the importer, and independent human reply ratings are pending.
- Interview explanation — “I added Gmail export import with a preview that
  tells the user which messages will become draft context and why others
  were skipped. The app keeps each draft scoped to one contact.”

## November 23, 2026

- Added browser JSONL preview and guarded apply for the launch owner. Preview
  reports invalid lines, ID conflicts and duplicates without writing messages.
  Apply checks the preview again inside the SQLite write transaction.
- Added optional `--initialize` for a fresh review store and a synthetic
  import-to-draft walkthrough. An HTTP regression test verifies that the draft
  cites imported history within the selected contact and cutoff.
- In Chromium, a malformed file blocked apply, a valid file added five
  messages and populated contacts, and a follow-on import marked the saved
  draft stale while its unsaved wording stayed visible. Checked the import
  panel at a 390-pixel viewport.
- Local checks passed for 199 Python tests, three JavaScript tests, 20 retrieval
  cases with zero boundary violations, 13 scripted drafting cases, 12 source
  annotations, and the synthetic memory and draft demos.
- Browser uploads are limited to 1 MiB of normalized JSONL. The CLI handles
  other formats and larger exports. Independent human reply ratings are pending.
- Interview explanation — “I built a review-before-import workflow. The user
  sees exactly what would be added, then the database rechecks that plan before
  committing. The draft stays open and flags changed evidence after an import.”

## November 22, 2026

- Capped import error details at 100 while keeping exact malformed-record and
  conflict counts. A late conflict still blocks apply.
- Staged normalized records once and moved alias keys and candidate positions
  into the same private scratch database. Preview and both CLI apply modes
  share the disk-backed planner. Writes replay the staged records under the
  destination write lock and stream unique candidates in one transaction.
- Tested snapshot consistency, scratch cleanup on scan failure, source changes
  between checks and rollback when SQLite rejects a later candidate.
- On 20,000 synthetic JSONL records, the previous and staged previews had
  identical digests. Peak preview memory fell from 48.9 to 28.7 MiB on this
  machine, and observed preview time rose from 0.42 to 0.75 seconds. Guarded
  apply inserted all 20,000 and rejected the stale digest on reuse.
- All 190 Python tests, three JavaScript tests, synthetic retrieval and
  generation benchmarks, source checks, and memory and draft demos passed.
- Scratch disk grows with input, and the MBOX reader retains its mail index.
  Browser ingestion and independent reply ratings are still open.
- Interview explanation — “I moved large-export planning to a temporary
  database, then streamed the validated rows into one transaction. A failed
  validation or write still leaves the destination messages unchanged.”

## November 21, 2026

- JSONL preview now isolates malformed UTF-8, duplicate keys and invalid
  Unicode by record. It continues inspecting later records. Added tests for
  BOM, CRLF and valid Unicode around malformed records.
- Preview checks source IDs and normalized fingerprints via indexed queries
  in one read-only transaction. A WAL regression test confirms a writer can
  add a matching message without shifting the reader's snapshot.
- Added optional `--expect-preview` on the import CLI. Changed inputs,
  different destinations and concurrent alias conflicts fail before any
  message inserts. The synthetic end-to-end check previewed and inserted
  five messages, rejected the stale digest, then found all five duplicates
  in a new preview. The import still materializes parsed records, and the
  browser workspace does not offer ingestion yet.
- All 186 Python tests, three JavaScript tests, retrieval and scripted
  generation benchmarks, source annotation checks, demos and whitespace
  checks passed.
- Interview explanation — “I added a review-before-write import. The preview
  explains what will be stored, and the writer verifies those same decisions
  inside the transaction.”

## November 17, 2026

- Added explicit v4/v5 prompt and union-schema/prompt-only choices to the local
  provider, CLI and review server. Defaults remain unchanged. Saved provenance
  records the choice; requests cannot override the server's launch settings.
- Hardened scoring against incomplete or duplicated coordinator attempt keys.
  Added an offline masked review form, validated rating-file restoration,
  unfinished-review progress reports and matched reviewer comparisons. Counts
  use distinct wordings for agreement and retain all attempts for quality.
- Ran two actual cloud-disabled Qwen2.5 7B calls through the CLI and API. Both
  returned the same draft and packet hash. Saved review reopening passed, and
  usable feedback without a support judgment was refused. Verified model
  metadata/files and stopped temporary services. A smoke-helper reporting
  error was recovered from the saved review without more model calls.
- All 182 tests passed on Python 3.11 and 3.14, plus three Node state tests,
  20 retrieval cases, 13 scripted drafting cases, fixed source annotations,
  demos, JavaScript syntax and whitespace checks. Archived scores replayed
  exactly. A local form covers 24 distinct held-out replies, all pending.
- Human ratings and browser visual/download checks remain open. Browser preview
  was blocked by the tool policy for local-file URLs. No private conversations,
  paid services or model artifacts were published.
- Interview explanation — “I made a measured prompt available in the product
  and built a separate workflow for someone else to judge its replies against
  their evidence. Unfinished reviews cannot silently become quality scores.”
  [Walkthrough and observed results](experiments/REVIEW-WORKFLOW-2026-11-17.md)

## November 16, 2026

- Added the v5 task prompt and a two-stage comparison CLI that freezes inputs,
  criteria, model settings and prompt text. Reports retain prepared packet
  hashes for rejected attempts.
- Ran 50 local requests across both splits with identical packets and
  retrieval settings. The development comparison found two supported,
  complete replies under v5 versus zero under v4. The held-out result was
  seven out of 18 versus three. The masked evaluation used one assistant
  reviewer. V5 still had two invalid JSON responses and three drafts rated
  unsupported. [Study and individual ratings](experiments/REPLY-PROMPTS-2026-11-16.md)
- Verified the matched packets, installed model blobs, shutdown and exact
  score replay. All 170 tests passed on Python 3.11 and 3.14. Retrieval,
  scripted drafting, source labels, demos, JavaScript and whitespace checks
  passed.
- Interview explanation — “I compared two prompts on identical evidence and
  measured both factual support and task completion. On a fixed synthetic
  holdout, the revised prompt passed seven of 18 attempts, versus three.”

## November 15, 2026

- Added a rubric and local export and scoring commands. Reviewers see anonymous
  candidate wording, the same eligible history for each case, and a checklist
  for the requested actions. Scores require the exact packet hash and one
  rating per distinct wording. Original refusals, rejections and skips remain
  in the denominator.
- Rated the six distinct drafts from the archived 27 attempts. Zero completed
  every task criterion. Two prompt-only drafts earned factual support. The
  assistant had previously seen the development outputs. Human ratings and
  independent model results remain pending.
  [Audit and replay](experiments/REPLY-QUALITY-2026-11-15.md)
- Froze six new synthetic evaluation cases with separate contact scopes.
  Verified the exclusive cutoff, empty-history case and 18-attempt path using
  a scripted provider. The archived ratings reproduced byte-for-byte through
  the CLI. These checks used no model calls.
  [Evaluation fixture](examples/reply_quality_evaluation/README.md)
- Interview explanation — “I built a masked review packet and kept every
  original attempt in the denominator. Several drafts passed structural
  validation, but none completed the task with factual support.”

## November 13, 2026

- Bound format study declarations to the loaded requests and evidence. Tests
  reject edits after loading before any provider call.
- Added a three-arm diagnostic that keeps v4 prompts fixed and changes only
  the decoder schema. The flat arm retains strict parsing, citation checks
  and human review.
- Ran all 27 declared requests locally with verified Qwen2.5 7B files. The
  union and flat schema each produced one draft for review. The flat schema
  replaced two abstentions with contradictory replies, both rejected.
  Prompt-only produced seven drafts for review and two citation rejections.
  All prompt hashes and source lists matched. The temporary daemon stopped.
  [Outcomes and inspected failures](experiments/REPLY-UNION-2026-11-13.md)
- All 161 tests passed on Python 3.14.3 and 3.11.0. The 20-case retrieval
  benchmark had zero boundary violations. All 13 scripted generation cases,
  source-label validation, demos, JavaScript and whitespace checks passed.
- Interview explanation — “I isolated the decoder schema with identical
  inputs. The flat schema yielded two invalid replies, so I preserved the
  review gate and kept reply quality separate from generation counts.”

## November 10, 2026

- Separated bounded loopback chat transport from proposal parsing. Added regression
  checks for identical prompts/options and incomplete/tool-response rejection.
- Committed a frozen development-only schema-versus-prompt-only diagnostic before
  outcomes. Both arms retain strict parsing, source checks and human support review.
- Verified the installed Qwen2.5 7B blobs and made 18 actual cloud-disabled local
  requests on three invented conversations. The constrained arm abstained 8/9
  times with one draft requiring review. The prompt-only arm yielded seven drafts
  requiring review and two citation rejections. All paired prompt hashes and
  source lists matched. Inspection found unsupported claims and missed goals.
  Raw outputs remain local, and the temporary daemon was stopped.
  [Results, inspected failures and next work](experiments/REPLY-FORMAT-2026-11-10.md)
- All 159 tests passed on Python 3.14.3 and 3.11.0. The 20-case retrieval regression
  had zero boundary violations. All 13 scripted generation cases, source-label
  validation, memory/draft/CLI demos and JavaScript syntax checks passed.
  GitHub CI is verified after push.
- Interview explanation — “I isolated the decoder constraint with identical
  prompts and evidence. Refusals dropped, while source validation and inspection
  exposed the remaining factual and task-following problems.”

## November 9, 2026

- Retained bounded provider abstention reasons and review notes in study rows,
  with exact reason counts. Added optional current-message/intent fields to
  requests, canonical serialization and fingerprints. Old default packet hashes
  and saved-review currentness reproduce; task text is not factual evidence.
- Exposed tasks through the CLI, authenticated API and browser and added the v4
  prompt contract. HTTP tests retain owner isolation and the human support gate.
  A real synthetic browser created/reopened a saved task after reload, restored
  both fields and cleared them on contact change. Unsaved task edits participate
  in contact/review-switch confirmation; the temporary UI server was stopped.
- Committed a development-only paired diagnostic before outcomes. A verified,
  cloud-disabled installed Qwen2.5 7B made 18 actual requests on three authored
  conversations. Topic-only abstained 9/9; explicit tasks abstained 8/9 with one
  structural draft requiring review. It cites the correct workshop time/place
  but adds "confirmed" and misses the requested thanks. No quality/style gain
  or human approval is claimed. All reasons, synthetic reports, source/model
  receipts and 18 local raw proposals are retained; the daemon was stopped.
  [Methods, outcomes and next work](experiments/REPLY-INTENT-2026-11-09.md)
- All 155 tests passed on Python 3.14.3 (18.609 s), plus the unchanged 20-case
  retrieval regression (zero boundary violations), 13 scripted generation cases,
  source-label validation, memory/draft demos, JavaScript and whitespace checks.
  No private messages, paid APIs, weights or vectors published. Remote CI is
  checked after push; the account billing lock blocked recent other-repo runs.
- Interview explanation: “I added explicit reply tasks, preserved compatibility
  with old reviews and retained the model's abstention reasons. I measured the
  change on identical source packets and kept the weak generated draft unapproved.”

## November 2, 2026

- Completed the declared real local comparison with verified Qwen2.5 7B files/runtime and source/model/config freeze before evaluation. Neighbor evidence raises complete required-source coverage from 0/6 to 4/6 evaluation contacts; deadline/no-seed and rental/separate-thread omissions remain. Both 7B variants abstain on all 16 actual evaluation requests each, so no reply-quality benefit is established. A post-study development diagnostic reports “No new information to provide”; explicit reply intent and retained abstention reasons are next investigations. The 1.5B development-only diagnostic produces four weak drafts requiring review, not a controlled evaluation-model improvement.
- All **148 tests**, unchanged **20 retrieval** and **13 scripted generation** cases, demos, JavaScript and whitespace checks pass. All 75 actual local chat responses and synthetic results are retained; temporary model service stopped. No private messages, paid APIs, model weights or vectors published. [Measured outcomes](experiments/FOLLOWUP-EVIDENCE-2026-11-02.md). Interview explanation: “I separated missing evidence from generation failure, recovered bounded followups with traceable provenance, and found that a larger model still abstained despite better context, so source recall alone was not a useful-reply metric.”

- Fixed twelve new invented followup situations (six contacts per split, 24 messages), required-source labels and a declared window-0/window-1 / local 7B generation protocol before outcomes. Cases include missing topic seeds, distant/separate-thread details, corrections, negation, equal timestamps and distractors. Added validation-only CLI/CI, with a test ensuring it does not run retrieval. The earlier eight-case study remains unchanged.

- Wired explicit neighbor-window opt-in through the draft CLI, coverage audit and real-provider study. Reports retain retrieval policy and actual selected source IDs even when the provider rejects; neighbor packet provenance points back to its lexical seed. Four new integration tests and three existing entrypoint tests pass. All historical default evaluation-packet hashes still match. The old eight-case study improves from 10/12 to 12/12 complete contextual source cases with window 1; no reply-quality claim. UI and saved-review defaults remain lexical.

- Added an opt-in bounded lexical thread-neighbor adapter to recover followups without the topic word. Four tests pass for incoming details, explicit seed provenance, source/thread/contact/cutoff/time-gap boundaries, lexical seed priority, ties, deduplication, bounds and mutation refusal. This library step does not change default drafting or UI retrieval; neighbor relevance is not guaranteed.

- Added exact-source annotations and a no-inference evidence-coverage audit for the unchanged eight-case reply study. Ten of twelve contextual source cases are complete; both equipment variants miss the incoming tripod detail. Two tests pass for visible omissions, empty labels, report redaction and invalid/foreign/future/changed-fixture labels. These are coverage labels, not semantic/style scores.

## November 1, 2026

- Completed first real local inference using an isolated official Ollama 0.40.13 daemon with cloud disabled and verified Qwen2.5 1.5B/Nomic v1.5 blobs. Development exposed mixed reply/abstention output; v2 prose alone failed, while v3 separate schema branches fixed the shape without dropping validation. Frozen evaluation has seven abstentions, three weak drafts requiring review and two no-history skips; no usable/style-quality claim. Development includes unsupported availability and repetition. All earlier outcomes are retained in public synthetic receipts.
- Nomic's development-selected threshold 0.6 matches lexical retrieval on all 14 established evaluation cases (macro recall/precision 1.0, zero boundary violations), with exact model/settings/source freeze. This tie does not justify changing defaults. A real generated browser review saved original wording/source/provider labels and kept usable disabled until support review; zero console warnings/errors. Temporary browser/model servers stopped, model files ignored, no private data or paid APIs.
- Final checks: **137 tests**, all **20 unchanged lexical retrieval cases**, all **13 scripted generation contract cases**, memory/draft demos, JavaScript syntax and whitespace pass. [Real outcomes, failures and next work](experiments/LOCAL-INFERENCE-2026-11-01.md). Interview explanation: “I moved the local model path from mocked requests to measured inference, pinned its identity, caught a schema mismatch on development, and kept weak or unsupported drafts visibly unapproved instead of presenting them as successful personalization.”

- Added development-only threshold selection over a declared 0.2/0.4/0.6/0.8 grid and frozen evaluation with exact provider, benchmark and source receipts. Two synthetic tests verify development-only selection, deterministic tie breaking, frozen evaluation settings and refusal before encoding when inputs drift. Candidate failures remain in the receipt. The protocol is committed before actual embedding outcomes are inspected; the old synthetic benchmark is unchanged.

- Added a bounded provider reply-study runner and eight invented situations with four disjoint development/evaluation conversations each. It compares generic/context/personalized modes, retains rejected/abstained attempts and skips model calls when factual history is unavailable. Two synthetic tests pass for all modes, visible failures, split/participant safeguards and no automated quality/entailment claim. The original 13 scripted contract cases are unchanged.

- Added optional digest-pinned chat/embedding providers and CLI options. Identity/capability/runtime/show receipts are checked before/after requests, and responses must name the pinned model. Two focused HTTP cases pass for wrong served names and identity drift; existing generation and embedding CLI checks pass. Defaults remain unpinned/extractive unless explicitly configured. Receipts bracket metadata, not cryptographic served-weight attestations.

- Added read-only loopback runtime/tag/show identity receipts and explicit local manifest/blob verification. Four synthetic tests pass, including retained-registry-manifest equivalence, tampered blobs, cloud/remote metadata, invalid capabilities/status and oversized responses. A task-scoped official Ollama 0.40.13 daemon has cloud disabled and two public models installed locally; both manifests and all blobs verify. Metadata only so far, not inference/quality. The real runtime retains a registry-manifest layer, which the verifier binds exactly rather than treating wrapper bytes as the reported digest.

- Migrated the browser to current-only review inspection and separate 25-item wording/feedback pages. A real synthetic browser reached all 30 wording revisions and 30 ratings, retained unsaved draft/memory/review notes, produced no injected images or console errors, and cleared both histories on contact change. JS syntax and HTTP checks passed; temporary tab/server closed. Proof remains local/ignored.

- Exposed current-only review inspection and separate wording/feedback page routes behind launch-token and fixed-owner checks. Two new HTTP tests and all seven existing server tests pass for completeness, malformed/repeated/forged parameters, cross-owner denial and uncached current inspection without eager feedback. Browser migration is next.

- Added indexed newest-first feedback pages with owner/review-scoped immutable time/ID cursors. Four history tests and seven privacy tests pass, including 105 tied ratings, a new revision/rating during browsing, wrong-review refusal and pending-write preservation. Legacy complete feedback remains available.

- Added bounded newest-first draft-edit history pages using immutable revision cursors and a shared read snapshot. Two synthetic tests reach 105 old revisions despite a new edit, reject wrong-owner/invalid cursors and preserve pending caller writes. Full history remains a compatibility API.

## October 28, 2026

- Final local verification: all **120 tests passed**, all 20 unchanged retrieval
  cases passed with zero boundary violations, and all 13 scripted generation
  cases passed. Memory/draft demos, JavaScript syntax and whitespace checks pass.
  No installed local Ollama/model setup was available; actual inference and
  reply-quality improvement remain unverified. No private data or paid APIs used.
- Interview explanation: “I made long memory and correction histories browsable
  without eagerly loading every revision, kept source/owner checks on each page,
  and verified that loading more never replaces someone's unsaved reply.”

- Connected the browser to bounded memory/current/history routes with explicit
  load-more and refresh controls. Pagination preserves current selections and
  unsaved memory/draft wording; refresh retains a selected item outside page one.
  Contact switches clear memory page state. A real browser reached all 29
  synthetic memories and 29 revisions, preserved both unsaved editors, retained
  an old selected item during refresh, saved a correction and cleared page state
  when switching contacts. HTML-shaped text created zero images; console errors
  were zero. Proof remains local/ignored; the temporary server/tab were closed.
- Fixed a pre-existing SQLite fixture that left its connection open and caused
  an intermittent ResourceWarning in an unrelated CLI stderr assertion under
  Python 3.14. The fixture now closes the connection; the full suite passes.

- Exposed paged memory summaries, current-only inspection and revision-history
  pages through authenticated owner-fixed HTTP routes. Three real HTTP tests
  cover limits/cursors, malformed/repeated/forged-owner parameters, exclusive
  cutoffs, missing authentication and moved-source body redaction. Browser
  integration remains next; the compatibility response shapes are retained.

- Added bounded, newest-first revision-history pages and removed eager full-history
  reads from core memory writes. Three new tests traverse 105 revisions while
  another arrives, reject invalid/wrong-owner cursors and retain withdrawal/source
  audits without exposing moved contact bodies or committing pending writes.

- Added bounded owner/contact memory pages and current-only inspection, preserving
  cutoff/source/withdrawal checks while avoiding eager revision-history loading.
  Immutable creation-time/ID cursors keep older items reachable when another
  item is created or revised. Three synthetic tests cover 105 timestamp-tied
  items, source privacy, exclusive cutoffs, bad/removed cursors and preservation
  of pending caller writes. HTTP/browser integration remains next.

## October 26, 2026

- Final local verification: all 111 tests pass, all 20 unchanged retrieval
  cases pass with zero boundary violations, and all 13 scripted generation
  contract cases pass. Memory/draft demos, JavaScript syntax and whitespace
  checks pass. Real browser verification used only an ignored synthetic store.
- Limitations: no actual model inference or measured reply-quality improvement;
  source-aware summary checks still scale with saved-review count. Saved reviews
  now paginate, while memory/history pagination and real-model evaluation remain
  pending. No private data, credentials, artifacts or paid compute were used.
- Interview explanation: “I made the review loop more trustworthy and usable:
  changed evidence invalidates old ratings, older drafts remain reachable,
  conflicting exports fail atomically, and search cannot silently create a
  database. I verified the user flow and data boundaries separately from model
  quality.”

- Lexical search/style CLI commands now open existing stores read-only and
  report missing stores, unsupported schemas and bad parameters without
  creating directories, empty databases or migrations. Three CLI tests pass;
  both commands reject a write at the SQLite level and preserve database bytes.
  Import remains the explicit database-creation operation.

- Import preview now distinguishes conflicting provider IDs from genuine
  duplicates, rejects an ambiguous batch without writes, and reserves content
  aliases within the file. Apply checks IDs again under a writer transaction
  and rolls back if another import changed the store after preview. Errors
  omit message values. Nine import-preview tests and seven context tests pass,
  including within-file aliases, conflicting existing records, an intervening
  writer, CLI failure reporting and preservation of pending user writes.

- Added bounded cursor pages and topic/revision labels for saved reviews, with
  a browser control that preserves unsaved wording and the current selection.
  Store tests reached all 105 timestamp-tied reviews while another review arrived;
  wrong-scope and removed cursors fail clearly. HTTP limits/auth tests pass.
  A real browser loaded all 29 synthetic reviews, opened the oldest, preserved
  unsaved text, and refreshed stale-rating counts after memory withdrawal;
  no console errors. No private conversations or actual inference used.

- Fixed current feedback summaries retaining usable ratings after supporting
  sources changed. Summary and per-draft review now use the same context check;
  stale counts explain exclusions while feedback history remains intact. The
  browser refreshes metrics after memory updates. Regression checks cover
  deleted/edited messages, withdrawn memory, a still-current generic draft and
  owner isolation, plus the HTTP path. No real-model quality claim.

## October 23, 2026 — daily run completed October 24

- Added authenticated owner-fixed privacy preview/apply routes and a workspace
  panel with affected-record counts, typed identifier gating and final explicit
  confirmation. Every write/contact switch clears the preview; server checks
  also refuse stale state. Contacts with only saved copies stay selectable.
  Three new HTTP tests pass, including orphaned raw sources and shared-copy
  refusal; existing owner/auth and review tests remain green.
- Final local checks: all 101 tests pass, all 20 fixed lexical retrieval cases
  retain recall/precision 1.0 with zero boundary violations, all 13 scripted
  generation cases pass, memory/draft demos and JS syntax/whitespace checks pass.
  Real in-app browser check verified counts, typed-confirmation gating and
  contact-switch invalidation. No real model/service, private data or paid
  compute was used. No personal database or source export was removed.
- Limitations: removal covers live records in the selected database scope;
  external exports/backups, another open browser's display, uncited manual
  copies, provider logs and physical storage remnants are not erased. Reimport
  can restore data. Other-scope cited copies block removal. Real reply quality,
  local model verification and export tracking remain pending.
- Interview explanation: “I traced contact data through messages, memory and
  saved draft histories, made removal previewable and transactional, rejected
  stale or shared-scope plans, and verified that other contacts stay intact.”

- Added explicit SQLite index rebuild with before/after integrity checks and
  exact application-record fingerprint equality under a writer transaction.
  Three synthetic checks pass for preserved retrieval/memory/reviews, rebuild
  after removal, rollback on unexpected changes, pending-write refusal and
  missing-file CLI behavior. This rebuilds SQLite indexes, not an embedding
  index or a physical-erasure mechanism.

- Added a preview-first privacy CLI requiring the exact plan hash and a
  separate explicit deletion flag. Existing-only SQLite connections avoid
  recreating a missing file or migrating its schema. Three CLI tests pass for
  preview/apply, stale-plan refusal, missing stores and untouched source exports.
  No external file is unlinked and no personal database was used.

- Added explicitly confirmed removal of the reviewed contact scope under a
  SQLite writer transaction. The exact snapshot/plan is rechecked before
  deleting child records, and untouched rows must remain identical. Secure
  delete is enabled for the operation, with its prior setting restored. Seven
  privacy tests pass, including concurrent edits, retained other-scope copies,
  full rollback after injected failure and preservation of another contact.
  This removes current live database copies, not exports/backups or physical
  storage remnants. Only synthetic stores were used.

- Added a read-only contact-removal preview covering raw messages, memory
  revisions/citations, original draft packets, wording edits and feedback.
  Counts and a snapshot-bound plan hash omit message text. Other-scope retained
  source copies block removal; unknown/incomplete schemas and pending writes
  fail closed. Three synthetic tests pass, including unchanged database bytes.
  Applying removal remains pending; external exports/physical erasure are outside
  the preview contract. No real messages were inspected or removed.

## October 21, 2026

- Final local verification: all 85 tests passed. All 20 unchanged lexical
  retrieval cases retained recall/precision 1.0 with zero boundary violations
  and fingerprint d43ffd7edd646635a2357378d75a06fc75d7e45ef5665363a3f66f0997c4e77c.
  All 13 scripted drafting cases and both memory/draft walkthroughs passed.
  No real model was available; learned embedding quality remains unverified.
- Interview explanation: "I added optional local embedding search while keeping
  lexical retrieval as a baseline. History is filtered before encoding and
  checked afterward. The paired evaluator exposes worse results as well as
  improvements; synthetic contract tests don't prove model quality."

- Added paired fixed-case lexical/embedding evaluation with fingerprinted cases,
  configuration snapshots, per-case failures, boundary counts and visible metric
  deltas. Three tests exercise synonym routing, worse embedding precision,
  configuration changes, fixed-manifest CLI failures and local-only confirmation.
  All vectors are handwritten fixtures, not trained-model results. No model
  quality or reply-quality improvement is claimed.

- Added a separate embedding-search CLI with explicit model/local-only options,
  provider provenance and a read-only existing-store mode. Three synthetic HTTP
  integration tests cover a full command, unchanged SQLite bytes/write refusal,
  missing-store and unconfirmed-service refusal, and errors without fallback.
  Default search, drafting and browser retrieval remain lexical.

- Added the opt-in loopback Ollama embedding adapter. Four synthetic HTTP tests
  cover the batched API, disabled truncation, proxy bypass, configuration/input
  refusal, redirects/errors, malformed vectors, response bounds and redacted
  timeouts. No installed model, model download or paid service was used.

- Added opt-in cosine retrieval scoped before encoding to the selected contact
  and exclusive cutoff, with retained provenance/outbound style separation and
  post-encoding source-change checks. Three synthetic checks cover synonym
  routing, no future/cross-contact provider inputs, stable ties, cold starts,
  candidate bounds and source mutation. No learned encoder or quality result.

- Added a bounded embedding-provider contract with strict response counts,
  finite/nonzero vectors, consistent dimensions, normalization and cosine scores.
  Two synthetic checks cover scale-invariant similarity, input isolation,
  malformed responses and refusal before provider calls. No model was installed
  or invoked; no semantic quality claim.

## October 17, 2026

- Final local verification: all 70 tests passed; all 20 unchanged retrieval
  cases retained recall/precision 1.0 with zero boundary violations, fingerprint
  d43ffd7edd646635a2357378d75a06fc75d7e45ef5665363a3f66f0997c4e77c.
  All 13 scripted drafting cases passed; memory/draft walkthroughs and JS
  syntax/whitespace checks passed. Real LLM inference remains unverified.

- Added a separately fingerprinted 13-case scripted drafting regression suite
  and CI gate. Three tests verify cases, detect a broken human-review flag and
  reject invalid/duplicate manifests. All 13 cases pass; two deliberately false
  wordings still require human review, exposing the lack of automatic semantic
  entailment. Fixed retrieval benchmark is unchanged. No model binary/service
  or confirmed cloud-disabled setup was available; actual inference and reply
  quality remain unmeasured. No downloads, paid APIs or private messages used.
- Interview explanation: "I added a local generative drafting path with source
  inspection and revision-bound human review, then tested failures separately
  from model quality. Genuine citations do not automatically make a paraphrase
  true, so the app records that review explicitly."


- Added browser generation-mode status, segmented wording/quote inspection,
  requested-configuration details and an explicit support selector. A real
  in-app browser check with a synthetic provider verified usable stays disabled
  until checked, feedback persists, and saving edited wording requires a new
  support assessment. HTML-shaped fixture text produced zero image elements
  and no console errors. Screenshot is local/ignored under runs/. JS syntax
  and three generation-entrypoint tests passed. No real LLM quality measured.

- Wired explicit local-model options into the draft CLI and review server,
  preserving default extractive behavior. Three entrypoint tests cover fixed
  server configuration, no request-selected endpoint, human-support feedback,
  unsaved abstentions and redacted inference outages without fallback success.
  The authenticated config endpoint reports mode/settings and no sending.

- Persisted generated packets/settings and revision-bound human support ratings.
  Usable generated drafts require an explicit supported assessment; edits need
  re-rating. Four tests cover migration, abstention/failure rollback, exact
  revision checks and another connection writing during inference without a
  held writer lock. Concurrent source changes cannot become a saved review.

- Added an opt-in loopback Ollama adapter using the official structured-chat
  contract. Four real synthetic HTTP tests cover bounded requests/provenance,
  no-proxy/no-redirect behavior, invalid/incomplete/tool responses, timeout
  redaction and preflight bounds. No real LLM, download or paid API was used.
  Enabling requires an explicitly confirmed cloud-disabled local daemon.

- Added a versioned structured drafting prompt/schema and strict JSON decoder.
  Two tests verify instruction/data separation, owner-example provenance,
  deterministic prompt fingerprints, length bounds and malformed/duplicate-key
  rejection. No model quality or prompt-injection resistance is claimed.

- Added a separate generative proposal contract with segmented wording, literal
  evidence quotes, explicit abstention, bounded output and source-change checks.
  Four synthetic tests cover unsupported/style-only citations, provider
  mutation, cold starts and source-linked false paraphrases remaining unapproved.
  These checks establish provenance, not semantic entailment or reply quality.

## October 6, 2026

- Added browser and owner-scoped API memory creation, correction, withdrawal, and source/history inspection. Changed/missing citations are flagged; a source moved to another contact is never displayed. The panel reports the actual cutoff-eligible revision, and current-time edits require a rebuilt draft to enter its context. Lists are capped at 100 items; history pagination and permanent erasure remain pending.
- Final verification: all 50 unit/HTTP tests passed; the fixed 20-case retrieval benchmark retained recall/precision 1.0 and zero boundary violations (unchanged fingerprint). Chromium create/edit/withdraw succeeded; withdrawal flagged the affected draft stale and disabled a usable rating. No browser console errors; a 390px mobile viewport had exactly 390px content width and zero injected images. The wheel includes all local UI assets.
- Today's random selection was this repository, with a target of five useful commits. Work remains an extractive local baseline; language-model drafting, embedding comparisons, held-out reply quality, and permanent privacy erasure are pending.
- Interview explanation: "I built a local review application where drafts retain their evidence, edits and feedback are tied to exact revisions, and users can correct or withdraw cited memory without silently reusing stale context."

- Added a responsive local browser review screen with contact/topic/cutoff selection, inspectable evidence and writing examples, editable drafts, saved-review history, and revision-bound feedback. Unsaved wording disables ratings and prompts before discarding; the page never sends a message. Packaged HTML/JS/CSS as local assets.
- Verification for this step: all 46 tests passed. In a real Chromium browser, created a review, edited/saved revision 2, recorded usable/useful feedback, and reloaded to see persistent counts. An HTML-shaped synthetic message rendered literally with zero injected images and an unchanged page title.

- Added a dependency-free loopback HTTP API for contact selection, draft creation/reopening, edits, feedback, and summaries. It fixes the owner at launch and rejects invalid tokens, Host/Origin headers, malformed/oversized bodies, and conflicting edits. It omits traffic logs and prevents missing-database recreation.
- Verification for this step: all 45 tests passed, including four real HTTP integration tests covering persisted edit/feedback round trips, owner isolation, source deletion, bad field types, and request boundaries.

- Added revision-bound usable/needs-work/rejected feedback, separate retrieval/style ratings, and contact-scoped summaries. Repeated assessments count once per current revision; edited drafts require re-rating. Stale-context drafts cannot be marked usable. Word overlap is explicitly an order-insensitive editing diagnostic.
- Verification for this step: six review tests passed, including invalid ratings, withdrawn sources, stale revisions, repeat ratings, edited-rating exclusion, and empty contact summaries.

- Added persistent review packets and immutable draft edits with owner-scoped access, contact filtering, optimistic revision checks, and current-context fingerprints. Cold starts are not saved as empty reviews; unchanged saves do not create revisions.
- Verification for this step: four new tests passed, including reconnect persistence, two-connection stale edits, owner isolation, changed sources, and pending-transaction rollback boundaries.
- Interview explanation: "I made draft reviews resumable while preserving the original evidence and every wording revision, so an outdated browser cannot silently overwrite another edit."

## October 5, 2026

- Added generic/context/personalized draft review packets combining eligible past messages, cited memory, and outbound examples. Added a local extractive quote-provider interface, bounded literal-quote validation, provenance-bearing citations, a template reply, and explicit needs-history/needs-review outcomes.
- Providers receive an isolated copy of the packet. The engine checks stored source/contact/time boundaries and rebuilds the packet before returning: edits or revocations during provider work invalidate it. Unknown, fabricated, style-only, duplicate, or oversized quote proposals are rejected. Style examples alone cannot supply factual context.
- Added a local CLI and an in-memory invented-message walkthrough to CI. Drafts/runs are ignored to keep future real review output private. There is no model/API call or message sending; the existing fixed retrieval benchmark is unchanged.
- Verification: 35 unit tests passed; all 20 retrieval benchmark cases still passed with zero boundary violations. The synthetic walkthrough produced distinct generic/context/personalized packets with 0/2/3 citations, and an unknown contact returned an empty needs-history result. Tests also cover provider mutation isolation, source edits/memory revocation during drafting, and broken retrieval boundaries.
- Interview explanation: "I connected retrieval and editable memory to a draft review pipeline, so users can inspect every quote and the system refuses stale or unsupported context before showing the draft."
- Still pending: language-model drafting, semantic entailment checks, style imitation/quality evaluation, embedding retrieval, review UI, and permanent privacy erasure. Literal quote provenance is not factual truth or demonstrated reply quality.

## October 4, 2026

- Implemented contact-scoped human-reviewed fact/preference memory with immutable revisions, required source/message citations, pinned source fingerprints, reasons, and timezone-normalized effective times.
- Added corrections, explicit withdrawal, history inspection, and a local CLI. Revisions use serialized transactions and expected revision numbers so a stale editor cannot overwrite another edit. Context observes exclusive cutoffs, rejects wrong-contact/future support, and suppresses memory if any cited message is removed or changes. Withdrawal also excludes historical context; the audit retains earlier text and is not a privacy-erasure mechanism.
- Added an in-memory synthetic walkthrough to CI; the fixed retrieval benchmark is unchanged. No private messages, exports, databases, or credentials were used or committed.
- Verification: 27 unit tests passed, including persistence across connections, stale editors, failed-edit rollback, citation invalidation, correction cutoffs, withdrawal, and CLI creation/history/listing. All 20 fixed retrieval cases passed with zero boundary violations; the synthetic walkthrough created, corrected, and withdrew one cited item successfully.
- Interview explanation: "I made personal memory editable and auditable: every fact cites the original conversation, corrections preserve history, and withdrawn or stale-source facts cannot be reused in context."
- Still pending: permanent privacy erasure, automatic extraction, embedding retrieval, draft generation, review UI, and real-user reply-quality evaluation. Human-reviewed citations do not automatically establish entailment.

## October 3, 2026

- Added a fixed synthetic benchmark: 31 invented messages, seven conversation partitions, six development cases, and 14 held-out retrieval cases. Cases retain explicit owner/contact/cutoff, source labels, outbound examples, and forbidden future/cross-contact records.
- Added an in-memory evaluation runner with per-case recall/precision, missing/unexpected source IDs, owner-example coverage, boundary checks, and a manifest/fixture fingerprint. The CLI fails on regressions and is now part of CI.
- Added cold-start and incoming-only situations. Manifest checks reject overlapping conversation partitions, future expected context, unknown provenance, and another person's writing labeled as owner style.
- Verification: 18 unit tests passed; all 20 benchmark cases passed with all labeled context retrieved and zero boundary violations. A deliberately broken retriever is detected by the evaluator. No messages or databases are exported by the runner.
- Interview explanation: "I built a fixed, provenance-labeled benchmark before adding generation, so I can detect missing context and prove that future messages or another contact's conversation do not leak into a reply."
- Still pending: source-aware editable memory, embedding retrieval, draft generation, review UI, and real-user reply-quality evaluation. The current small synthetic score is a regression check, not a generalization result.

## October 2, 2026

- Added `import --preview` with valid/invalid/skipped/duplicate counts and record-level error summaries for all three supported export formats.
- Existing stores are opened read-only during planning; preview creates no database or directory. Normal imports reject the entire file if validation fails.
- Duplicate planning matches provider-ID and normalized-content constraints both within an export and against the existing store. Error reports omit message bodies and invalid field values.
- Verification: 13 tests passed, including byte-for-byte unchanged existing stores, absent-database preview, rejected partial imports, multiple malformed records, MBOX/CSV diagnostics, and successful apply/reimport. The synthetic CLI preview reported five valid candidates and zero inserted records.
- Interview explanation: "I separated import inspection from persistence, so a user can review malformed records and duplicates before anything is stored."
- Still pending: the fixed evaluation benchmark, memory editing, embeddings, draft generation, and review UI. Candidate messages are currently materialized in memory during import planning.

## September 29, 2026

- Started the project with normalized local JSONL, MBOX, and outbound Discord CSV importers.
- Implemented a SQLite provenance store and a transparent lexical retrieval baseline with contact and time boundaries.
- Added synthetic examples and tests for future/cross-contact leakage, quote deduplication, persistence, import rollback, and export parsing.
- Reply generation, embeddings, memory editing, and a UI remain future work.
- Verification: seven unit tests passed; the CLI demo imported five synthetic messages, reimported zero duplicates, and excluded other-contact and future messages. Added GitHub Actions checks for Python 3.11 and 3.13.
