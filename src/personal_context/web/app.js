"use strict";
const $ = id => document.getElementById(id);
const importFormats = {
  jsonl: { media: "application/x-ndjson", accept: ".jsonl,.ndjson",
    hint: "Each JSONL line describes one message involving this owner." },
  mbox: { media: "application/mbox", accept: ".mbox,application/mbox",
    hint: "Imports plain-text mail involving this owner. Extract the MBOX file from its archive first." },
  "discord-csv": { media: "text/csv", accept: ".csv,text/csv",
    hint: "Choose the outbound export for one direct conversation. Use the same contact identifier as its other imports." },
};
let review = null;
let selectedContact = "";
let busy = false;
let memoryItems = [];
let memoryItem = null;
let memoryBaseline = "";
let privacyPlan = null;
let importPlan = null;
let importMaxBytes = 0;
let reviewCursor = null;
let memoryCursor = null;
let memoryHistoryCursor = null;
let memoryHistory = [];
let draftHistory = [], draftHistoryCursor = null;
let feedbackItems = [], feedbackCursor = null;

function notice(text, error = false) {
  $("notice").textContent = text;
  $("notice").dataset.error = String(error);
}
function dirty() { return review && $("draft").value !== review.text; }
function controls() {
  document.querySelectorAll("input,select,textarea,button").forEach(el => { el.disabled = busy; });
  const staleRevision = Boolean(review?.newer_revision);
  $("save").disabled = busy || staleRevision;
  $("record").disabled = busy || staleRevision || Boolean(dirty());
  $("recover-review").hidden = !staleRevision || !dirty();
  $("older-reviews").disabled = busy || !reviewCursor;
  $("older-memories").disabled = busy || !memoryCursor;
  $("older-memory-history").disabled = busy || !memoryHistoryCursor;
  $("older-draft-history").disabled = busy || !draftHistoryCursor;
  $("older-feedback").disabled = busy || !feedbackCursor;
  const supportNeeded = review && review.original.support_review_required && $("support").value !== "supported";
  const usable = $("decision").querySelector('[value="usable"]');
  usable.disabled = Boolean(review && (!review.context_current || supportNeeded));
  if (usable.disabled && $("decision").value === "usable") $("decision").value = "needs_work";
  $("memory-kind").disabled = busy || Boolean(memoryItem);
  $("memory-save").disabled = busy || Boolean(memoryItem && memoryItem.status === "revoked") || (!memoryItem && (!review || !review.context_current));
  $("memory-withdraw").disabled = busy || !memoryItem || memoryItem.status === "revoked";
  const file = $("import-file").files[0];
  const format = $("import-format").value;
  const mapping = importMapping(format);
  $("import-format").disabled = busy || !importMaxBytes;
  $("import-file").disabled = busy || !importMaxBytes;
  $("import-preview").disabled = busy || !file || !file.size || file.size > importMaxBytes ||
    (mapping && (!mapping.contact || !mapping.thread));
  $("import-apply").disabled = busy || !importPlan || importPlan.file !== file ||
    importPlan.format !== format || importPlan.query !== mappingQuery(mapping);
  $("privacy-preview").disabled = busy || !$("contact").value;
  $("privacy-remove").disabled = busy || !privacyPlan || !privacyPlan.can_apply ||
    privacyPlan.contact !== $("contact").value || $("privacy-contact").value !== privacyPlan.contact;
}
async function perform(action) {
  if (busy) return;
  busy = true; controls();
  try { await action(); } catch (error) { notice(error.message, true); }
  finally { busy = false; controls(); }
}
async function request(path, options) {
  const response = await fetch(path, { ...options,
    headers: { ...options.headers, Authorization: `Bearer ${globalThis.reviewToken}` }, cache: "no-store" });
  const result = await response.json();
  if (!response.ok) {
    const error = new Error(result.error || "Local review request failed");
    error.status = response.status;
    throw error;
  }
  return result;
}
async function api(path, payload) {
  if (payload !== undefined) resetPrivacy();
  return request(path, { method: payload === undefined ? "GET" : "POST",
    headers: { "Content-Type": "application/json" },
    body: payload === undefined ? undefined : JSON.stringify(payload) });
}
function importMapping(format) {
  if (format !== "discord-csv") return null;
  return { contact: $("import-contact").value.trim(), thread: $("import-thread").value.trim() };
}
function mappingQuery(mapping) {
  return mapping ? "?" + new URLSearchParams(mapping).toString() : "";
}
function uploadImport(operation, file, format, query, digest) {
  const headers = { "Content-Type": importFormats[format].media };
  if (digest) headers["X-Import-Preview"] = digest;
  return request(`/api/import/${operation}${query}`, { method: "POST", headers, body: file });
}
function addText(parent, tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  parent.append(node);
  return node;
}
function evidence(items, container, styles = false) {
  container.replaceChildren();
  const sources = new Map();
  if (!items.length) addText(container, "p", "No context in this view.", "muted");
  for (const item of items) {
    const section = document.createElement("section"); section.className = "source";
    const labels = styles ? "" : review.original.citations
      .filter(entry => entry.evidence_key === item.key)
      .map(entry => `[${entry.label}] `).join("");
    const heading = addText(section, "h3", styles ? `${item.source} · ${item.timestamp}` : `${labels}${item.key} · ${item.kind}`);
    addText(section, "p", styles ? item.body : item.text, "snippet");
    const details = document.createElement("details");
    addText(details, "summary", "Inspect provenance");
    addText(details, "pre", JSON.stringify(styles ? item : item.provenance, null, 2));
    section.append(details); container.append(section);
    if (!styles) {
      heading.tabIndex = -1;
      sources.set(item.key, {heading, details});
    }
  }
  return sources;
}
function renderSegments(result, sources) {
  const generated = result.original.generation_kind === "generative";
  $("generated-panel").hidden = !generated; $("generated-segments").replaceChildren();
  if (!generated) return;
  $("segment-state").textContent = result.text === result.original.draft_text
    ? "This segment list describes the saved original wording."
    : "This segment list describes the original model draft. Check your current edited wording separately.";
  const scheduleChecks = new Map((result.original.schedule_checks || []).map(check => [check.segment, check.unmatched]));
  for (const [index, segment] of result.original.segments.entries()) {
    const section = document.createElement("section"); section.className = "source";
    addText(section, "h4", `Segment ${index+1} · ${segment.kind} (provider label)`);
    addText(section, "p", segment.text, "snippet");
    const unmatched = scheduleChecks.get(index + 1);
    if (unmatched?.length) {
      addText(section, "p", "Check these dates or times against the sources.");
      const values = document.createElement("ul");
      for (const detail of unmatched) addText(values, "li", detail.text);
      section.append(values);
    }
    if (!segment.citation_labels.length) addText(section, "p", "No cited factual support for this segment.", "muted");
    for (const label of segment.citation_labels) {
      const citation = result.original.citations.find(item => item.label === label);
      addText(section, "p", `[${label}] ${citation.evidence_key} · ${citation.kind}`);
      addText(section, "blockquote", citation.quote);
      const source = sources.get(citation.evidence_key);
      if (source) {
        const jump = addText(section, "button", `View cited source [${label}]`);
        jump.type = "button";
        jump.addEventListener("click", () => {
          source.details.open = true;
          source.heading.focus();
        });
      }
    }
    $("generated-segments").append(section);
  }
  $("generation-provenance").textContent = JSON.stringify(result.original.generation_provenance || {}, null, 2);
}
function renderReviewState() {
  if (review.newer_revision) {
    $("review-state").textContent = `Saved revision ${review.newer_revision} is newer. Reopen before saving or rating.`;
    return;
  }
  const state = review.context_current ? "context unchanged" : "context changed — rebuild before marking usable";
  $("review-state").textContent = `Saved revision ${review.revision} · ${state}`;
}
async function refreshReviewState() {
  if (!review) return;
  const current = await api(`/api/reviews/${encodeURIComponent(review.review_id)}/state`);
  review.context_current = current.context_current;
  review.newer_revision = current.revision !== review.revision ? current.revision : null;
  renderReviewState();
}
async function writeReview(action, payload) {
  try {
    await api(`/api/reviews/${encodeURIComponent(review.review_id)}/${action}`,
      {expected_revision: review.revision, ...payload});
  } catch (error) {
    if (error.status === 409) await refreshReviewState();
    throw error;
  }
}
function render(result, {preserveTask = false} = {}) {
  review = result;
  $("workspace").hidden = false;
  $("contact").value = result.contact; selectedContact = result.contact;
  if (!preserveTask) {
    const request = result.original.packet.request;
    $("topic").value = request.query; $("cutoff").value = request.before; $("mode").value = request.mode;
    $('current-message').value = request.current_message || ''; $('reply-intent').value = request.intent || '';
  }
  $("draft").value = result.text; $("original").textContent = result.original.draft_text;
  renderReviewState();
  $("review-notes").replaceChildren();
  result.original.review_notes.forEach(text => addText($("review-notes"), "li", text));
  const sources = evidence(result.original.packet.evidence, $("evidence"));
  renderSegments(result, sources);
  evidence(result.original.packet.style_examples, $("examples"), true);
  $("decision").value = "needs_work"; $("retrieval").value = "not_rated"; $("style").value = "not_rated";
  $("support").value = "not_rated";
  $("feedback-notes").value = "";
}
function renderDraftHistory() {
  $("history").replaceChildren();
  for (const item of draftHistory) {
    const details = document.createElement('details');
    addText(details, 'summary', `Revision ${item.revision} · ${item.saved_at}`);
    addText(details, 'pre', item.text); $('history').append(details);
  }
  $('draft-history-count').textContent = `${draftHistory.length} wording revision${draftHistory.length === 1 ? '' : 's'} loaded.`;
}
function renderFeedbackHistory() {
  $('feedback-history').replaceChildren();
  for (const item of feedbackItems) {
    addText($("feedback-history"), "p", `Revision ${item.revision}: ${item.decision} · ${item.retrieval} · ${item.style} · support: ${item.support || "not_rated"}${item.notes ? " — "+item.notes : ""}`, "muted");
  }
  $('feedback-count').textContent = `${feedbackItems.length} rating${feedbackItems.length === 1 ? '' : 's'} loaded.`;
}
function resetDraftHistories() {
  draftHistory = []; draftHistoryCursor = null; feedbackItems = []; feedbackCursor = null;
  renderDraftHistory(); renderFeedbackHistory();
}
function appendDraftHistory(page) {
  for (const item of page.items) if (!draftHistory.some(old => old.revision === item.revision)) draftHistory.push(item);
  draftHistoryCursor = page.next_cursor; renderDraftHistory();
}
function appendFeedback(page) {
  for (const item of page.items) if (!feedbackItems.some(old => old.id === item.id)) feedbackItems.push(item);
  feedbackCursor = page.next_cursor; renderFeedbackHistory();
}
function addSavedReviews(items) {
  for (const item of items) {
    let option = [...$("saved").options].find(entry => entry.value === item.review_id);
    if (!option) { option = addText($("saved"), "option", ""); option.value = item.review_id; }
    option.textContent = `${item.created_at} · ${item.query.slice(0, 70)} · revision ${item.revision}`;
  }
}
async function refreshContact({resetSaved = true, refreshMemories = true} = {}) {
  const contact = $("contact").value;
  if (!contact) return;
  if (resetSaved) {
    reviewCursor = null;
    const page = await api(`/api/reviews/page?contact=${encodeURIComponent(contact)}`);
    $("saved").replaceChildren();
    addText($("saved"), "option", "Choose a saved review").value = "";
    addSavedReviews(page.reviews); reviewCursor = page.next_cursor;
  }
  if (review) {
    addSavedReviews([{review_id:review.review_id, created_at:review.created_at,
      query:review.original.packet.request.query, revision:review.revision}]);
    $("saved").value = review.review_id;
  }
  await refreshMetrics();
  if (refreshMemories) await refreshMemory();
}
async function refreshMetrics() {
  const stats = await api(`/api/summary?contact=${encodeURIComponent($("contact").value)}`);
  $("metrics").textContent = `${stats.reviews} saved · ${stats.context_current_reviews} with current context · ${stats.stale_context_reviews} with changed context · ${stats.rated_current_revisions} current revisions rated · ${stats.changed_drafts} edited. Decisions: ${JSON.stringify(stats.decisions)}. ${stats.metric_note}`;
}
async function load(id, {resetSaved = false, preserveTask = false, preserveDraft = false} = {}) {
  const result = await api(`/api/reviews/${encodeURIComponent(id)}/current`);
  const keepTask = preserveTask && result.review_id === review?.review_id;
  const pendingWording = keepTask && preserveDraft ? $("draft").value : null;
  render(result, {preserveTask: keepTask});
  if (pendingWording !== null) $("draft").value = pendingWording;
  resetDraftHistories();
  const [wording, feedback] = await Promise.all([
    api(`/api/reviews/${encodeURIComponent(id)}/history/page`),
    api(`/api/reviews/${encodeURIComponent(id)}/feedback/page`)]);
  appendDraftHistory(wording); appendFeedback(feedback);
  await refreshContact({resetSaved, refreshMemories: !keepTask});
}
function memoryValues() {
  return { kind: $("memory-kind").value, text: $("memory-text").value, reason: $("memory-reason").value,
    sources: [...document.querySelectorAll("#memory-sources input:checked")].map(el => JSON.parse(el.value)) };
}
function memoryDirty() { return memoryBaseline && JSON.stringify(memoryValues()) !== memoryBaseline; }
function taskDirty() {
  const original = review?.original.packet.request;
  return $('current-message').value !== (original?.current_message || '') ||
    $('reply-intent').value !== (original?.intent || '') ||
    Boolean(original && ($('topic').value !== original.query || $('cutoff').value !== original.before ||
      $('mode').value !== original.mode));
}
function discardAllowed(includeMemory = false, includeTask = false) {
  return (!dirty() && (!includeMemory || !memoryDirty()) && (!includeTask || !taskDirty())) ||
    window.confirm(includeTask ? 'Discard unsaved draft, reply task or memory wording?' :
      includeMemory ? "Discard unsaved draft or memory wording?" : "Discard unsaved draft wording?");
}
$("create-form").addEventListener("submit", event => {
  event.preventDefault(); if (!discardAllowed()) return;
  perform(async () => {
    const task = {};
    if ($('current-message').value.trim()) task.current_message = $('current-message').value;
    if ($('reply-intent').value.trim()) task.intent = $('reply-intent').value;
    const result = await api("/api/reviews", { contact: $("contact").value, before: $("cutoff").value,
      query: $("topic").value, mode: $("mode").value, ...task });
    if (result.status === "needs_history") { notice("No matching history. Try another topic, import messages, or select the generic template.", true); return; }
    if (result.status === "provider_abstained") { notice(`No draft saved: ${result.review_notes[0]}`, true); return; }
    await load(result.review_id, {resetSaved:true}); notice("Review saved. Inspect the sources and edit your reply.");
  });
});
$("contact").addEventListener("change", () => {
  if (!discardAllowed(true, true)) { $("contact").value = selectedContact; return; }
  resetPrivacy();
  selectedContact = $("contact").value; review = null; memoryItem = null; memoryBaseline = ""; $("workspace").hidden = true;
  $('current-message').value = ''; $('reply-intent').value = '';
  resetDraftHistories();
  memoryItems = []; memoryCursor = null; renderMemory(null); addMemoryItems([]);
  perform(async () => { await refreshContact(); notice("Choose a topic or open a saved review."); });
});
$("load").addEventListener("click", () => {
  if (!discardAllowed(false, true)) return;
  perform(async () => { if (!$("saved").value) throw new Error("Choose a saved review first"); await load($("saved").value); notice("Saved review reopened."); });
});
$("recover-review").addEventListener("click", () => perform(async () => {
  if (!review?.newer_revision || !dirty()) return;
  await load(review.review_id, {preserveTask: true, preserveDraft: true});
  $("history").closest("details").open = true;
  notice("Latest revision loaded. Compare your unsaved wording with the saved revision below.");
}));
$("older-reviews").addEventListener("click", () => perform(async () => {
  if (!reviewCursor) return;
  const page = await api(`/api/reviews/page?contact=${encodeURIComponent($("contact").value)}&cursor=${encodeURIComponent(reviewCursor)}`);
  const selected = $("saved").value;
  addSavedReviews(page.reviews); reviewCursor = page.next_cursor;
  $("saved").value = selected;
  notice("Older reviews loaded. Your open draft and unsaved wording are unchanged.");
}));
$("older-draft-history").addEventListener('click', () => perform(async () => {
  if (!review || !draftHistoryCursor) return;
  appendDraftHistory(await api(`/api/reviews/${encodeURIComponent(review.review_id)}/history/page?cursor=${draftHistoryCursor}`));
  notice('Older wording loaded. Unsaved draft, memory and review notes are unchanged.');
}));
$("older-feedback").addEventListener('click', () => perform(async () => {
  if (!review || !feedbackCursor) return;
  appendFeedback(await api(`/api/reviews/${encodeURIComponent(review.review_id)}/feedback/page?cursor=${encodeURIComponent(feedbackCursor)}`));
  notice('Older feedback loaded. Unsaved draft, memory and review notes are unchanged.');
}));
$("support").addEventListener("change", controls);
$("draft").addEventListener("input", () => { controls(); notice(dirty() ? "Unsaved wording — save before rating." : "Wording matches the saved revision."); });
$("save").addEventListener("click", () => perform(async () => {
  await writeReview("edit", {text: $("draft").value});
  await load(review.review_id, {preserveTask: true}); notice("Wording saved.");
}));
$("feedback-form").addEventListener("submit", event => {
  event.preventDefault(); perform(async () => {
    if (dirty()) throw new Error("Save wording before recording feedback");
    await writeReview("feedback", {
      decision: $("decision").value, retrieval: $("retrieval").value, style: $("style").value, support: $("support").value, notes: $("feedback-notes").value });
    await load(review.review_id, {preserveTask: true}); notice("Feedback recorded for the saved wording.");
  });
});
window.addEventListener("beforeunload", event => { if (dirty() || memoryDirty() || taskDirty()) { event.preventDefault(); event.returnValue = ""; } });

