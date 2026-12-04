/* Additional study tools. All calculations continue through the original API and solve(). */
(() => {
  'use strict';
  const el = id => document.getElementById(id);
  const experiments = [
    {id:'ideal_gas',name:'Pressure inside a gas vessel',topic:'Ideal gases',prompt:'One mole of gas occupies 10 L at 300 K. Find its pressure.',target:'P',values:{P:['','kPa'],V:[10,'L'],n:[1,'mol'],R:[8.314462618,'J/(mol·K)'],T:[300,'K']}},
    {id:'adiabatic_pv',name:'Adiabatic compression',topic:'First law',prompt:'Air at 100 kPa is compressed reversibly from 1 L to 0.5 L. Find final pressure.',target:'P2',values:{P1:[100,'kPa'],V1:[1,'L'],P2:['','kPa'],V2:[0.5,'L'],gamma:[1.4,'—']}},
    {id:'first_law',name:'Energy balance',topic:'First law',prompt:'A system receives 500 J of heat and performs 200 J of work. Find its change in internal energy.',target:'dU',values:{dU:['','J'],Q:[500,'J'],W:[200,'J']}},
    {id:'sensible_heat',name:'Heating a water sample',topic:'Calorimetry',prompt:'Heat 2 kg of water from 20 °C to 80 °C. Find the heat required.',target:'Q',values:{Q:['','kJ'],m:[2,'kg'],c:[4186,'J/(kg·K)'],T1:[20,'°C'],T2:[80,'°C']}},
    {id:'latent_heat',name:'Melting ice',topic:'Calorimetry',prompt:'Find the energy needed to melt 0.5 kg of ice at its melting point.',target:'Q',values:{Q:['','kJ'],m:[0.5,'kg'],L:[334000,'J/kg']}},
    {id:'carnot_efficiency',name:'Ideal heat engine',topic:'Second law',prompt:'Find maximum efficiency between reservoirs at 500 K and 300 K.',target:'eta',values:{eta:['','%'],Tc:[300,'K'],Th:[500,'K']}},
    {id:'conduction',name:'Heat through a glass pane',topic:'Heat transfer',prompt:'Find steady conduction through 5 mm glass, area 2 m², between 20 °C and −5 °C.',target:'Qdot',values:{Qdot:['','W'],k:[0.8,'W/(m·K)'],A:[2,'m²'],Th:[20,'°C'],Tc:[-5,'°C'],L:[5,'mm']}},
    {id:'radiation',name:'Radiating surface',topic:'Heat transfer',prompt:'Find net radiated power from a 1 m² black body at 100 °C in surroundings at 20 °C.',target:'Qdot',values:{Qdot:['','W'],e:[1,'—'],sigma:[5.670374419e-8,'W/(m²·K⁴)'],A:[1,'m²'],Ts:[100,'°C'],Tsur:[20,'°C']}},
    {"id": "newton_second", "name": "Newton’s second law", "topic": "Mechanics", "prompt": "A 5 kg object accelerates at −2 m/s². Find the signed net force.", "target": "F", "values": {"F": ["", "N"], "m": [5, "kg"], "a": [-2, "m/s²"]}},
    {"id": "ohm", "name": "Ohm’s law", "topic": "Electricity & Magnetism", "prompt": "A 2 A current flows through a 6 Ω resistor. Find its voltage.", "target": "V", "values": {"V": ["", "V"], "I": [2, "A"], "R_e": [6, "Ω"]}},
    {"id": "wave_speed", "name": "Wave speed", "topic": "Waves & Oscillations", "prompt": "A 50 Hz wave has a wavelength of 2 m. Find its speed.", "target": "vel", "values": {"vel": ["", "m/s"], "f": [50, "Hz"], "lambda_w": [2, "m"]}},
    {"id": "thin_lens", "name": "Thin lens equation", "topic": "Optics", "prompt": "A converging lens has focal length 0.1 m and object distance 0.3 m. Find the image distance.", "target": "di", "values": {"di": ["", "m (signed)"], "focal": [0.1, "m (signed)"], "do": [0.3, "m (signed)"]}},
    {"id": "photon_wavelength", "name": "Photon energy from wavelength", "topic": "Modern Physics", "prompt": "Find the energy in eV of a 500 nm photon in vacuum.", "target": "E", "values": {"E": ["", "eV"], "h_P": [6.62607015e-34, "J·s"], "c_light": [299792458.0, "m/s"], "lambda_w": [500, "nm"]}}
  ];
  const rawSaved = store.get('tf-saved-formulas', []);
  let saved = Array.isArray(rawSaved) ? rawSaved.filter(x => typeof x === 'string') : [];
  const rawNotes = store.get('tf-notebook', {});
  const notes = rawNotes && typeof rawNotes === 'object' && !Array.isArray(rawNotes) ? rawNotes : {};
  let shownNote = null;
  function node(tag, text, className) { const n = document.createElement(tag); if(text != null) n.textContent=text; if(className) n.className=className; return n; }
  function loadExperiment(ex) {
    if (!S.cat || S.busy) return;
    history.replaceState(null, '', '#'+ex.id);
    selectFormula(ex.id);
    for (const r of S.rows) {
      const v = ex.values[r.name];
      if (v) { r.input.value=String(v[0]); r.select.value=v[1]; }
    }
    S.target=ex.target;
    refreshSolve();
    if(el('dlg-examples').open) el('dlg-examples').close();
    setDrawer(false);
    el('title').scrollIntoView({block:'start',behavior:reducedMotion?'instant':'smooth'});
    el('solve').focus({preventScroll:true});
  }
  function renderExperiments() {
    el('experiment-list').replaceChildren(...experiments.map(ex => {
      const card=node('article',null,'experiment-card');
      const button=node('button','Load experiment','btn small');button.type='button';
      button.addEventListener('click',()=>loadExperiment(ex));
      card.append(node('span',ex.topic,'eyebrow'),node('h3',ex.name),node('p',ex.prompt),button);return card;
    }));
  }
  function syncSaved() {
    const list=el('saved-list');
    if (!S.cat) {list.replaceChildren(node('p','Loading library…'));return;}
    const entries=saved.map(id => S.cat.formulas.find(f=>f.id===id)).filter(Boolean);
    list.replaceChildren(...(entries.length?entries.map(f=>{
      const b=node('button',f.name); b.type='button';b.addEventListener('click',()=>{location.hash=f.id;setDrawer(false);});return b;
    }):[node('p','Save formulas you revisit.') ]));
    el('saved-count').textContent=String(entries.length);
    const canSave=S.formula && S.formula!==CUSTOM && S.cat.formulas.some(f=>f.id===S.formula);
    const active=canSave && saved.includes(S.formula);
    const b=el('save-formula');b.disabled=!canSave;b.textContent=active?'★ Saved':'☆ Save';b.setAttribute('aria-pressed',String(!!active));
  }
  function sync() {
    syncSaved();
    el('session-count').textContent=String(S.history.length);
    el('load-example').disabled=!!S.busy||!experiments.some(ex=>ex.id===S.formula);
    el('save-plot').disabled=!(S.chart && S.lastPlot && S.lastPlot.points.length && el('plot-empty').hidden);
    el('print-result').disabled=!el('readout').querySelector('.readout-main');
    const noteKey=S.formula || null;
    el('lab-notes').disabled=!noteKey;
    if (noteKey!==shownNote) {
      shownNote=noteKey;
      el('lab-notes').value=noteKey && typeof notes[noteKey]==='string'?notes[noteKey]:'';
      el('note-status').textContent='Local notebook';
    }
  }
  el('save-formula').addEventListener('click',()=>{
    if(!S.formula||S.formula===CUSTOM) return;
    saved=saved.includes(S.formula)?saved.filter(id=>id!==S.formula):[...saved,S.formula];
    store.set('tf-saved-formulas',saved);syncSaved();
  });
  el('lab-notes').addEventListener('input',()=>{
    if(!shownNote)return;notes[shownNote]=el('lab-notes').value;
    try{localStorage.setItem('tf-notebook',JSON.stringify(notes));el('note-status').textContent='Saved locally';}
    catch{el('note-status').textContent='Session only';}
  });
  el('open-examples').addEventListener('click',()=>el('dlg-examples').showModal());
  el('open-guide').addEventListener('click',()=>el('dlg-guide').showModal());
  el('load-example').addEventListener('click',()=>{const ex=experiments.find(x=>x.id===S.formula);if(ex)loadExperiment(ex);});
  el('save-plot').addEventListener('click',()=>{
    if(!S.chart || !el('plot-empty').hidden)return;
    const src=el('chart'), out=document.createElement('canvas');out.width=src.width;out.height=src.height;
    const ctx=out.getContext('2d');ctx.fillStyle=css('--panel');ctx.fillRect(0,0,out.width,out.height);ctx.drawImage(src,0,0);
    const link=node('a');link.download='physiforge-'+(S.formula||'plot')+'.png';link.href=out.toDataURL('image/png');link.click();
  });
  el('print-result').addEventListener('click',()=>{
    // Print the last displayed derivation, not current mutable input fields.
    if (!el('readout').querySelector('.readout-main')) return;
    window.print();
  });
  renderExperiments();
  const observer=new MutationObserver(()=>sync());
  // Observe only original render targets, not the additional tools (avoid mutation loops).
  for(const id of ['title','readout','history','plot-empty','solve']) observer.observe(el(id),{childList:true,subtree:true,attributes:id==='plot-empty'||id==='solve',attributeFilter:['hidden','aria-busy']});
  addEventListener('hashchange',sync);
  sync();
})();
