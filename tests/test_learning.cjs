const {test}=require('node:test');
const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const D=require('../public/learning-data.js');
const M=require('../public/learning-models.js');
const cat=JSON.parse(execFileSync(process.env.PYTHON||'python',['-c','import json;from thermocalc import catalog;print(json.dumps(catalog()))'],{encoding:'utf8'}));
const fBy=id=>cat.formulas.find(f=>f.id===id);
test('18 lessons, 18 practice items, 9 valid comparisons, 36 unique dictionary terms',()=>{
 assert.equal(Object.keys(D.lessons).length,18);assert.equal(D.practice.length,18);assert.equal(new Set(D.practice.map(p=>p.id)).size,18);assert.equal(D.comparisons.length,9);assert.equal(new Set(D.dictionary.map(d=>d[0])).size,36);
 for(const [id,l] of Object.entries(D.lessons)){assert.ok(fBy(id));assert.equal(l.steps.length,3);assert.ok(l.theory.length>20);}
 for(const [a,b,note] of D.comparisons){assert.ok(fBy(a)&&fBy(b)&&a!==b&&note);}
});
test('practice inputs match catalogue and all 18 independent expected answers match the API',()=>{
 const payload=D.practice.map(p=>{const f=fBy(p.id);assert.ok(f);assert.deepEqual(Object.keys(p.values).sort(),f.variables.map(v=>v.name).sort());assert.equal(p.values[p.target].unit,p.unit);assert.equal(p.values[p.target].value,'');return {action:'solve',equation:f.equation,values:p.values,target:p.target};});
 const out=JSON.parse(execFileSync(process.env.PYTHON||'python',['-c','import json,sys;from thermocalc import handle;print(json.dumps([handle(p) for p in json.load(sys.stdin)]))'],{input:JSON.stringify(payload),encoding:'utf8'}));
 out.forEach((r,i)=>{assert.ok(r.ok,r.error);assert.equal(r.unit,D.practice[i].unit);assert.ok(Math.abs(r.value-D.practice[i].expected)<=Math.max(Math.abs(r.value)*1e-6,1e-12),D.practice[i].id);});
});
for(const [id,input,expected] of [['gas',10,249.43387854],['motion',3,10.5],['circuit',12,2],['wave',2,5],['refraction',30,19.47122063449069],['decay',100,367.8794411714423]])test('simulation: '+id,()=>{const m=M.models.find(m=>m.id===id);assert.ok(Math.abs(m.value(input)-expected)<1e-8);for(let i=0;i<=100;i++)assert.ok(Number.isFinite(m.value(m.min+(m.max-m.min)*i/100)));});
test('numeric practice grading handles signs, tolerance and invalid values',()=>{assert.ok(M.matches(-12,-12));assert.ok(M.matches(9.05,9));assert.ok(!M.matches(12,-12));assert.ok(!M.matches(9.2,9));assert.ok(!M.matches(NaN,9));assert.ok(!M.matches(Infinity,9));assert.ok(M.matches(0,0));});
test('plot samples retain only finite coordinate pairs',()=>{assert.deepEqual(M.samplePoints({points:[[1,2],[3,4],[NaN,2],[1,Infinity],[1],null]}),[[1,2],[3,4]]);assert.deepEqual(M.samplePoints(null),[]);});
