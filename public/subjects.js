/* Pure catalogue navigation: independent of the calculation engine. */
(function(root){
  'use strict';
  const subjects = [
    {id:'thermal',name:'Thermodynamics',icon:'ΔT',categories:['Ideal & Real Gases','First Law & Processes','Heat & Calorimetry','Second Law, Entropy & COP','Heat Transfer']},
    {id:'mechanics',name:'Mechanics',icon:'F',categories:['Mechanics']},
    {id:'electric',name:'Electricity & Magnetism',icon:'⚡',categories:['Electricity & Magnetism']},
    {id:'waves',name:'Waves & Oscillations',icon:'∿',categories:['Waves & Oscillations']},
    {id:'optics',name:'Optics',icon:'◈',categories:['Optics']},
    {id:'modern',name:'Modern Physics',icon:'ℏ',categories:['Modern Physics']}
  ];
  const normalize = s => String(s ?? '').normalize('NFKC').toLowerCase().replace(/[’‘]/g,"'").replace(/\s+/g,' ').trim();
  const subjectFor = category => subjects.find(s=>s.categories.includes(category));
  const searchIndex = new WeakMap();
  const filter = (formulas, subject='all', query='') => {
    const terms=normalize(query).split(' ').filter(Boolean);
    return formulas.filter(f=>{
      const sub=subjectFor(f.category);
      if(subject!=='all' && sub?.id!==subject)return false;
      if (!terms.length) return true;
      if (!searchIndex.has(f)) searchIndex.set(f, normalize([f.id,f.name,f.equation,f.category,f.note,sub?.name,...(f.variables||[]).flatMap(v=>[v.name,v.label,v.unit])].join(' ')));
      const hay=searchIndex.get(f);
      return terms.every(t=>hay.includes(t));
    });
  };
  const api={subjects,subjectFor,filter};
  if(typeof module!=='undefined' && module.exports)module.exports=api;
  else root.PhysicsSubjects=api;
})(globalThis);
