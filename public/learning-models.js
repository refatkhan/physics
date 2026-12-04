/* Independent educational models; no changes to the generic equation solver. */
(function(root){
'use strict';
const models=[
 {id:'gas',subject:'Thermodynamics',name:'Isothermal gas piston',input:'Volume',unit:'L',min:2,max:20,step:.5,initial:10,output:'Pressure',outUnit:'kPa',note:'One mole, 300 K; ideal gas at equilibrium. The piston position represents volume, not time.',value:v=>8.314462618*300/v},
 {id:'motion',subject:'Mechanics',name:'Constant acceleration',input:'Elapsed time',unit:'s',min:0,max:8,step:.1,initial:3,output:'Displacement',outUnit:'m',note:'Initial velocity 2 m/s, acceleration +1 m/s²; a one-dimensional motion model.',value:t=>2*t+.5*t*t},
 {id:'circuit',subject:'Electricity & Magnetism',name:'Ohmic circuit',input:'Applied voltage',unit:'V',min:0,max:24,step:.5,initial:12,output:'Current',outUnit:'A',note:'Ideal 6 Ω resistor held at constant resistance; ideal source and wires.',value:v=>v/6},
 {id:'wave',subject:'Waves & Oscillations',name:'Traveling sinusoidal wave',input:'Frequency',unit:'Hz',min:1,max:5,step:.1,initial:2,output:'Wavelength',outUnit:'m',note:'Wave speed fixed at 10 m/s; spatial profile shown at t=0, amplitude 1 m.',value:f=>10/f},
 {id:'refraction',subject:'Optics',name:'Refraction at a boundary',input:'Incident angle',unit:'°',min:0,max:85,step:1,initial:40,output:'Transmitted angle',outUnit:'°',note:'Air (n=1) to glass (n=1.5); angles from the normal. No reflected ray shown.',value:a=>Math.asin(Math.sin(a*Math.PI/180)/1.5)*180/Math.PI},
 {id:'decay',subject:'Modern Physics',name:'Radioactive decay',input:'Elapsed time',unit:'s',min:0,max:500,step:5,initial:100,output:'Expected remaining nuclei',outUnit:'',note:'Initial population 1000, constant decay rate 0.01 s⁻¹; continuous expected value, not individual random events.',value:t=>1000*Math.exp(-.01*t)}
];
const matches=(answer,expected)=>Number.isFinite(answer)&&Number.isFinite(expected)&&Math.abs(answer-expected)<=(expected===0?1e-12:Math.abs(expected)*.01);
function samplePoints(plot){return Array.isArray(plot?.points)?plot.points.filter(p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)):[];}
const api={models,matches,samplePoints};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.PhysicsLearningModels=api;
})(globalThis);
