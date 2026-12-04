/* Exercise actual inline workspace functions in a minimal DOM test double.
   This is not a real-browser rendering or click-through test. */
const {test}=require('node:test');
const assert=require('node:assert/strict');
const vm=require('node:vm');const fs=require('node:fs');
const source=fs.readFileSync('public/index.html','utf8').match(/<script>\s*"use strict";([\s\S]*?)<\/script>/)[1].split('$("#subject-filter").addEventListener')[0];
function env(){
 const elements=new Map();const fake=()=>({value:'',hidden:true,disabled:false,textContent:'',children:[],classList:{toggle(){},add(){},remove(){}},setAttribute(){},removeAttribute(){},append(...x){this.children.push(...x)},replaceChildren(...x){this.children=x},querySelector(){return null},events:{},addEventListener(k,fn){this.events[k]=fn}});
 const document={querySelector(id){if(!elements.has(id))elements.set(id,fake());return elements.get(id)},querySelectorAll(){return []},createElement:fake,createElementNS:fake};
 const c=vm.createContext({document,window:{},localStorage:{getItem(){return null},setItem(){}},matchMedia(){return {matches:true}},setTimeout,clearTimeout,AbortController,console});
 vm.runInContext(source,c);return {c,run:s=>vm.runInContext(s,c),el:id=>document.querySelector(id)};
}
function mockSolve(e){e.run(`S.cat={ok:true}; S.formula='ideal_gas'; S.equation='x=1'; S.rows=[]; let pending=[]; let rendered=[]; call=()=>new Promise(resolve=>pending.push(resolve)); showResult=r=>rendered.push(r.value); renderSteps=()=>{}; renderPlot=()=>{}; addHistory=()=>{};`);}
test('stale solve is discarded and cannot unlock a newer solve',async()=>{const e=env();mockSolve(e);const old=e.run('solve()');e.run('invalidateWorkspace(false)');const newer=e.run('solve()');e.run('pending[0]({ok:true,value:1})');await old;assert.equal(e.run('S.busy'),true);assert.equal(e.run('rendered.length'),0);e.run('pending[1]({ok:true,value:2})');await newer;assert.equal(e.run('rendered.join()'),'2');assert.equal(e.run('S.busy'),false);});
test('duplicate solve is blocked while waiting',async()=>{const e=env();mockSolve(e);const first=e.run('solve()');await e.run('solve()');assert.equal(e.run('pending.length'),1);e.run('pending[0]({ok:true,value:3})');await first;assert.equal(e.run('rendered.join()'),'3');});
test('custom describe is coalesced and rejected after edit',async()=>{const e=env();mockSolve(e);e.run(`S.formula=CUSTOM; $('#eq-input').value='x=1';`);const a=e.run('describeNow()'),b=e.run('describeNow()');assert.equal(e.run('pending.length'),1);e.run(`invalidateWorkspace(false); $('#eq-input').value='x=2'; pending[0]({ok:true})`);assert.equal(await a,false);assert.equal(await b,false);});
test('error clears prior working and plot',()=>{const e=env();e.run(`let cleared=false; renderPlot=p=>{cleared=p===null}; $('#working').hidden=false; $('#steps').children=['old']; showError('Invalid input');`);assert.equal(e.el('#working').hidden,true);assert.equal(e.el('#steps').children.length,0);assert.equal(e.run('cleared'),true);});
test('malformed stored history does not crash initialization',()=>{const e=env();assert.equal(e.run('cleanHistory({bad:true}).length'),0);assert.equal(e.run('cleanHistory([null,{}, {t:1,id:"x",title:"x",equation:"x=1",summary:"x=1",values:{x:{value:"",unit:"—"}}}]).length'),1);});

test('unit conversion ignores late responses for superseded input',async()=>{const e=env();e.run(`S.cat={units:{temperature:['K','°C','°F']}}; let timers=[]; setTimeout=fn=>{timers.push(fn);return timers.length}; clearTimeout=()=>{}; let pending=[]; call=()=>new Promise(resolve=>pending.push(resolve)); setupConverter(); timers[0](); $('#cv-value').value='100'; $('#cv-value').events.input(); timers[1](); pending[1]({ok:true,value:212});`);await Promise.resolve();await Promise.resolve();assert.equal(e.el('#cv-out').children[0],'212');e.run('pending[0]({ok:true,value:0})');await Promise.resolve();await Promise.resolve();assert.equal(e.el('#cv-out').children[0],'212');});
