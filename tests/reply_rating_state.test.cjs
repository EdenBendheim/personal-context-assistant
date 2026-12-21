const {test} = require('node:test');
const assert = require('node:assert/strict');
const {restore, progress, nextPending} = require('../src/personal_context/web/reply_rating_state.js');
const packet = {cases:[{criteria:{thanks:'Thank them', question:'Ask a question'}, candidates:[{id:'reply-001'}]}]};
const template = {version:1, packet_sha256:'a'.repeat(64), reviewer_kind:null, prior_exposure:null,
  ratings:{'reply-001':{support:null,completed:[],note:''}}};
function completed() { return {...structuredClone(template), reviewer_kind:'human', prior_exposure:false,
  ratings:{'reply-001':{support:'uncertain',completed:['thanks'],note:'The question assumes a commitment.'}}}; }
test('restore partial or completed ratings without mutating or aliasing input', () => {
  assert.deepEqual(restore(packet, template, template), template);
  const input = completed(), original = structuredClone(input), result = restore(packet, template, input);
  assert.deepEqual(result, original);
  result.ratings['reply-001'].completed.push('question');
  assert.deepEqual(input, original);
  assert.equal(template.reviewer_kind, null);
});
test('wrong packet, reviewer metadata or candidate IDs cannot replace current work', () => {
  for (const change of [x=>x.packet_sha256='b'.repeat(64), x=>x.version=true,
    x=>x.reviewer_kind='anonymous', x=>x.prior_exposure='false',
    x=>delete x.ratings['reply-001'], x=>x.ratings.extra=x.ratings['reply-001'], x=>x.extra='unexpected']) {
    const input=completed(); change(input);
    assert.throws(()=>restore(packet,template,input));
  }
  assert.deepEqual(restore(packet,template,template),template);
});
test('malformed judgments, duplicate or foreign actions and oversized notes are refused', () => {
  for (const value of [null, [], {support:'yes',completed:[],note:'Note'},
    {support:'supported',completed:['thanks','thanks'],note:'Note'},
    {support:'supported',completed:['unknown'],note:'Note'},
    {support:'supported',completed:['toString'],note:'Note'},
    {support:'supported',completed:[],note:'x'.repeat(1001)}]) {
    const input=completed(); input.ratings['reply-001']=value;
    assert.throws(()=>restore(packet,template,input));
  }
});

test('progress counts only judgments with a support rating and reason', () => {
  const packet = {cases:[
    {candidates:[{id:'a'},{id:'b'}]},
    {candidates:[]},
    {candidates:[{id:'c'}]},
  ]};
  const ratings = {reviewer_kind:'human', prior_exposure:null, ratings:{
    a:{support:'unsupported', note:'The proposed date is missing.', completed:[]},
    b:{support:null, note:'Notes without a support rating.', completed:[]},
    c:{support:'uncertain', note:'  ', completed:[]},
  }};
  assert.deepEqual(progress(packet, ratings), {
    total:3,
    pending:[{caseIndex:0,candidateId:'b'},{caseIndex:2,candidateId:'c'}],
    caseCounts:[{total:2,pending:1},{total:0,pending:0},{total:1,pending:1}],
    missingReviewerFields:['prior_exposure'],
  });
  ratings.prior_exposure = false;
  assert.deepEqual(progress(packet, ratings).missingReviewerFields, []);
});

test('next pending draft skips empty and complete cases and wraps', () => {
  const pending = [{caseIndex:0,candidateId:'b'},{caseIndex:2,candidateId:'c'}];
  assert.equal(nextPending(pending, 0), pending[0]);
  assert.equal(nextPending(pending, 1), pending[1]);
  assert.equal(nextPending(pending, 3), pending[0]);
  assert.equal(nextPending([], 0), undefined);
});

test('blank notes use the same Unicode whitespace rule as the coordinator', () => {
  const ratings = completed();
  for (const note of ['\u0085', '\u001c\u001f', ' \u00a0\u2028 ']) {
    ratings.ratings['reply-001'].note = note;
    assert.deepEqual(progress(packet, ratings).pending, [{caseIndex:0, candidateId:'reply-001'}]);
  }
  for (const note of ['\ufeff', '\u0085Evidence is missing.', 'Evidence is missing.\u001c']) {
    ratings.ratings['reply-001'].note = note;
    assert.deepEqual(progress(packet, ratings).pending, []);
  }
});
