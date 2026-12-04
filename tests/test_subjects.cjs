// Run from project root: node --test tests/test_subjects.cjs
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {subjects,subjectFor,filter}=require('../public/subjects.js');
const cat=JSON.parse(execFileSync(process.env.PYTHON || 'python',['-c','import json; from thermocalc import catalog; print(json.dumps(catalog()))'],{encoding:'utf8'}));
test('all 115 equations belong to exactly one of six subjects',()=>{
  assert.equal(subjects.length,6); assert.equal(filter(cat.formulas).length,115);
  assert.deepEqual(subjects.map(s=>filter(cat.formulas,s.id).length),[48,20,15,12,10,10]);
  for(const f of cat.formulas)assert.equal(subjects.filter(s=>s.categories.includes(f.category)).length,1);
});
test('scope and multi-word search',()=>{
  assert.ok(filter(cat.formulas,'mechanics','newton force').some(f=>f.id==='newton_second'));
  assert.equal(filter(cat.formulas,'thermal','ohm').length,0);
  assert.equal(filter(cat.formulas,'all','no-such-formula').length,0);
});
test('variable labels and units, normalized Unicode',()=>{
  assert.ok(filter(cat.formulas,'electric','Ω').some(f=>f.id==='ohm'));
  assert.ok(filter(cat.formulas,'optics','image distance').some(f=>f.id==='thin_lens'));
  assert.equal(subjectFor('Heat Transfer').id,'thermal');
});