function renderMemory(item) {
  memoryItem = item;
  $("memory-select").value = item ? item.memory_id : "";
  $("memory-kind").value = item ? item.kind : "fact";
  $("memory-text").value = item ? item.text || "" : "";
  $("memory-reason").value = "";
  $("memory-state").textContent = item ? `Revision ${item.revision} · ${item.status} · ${item.eligible_at_cutoff ? "cutoff uses revision "+item.context_revision : "excluded at draft cutoff"}` : "New memory: choose citations from the draft's historical messages.";
  const sources = new Map();
  for (const entry of review ? review.original.packet.evidence : []) {
    if (entry.kind === "message") {
      const p = entry.provenance; sources.set(JSON.stringify([p.source, p.id]), { body: entry.text, source:p.source, id:p.id });
    }
  }
  if (item) for (const source of item.source_messages) {
    if (source.message) sources.set(JSON.stringify([source.source, source.message_id]), source.message);
  }
  const checked = new Set(item ? item.sources.map(ref => JSON.stringify([ref.source, ref.message_id])) : []);
  $("memory-sources").replaceChildren();
  if (!sources.size) addText($("memory-sources"), "p", "Create a draft with matching history to choose sources.", "muted");
  for (const [key, source] of sources) {
    const label = document.createElement("label"); label.className = "source-choice";
    const checkbox = document.createElement("input"); checkbox.type = "checkbox"; checkbox.value = key; checkbox.checked = checked.has(key);
    label.append(checkbox, document.createTextNode(`${source.source} / ${source.id}: ${source.body}`));
    $("memory-sources").append(label);
  }
  memoryHistory = []; memoryHistoryCursor = null;
  $("memory-history").replaceChildren(); $("memory-history-count").textContent = "No revisions loaded.";
  memoryBaseline = JSON.stringify(memoryValues()); controls();
}
function addMemoryHistory(items) {
  for (const revision of items) {
    if (memoryHistory.some(item => item.revision === revision.revision)) continue;
    memoryHistory.push(revision);
    const details = document.createElement("details");
    addText(details, "summary", `Revision ${revision.revision} · ${revision.status} · ${revision.effective_at}`);
    addText(details, "p", revision.text || "Withdrawn"); addText(details, "p", revision.reason, "muted");
    for (const source of revision.source_messages) {
      addText(details, "p", `${source.source} / ${source.message_id} · ${source.current ? "source unchanged" : "source missing, changed, or unavailable"}`, "muted");
      if (source.message) addText(details, "pre", source.message.body);
    }
    $("memory-history").append(details);
  }
  $("memory-history-count").textContent = `${memoryHistory.length} revision${memoryHistory.length === 1 ? "" : "s"} loaded · most recent first.`;
}
function addMemoryItems(items, selected = $("memory-select").value) {
  for (const item of items) {
    const index = memoryItems.findIndex(entry => entry.memory_id === item.memory_id);
    if (index < 0) memoryItems.push(item); else memoryItems[index] = item;
  }
  $("memory-select").replaceChildren();
  addText($("memory-select"), "option", "New reviewed memory").value = "";
  for (const item of memoryItems) {
    addText($("memory-select"), "option", `${item.kind} · ${item.status} · ${(item.text || "Withdrawn").slice(0, 70)}`).value = item.memory_id;
  }
  $("memory-select").value = selected;
  $("memory-count").textContent = `${memoryItems.length} ${memoryItems.length === 1 ? "memory" : "memories"} loaded.`;
}
async function loadMemory(id) {
  if (!id) { renderMemory(null); return; }
  try {
    const item = await api(`/api/memory/${encodeURIComponent(id)}/current?before=${encodeURIComponent($("cutoff").value)}`);
    const history = await api(`/api/memory/${encodeURIComponent(id)}/history/page`);
    renderMemory(item); addMemoryHistory(history.items); memoryHistoryCursor = history.next_cursor;
  } catch (error) {
    $("memory-select").value = memoryItem ? memoryItem.memory_id : "";
    throw error;
  }
}
async function refreshMemory() {
  const preserve = memoryDirty();
  const selected = memoryItem ? memoryItem.memory_id : "";
  const page = await api(`/api/memory/page?contact=${encodeURIComponent($("contact").value)}&before=${encodeURIComponent($("cutoff").value)}`);
  let selectedItem = null;
  if (selected && !page.items.some(item => item.memory_id === selected)) {
    selectedItem = preserve ? memoryItem : await api(`/api/memory/${encodeURIComponent(selected)}/current?before=${encodeURIComponent($("cutoff").value)}`);
  }
  memoryItems = []; memoryCursor = page.next_cursor;
  addMemoryItems(page.items, selected);
  if (selectedItem) addMemoryItems([selectedItem], selected);
  if (!preserve) await loadMemory(selected);
}
$("memory-select").addEventListener("change", () => {
  if (memoryDirty() && !window.confirm("Discard unsaved memory wording?")) { $("memory-select").value = memoryItem ? memoryItem.memory_id : ""; return; }
  const selected = $("memory-select").value;
  perform(async () => { await loadMemory(selected); notice("Memory and its recent revisions loaded."); });
});
$("refresh-memories").addEventListener("click", () => perform(async () => {
  const preserve = memoryDirty();
  await refreshMemory(); notice(preserve ? "Memories refreshed. Your unsaved wording is unchanged." : "Memories refreshed.");
}));
$("older-memories").addEventListener("click", () => perform(async () => {
  if (!memoryCursor) return;
  const page = await api(`/api/memory/page?contact=${encodeURIComponent($("contact").value)}&before=${encodeURIComponent($("cutoff").value)}&cursor=${encodeURIComponent(memoryCursor)}`);
  addMemoryItems(page.items); memoryCursor = page.next_cursor;
  notice("More memories loaded. Your selected memory and unsaved wording are unchanged.");
}));
$("older-memory-history").addEventListener("click", () => perform(async () => {
  if (!memoryItem || !memoryHistoryCursor) return;
  const page = await api(`/api/memory/${encodeURIComponent(memoryItem.memory_id)}/history/page?cursor=${memoryHistoryCursor}`);
  addMemoryHistory(page.items); memoryHistoryCursor = page.next_cursor;
  notice("Older revisions loaded. Your current wording is unchanged.");
}));
async function afterMemory(item) {
  memoryBaseline = ""; memoryItem = item;
  await refreshMemory();
  await refreshReviewState();
  await refreshMetrics();
  notice("Memory saved. Use a cutoff after its revision time and rebuild to use the change.");
}
$("memory-form").addEventListener("submit", event => {
  event.preventDefault(); perform(async () => {
    const values = memoryValues();
    let item;
    if (memoryItem) {
      const { kind, ...payload } = values;
      item = await api(`/api/memory/${memoryItem.memory_id}/edit`, { ...payload, expected_revision: memoryItem.revision });
    } else {
      if (!review || !review.context_current) throw new Error("Rebuild current source context before adding memory");
      item = await api("/api/memory", { ...values, contact: $("contact").value });
    }
    await afterMemory(item);
  });
});
$("memory-withdraw").addEventListener("click", () => perform(async () => {
  if (!$("memory-reason").value.trim()) throw new Error("Provide a reason for withdrawal");
  const item = await api(`/api/memory/${memoryItem.memory_id}/withdraw`, { expected_revision: memoryItem.revision, reason: $("memory-reason").value });
  await afterMemory(item); notice("Memory withdrawn; its revision history is retained.");
}));
$("current-time").addEventListener("click", () => perform(async () => { $("cutoff").value = new Date().toISOString(); await refreshMemory(); notice("Cutoff updated. Create a new review to rebuild its context."); }));
function resetPrivacy() {
  privacyPlan = null;
  $("privacy-contact").value = "";
  $("privacy-plan").textContent = "No removal preview loaded. Preview again after changes.";
}
$("privacy-contact").addEventListener("input", controls);
$("privacy-preview").addEventListener("click", () => perform(async () => {
  resetPrivacy();
  privacyPlan = await api(`/api/privacy?contact=${encodeURIComponent($("contact").value)}`);
  $("privacy-plan").textContent = JSON.stringify({ contact: privacyPlan.contact, records: privacyPlan.counts,
    blockers: privacyPlan.blockers, can_apply: privacyPlan.can_apply, plan_sha256: privacyPlan.plan_sha256 }, null, 2);
  notice(privacyPlan.can_apply ? "Review the counts. Type this contact’s identifier to enable removal." :
    "Removal is blocked because another scope retains source copies. No records were removed.");
}));
$("privacy-remove").addEventListener("click", () => {
  const plan = privacyPlan;
  if (!plan || !plan.can_apply || plan.contact !== $("contact").value || $("privacy-contact").value !== plan.contact) return;
  if (!window.confirm(`Permanently remove the reviewed stored records for ${plan.contact}? This includes messages, memory history, saved drafts, edits and feedback. There is no undo here. Original exports and backups remain.`)) return;
  perform(async () => {
    await api("/api/privacy/remove", { contact: plan.contact, expected_plan_sha256: plan.plan_sha256, confirm: true });
    // Reload also drops rendered packet/history copies and refreshes contacts.
    window.location.reload();
  });
});
async function refreshContacts() {
  const result = await api("/api/contacts");
  const picker = $("contact");
  const previous = picker.value;
  picker.replaceChildren();
  for (const item of result.contacts) {
    addText(picker, "option", item.contact).value = item.contact;
  }
  if (result.contacts.some(item => item.contact === previous)) picker.value = previous;
  selectedContact = picker.value;
}
function importStatus(text, error = false) {
  $("import-status").textContent = text;
  $("import-status").dataset.error = String(error);
}
function renderImportSample(report, recordLabel) {
  const disclosure = $("import-sample");
  const messages = $("import-sample-messages");
  const sample = report?.candidate_sample || [];
  messages.replaceChildren();
  disclosure.open = false;
  disclosure.hidden = !sample.length;
  if (!sample.length) return;
  $("import-sample-label").textContent = `Message excerpts (${sample.length} of ${report.would_insert} new)`;
  for (const item of sample) {
    const row = document.createElement("li");
    const timestamp = item.timestamp.replace("T", " ").replace(/(?:\.000000)?\+00:00$/, " UTC");
    addText(row, "h3", `${recordLabel} ${item.record} · ${timestamp}`);
    addText(row, "p", `From ${item.author} to ${item.recipient}`, "muted");
    addText(row, "p", item.body_excerpt, "snippet");
    addText(row, "p", `Source ${item.source} · ID ${item.id} · Thread ${item.thread}`, "muted");
    messages.append(row);
  }
}
function renderImportReport(report) {
  const counts = $("import-counts"), errors = $("import-errors"), omitted = $("import-omitted");
  const skips = $("import-skips");
  const reasons = Object.entries(report?.skip_reasons || {});
  counts.hidden = !report;
  const mapping = $("import-mapping");
  mapping.hidden = !report?.mapping;
  mapping.textContent = report?.mapping ?
    `Outbound messages to ${report.mapping.contact} in channel ${report.mapping.thread}` : "";
  errors.replaceChildren();
  skips.replaceChildren();
  errors.hidden = !report?.errors.length;
  omitted.hidden = !report?.errors_omitted;
  skips.hidden = !reasons.length;
  const recordLabel = report?.format === "mbox" ? "Mail item" : "Line";
  renderImportSample(report, recordLabel);
  if (!report) return;
  counts.textContent = `${report.would_insert} new · ${report.duplicates} duplicates · ${report.invalid} invalid · ${report.conflicts} conflicts · ${report.skipped} skipped`;
  for (const error of report.errors) addText(errors, "li", `${recordLabel} ${error.record}: ${error.reason}`);
  for (const [reason, count] of reasons) addText(skips, "li", `${reason} (${count})`);
  omitted.textContent = `${report.errors_omitted} additional errors omitted.`;
}
function updateImportFormat() {
  const format = $("import-format").value;
  const settings = importFormats[format];
  $("import-discord").hidden = format !== "discord-csv";
  $("import-file").accept = settings.accept;
  $("import-limit").textContent = `Up to ${importMaxBytes.toLocaleString()} bytes. ${settings.hint}`;
}
function resetImportPreview() {
  importPlan = null;
  renderImportReport(null);
  const file = $("import-file").files[0];
  if (!file) importStatus("");
  else if (!file.size || file.size > importMaxBytes) {
    importStatus(`Choose a file between 1 and ${importMaxBytes.toLocaleString()} bytes.`, true);
  } else importStatus("Preview this file to see which messages can be added.");
  controls();
}
$("import-format").addEventListener("change", () => {
  updateImportFormat();
  resetImportPreview();
});
$("import-file").addEventListener("change", resetImportPreview);
$("import-contact").addEventListener("input", resetImportPreview);
$("import-thread").addEventListener("input", resetImportPreview);
$("import-preview").addEventListener("click", () => perform(async () => {
  const file = $("import-file").files[0];
  const format = $("import-format").value;
  const query = mappingQuery(importMapping(format));
  importPlan = null;
  renderImportReport(null);
  importStatus("Checking the selected file…");
  try {
    const report = await uploadImport("preview", file, format, query);
    renderImportReport(report);
    if (!report.ready) {
      importStatus("Fix the listed errors and preview the corrected file.", true);
    } else if (report.would_insert === 0) {
      importStatus("This file has no new messages for this owner.");
    } else {
      importPlan = { file, format, query, digest: report.preview_sha256 };
      const count = report.would_insert;
      const total = count === 1 ? "1 new message" : `all ${count} new messages`;
      importStatus(`Preview ready. Check the excerpts before importing ${total}.`);
    }
  } catch (error) {
    importStatus(error.message, true);
  }
}));
$("import-apply").addEventListener("click", () => perform(async () => {
  const plan = importPlan;
  importPlan = null;
  renderImportReport(null);
  importStatus("Importing the reviewed messages…");
  let result;
  try {
    resetPrivacy();
    result = await uploadImport("apply", plan.file, plan.format, plan.query, plan.digest);
  } catch (error) {
    importStatus(error.message, true);
    return;
  }
  $("import-file").value = "";
  const detail = `Imported ${result.inserted} message${result.inserted === 1 ? "" : "s"}.`;
  importStatus(detail);
  try {
    await refreshContacts();
    if (review) {
      await refreshReviewState();
      await refreshMetrics();
    } else {
      await refreshContact();
    }
    if (selectedContact && !review) {
      notice("Choose a topic or open a saved review.");
    }
  } catch (error) {
    importStatus(`${detail} Workspace refresh failed. Reload when you’re ready to see the new messages.`, true);
  }
}));
$("cutoff").value = new Date().toISOString();
perform(async () => {
  const config = await api("/api/config");
  $("provider-state").textContent = `${config.drafting === "generative" ? "Local generative provider (human support review required)" : "Extractive baseline"} · review only · drafts stay in your local database`;
  importMaxBytes = config.import_max_bytes;
  updateImportFormat();
  await refreshContacts();
  $("import-panel").open = !selectedContact;
  await refreshContact();
  notice(selectedContact ? "Choose a topic or open a saved review." : "Add messages to start a review.");
});
