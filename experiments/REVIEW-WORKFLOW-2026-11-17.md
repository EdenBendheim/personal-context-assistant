# Local drafting and independent review

The tested v5 prompt is now available through the ordinary draft CLI and review
server. It remains an explicit experimental choice. Existing commands keep v4
with union-schema decoding. The new offline review form lets another reviewer
judge factual support and requested actions without receiving the model labels.

## What ran

Two actual local Qwen2.5 7B requests used v5, prompt-only decoding, seed 29 and a
512-token limit. The CLI and API received the same invented export conversation,
reply goal and lexical query `export JSONL`. Both returned the same packet hash
and this wording.

> I see the correction has been made to use JSONL instead of CSV.
>
> Could you please provide the second file?

The source says, “Correction: use JSONL, not CSV. The second file is the right
one.” The draft asks for the file. Its first sentence still needs review for
whether “has been made” implies a completed file change rather than a correction
to instructions. This smoke check establishes working entry points, persistence
and the review gate. It supplies no new quality score or style-preference result.

The API saved the generated draft and reopened it with current context. Marking
it usable without an explicit support judgment returned HTTP 400. Its original
prompt and decoder settings remained in saved provenance. Sending remained
unavailable. [Observed output and model receipt](review-workflow-2026-11-17/smoke.json)

The daemon used a fresh loopback port and `OLLAMA_NO_CLOUD=1`. Its log confirmed
cloud was disabled. Runtime metadata and every installed model blob verified
against the recorded digest. The temporary daemon and review servers stopped
afterward. A smoke-helper reporting error initially read `status` at the wrong
response level after successful generation. The saved review was reopened and
the gate checked again without further model calls. The receipt records that
recovery. No private messages, paid service or model files were published.

## Try a draft

Start an already installed, cloud-disabled Ollama daemon separately. These
commands do not install a model or change daemon configuration. Use a fresh
local demo database and the correct loopback endpoint for your daemon.

```sh
PYTHONPATH=src python3 -m personal_context.cli --db runs/reply-demo.sqlite \
  import examples/reply_intent_development/messages.jsonl --preview
PYTHONPATH=src python3 -m personal_context.cli --db runs/reply-demo.sqlite \
  import examples/reply_intent_development/messages.jsonl
PYTHONPATH=src python3 -m personal_context.draft_cli \
  --db runs/reply-demo.sqlite --owner owner@example.invalid \
  --contact export@example.invalid --before 2026-09-05T00:00:00Z \
  --query 'export JSONL' --mode personalized \
  --current-message 'Did you see the correction for the export?' \
  --intent 'Acknowledge the correction and ask where to get the second file.' \
  --local-model qwen2.5:7b --confirm-local-only \
  --expected-model-digest 845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e \
  --model-timeout 60 --model-max-tokens 512 --model-seed 29 \
  --draft-prompt grounded-draft-v5 --response-format prompt_only
```

The review server accepts the same model options, with `--db` and `--owner`.
It prints a local authenticated URL. Its launch configuration is fixed for
browser requests. Inspect the original segments and citations, edit the reply
and record your support judgment for that wording revision.

## Collect another review

`reply_quality_cli form` exports standalone HTML from a fixed study, criteria
file and coordinator shuffle seed. The form shows the incoming message, reply
goal, eligible history and anonymous drafts. It collects factual support,
completed actions, notes, reviewer type and prior exposure. Downloaded JSON can
be reopened in the same form after validation. Text is rendered through text
nodes, and embedded data cannot close its JSON script element. A content policy
blocks external resources and network connections.

Use the same inputs and seed for `progress`, `score` and `compare`. `progress`
lists pending judgments without quality scores. `score` requires every draft
and reviewer field, and checks complete attempt coverage. Use `compare` to
find support and action disagreements between two complete rating files.

For independent review, the coordinator should keep the study labels and seed
separate from the reviewer. A local form for all 24 distinct held-out wordings
has been prepared with a new coordinator seed. All 24 remain pending. Human
ratings have not been collected. Existing development and evaluation scores
reproduced exactly through the strengthened scorer. The earlier six evaluation
cases remain closed to prompt tuning.

### Resume a partial review

Generate a form from the fixed November 16 synthetic study. Keep the seed
with the coordinator's records so the scoring command uses the same packet.

```sh
review_dir=$(mktemp -d)
fixture=examples/reply_quality_evaluation
study=experiments/reply-prompts-2026-11-16/evaluation-results.json
PYTHONPATH=src python3 -m personal_context.reply_quality_cli form \
  "$fixture/manifest.json" "$study" "$fixture/criteria.json" \
  --seed 20261204 --output "$review_dir/review.html"
```

1. Open `review.html` in a browser. Choose the reviewer type and prior exposure.
2. Use **Go to next unrated draft** to jump to a draft with a missing support
   rating or reason. The case buttons count rated drafts.
3. Choose **Download ratings** before closing the form. You can save a
   partial review this way.
4. Reopen the same form and choose the JSON file under **Resume saved ratings**.
   If the current tab has unsaved edits, decide whether to replace them.
   The form rejects a file from another packet before replacing any entries.

### Compare two completed reviews

Use the archived assistant ratings as the first file. Use the original seed
of the second form for `--second-seed`. Here the second form uses `20261204`, the
seed in the resume example. Save the comparison locally because it includes
reviewer notes.

```sh
fixture=examples/reply_quality_evaluation
archive=experiments/reply-prompts-2026-11-16
PYTHONPATH=src python3 -m personal_context.reply_quality_cli compare \
  "$fixture/manifest.json" "$archive/evaluation-results.json" "$fixture/criteria.json" \
  --seed 29 --ratings "$archive/evaluation-ratings.json" \
  --second-seed 20261204 --second-ratings "$review_dir/second-ratings.json" \
  --output "$review_dir/comparison.json"
```

When both files use the same form, omit `--second-seed`. Each rating file
must match the fingerprint of its own form and include every judgment.
The two forms must share the study, evidence, criteria, exact wordings,
and original attempt mapping.

Use `by_case` to find criteria that only one reviewer checked. In
`disagreements`, `supported_and_complete` shows whether each judgment
passes both checks. When the seeds differ, `candidate_id` identifies the
draft in the first form and `right_candidate_id` identifies it in the
second. Each comparison counts a distinct wording once within its case.
The `identical_rating_files` flag compares parsed documents, including
their notes and metadata. Review agreement alone cannot verify
independence or factual correctness.

On December 8, the scripted replay changed 22 of the 24 draft IDs while
retaining the archived condition counts. One staged support change
produced one outcome disagreement. Run the replay with:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -p test_reply_quality_cli_inputs.py -v
```

## Verification and limits

All 182 Python tests passed on Python 3.11 and 3.14. All three Node rating-state
tests passed. The 20-case retrieval benchmark passed with zero boundary
violations, all 13 scripted generation cases passed, and the 12 fixed source
annotations validated. Synthetic memory/draft/import demos, JavaScript syntax
and whitespace checks passed.

The November 17 browser tool rejected the local-file preview. On December 4,
Chrome loaded the same standalone HTML from loopback. It downloaded a partial
rating, rejected a different packet, preserved an unsaved note when restore
was canceled, and restored the saved file with the browser offline. The
coordinator CLI counted one rated draft and 23 pending and refused to score
the partial file. The form keeps edits in the tab until download. Human ratings
remain pending, and the model still needs human review.

For interviews, “I made an experimentally tested prompt usable in the product,
then built a separate review workflow so another person can judge the drafts
against their evidence. The system preserves failures and refuses to score
unfinished reviews.”
