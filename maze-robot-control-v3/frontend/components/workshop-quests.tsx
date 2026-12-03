'use client';
import React from 'react';

const pins = [
  ['IR_LEFT','S0 · Left IR','sensor'],
  ['IR_CENTER_LEFT','S1 · Center-left IR','sensor'],
  ['IR_CENTER','S2 · Center IR','sensor'],
  ['IR_CENTER_RIGHT','S3 · Center-right IR','sensor'],
  ['IR_RIGHT','S4 · Right IR','sensor'],
  ['LEFT_PWM','Left motor · PWM','motor'],
  ['LEFT_IN_A','Left motor · IN A','motor'],
  ['LEFT_IN_B','Left motor · IN B','motor'],
  ['RIGHT_PWM','Right motor · PWM','motor'],
  ['RIGHT_IN_A','Right motor · IN A','motor'],
  ['RIGHT_IN_B','Right motor · IN B','motor'],
] as const;
const blanks = [
  ['BACK_ANGLE','Back turn angle',['180','90','270','360']],
  ['FULL_TURN','One full rotation',['360','180','90','270']],
  ['TURN_0','0° becomes',['F','L','R','B']],
  ['TURN_90','90° becomes',['R','F','L','B']],
  ['TURN_180','180° becomes',['B','F','L','R']],
  ['TURN_270','270° becomes',['L','F','R','B']],
] as const;

export function WorkshopQuests({block,onChange,disabled,checks,reductions}:{
  block:string;onChange:(block:string)=>void;disabled:boolean;
  checks?:{pins:Record<string,boolean>;reduction:boolean};reductions?:Record<string,string>;
}) {
  function pinValue(name:string){return block.match(new RegExp(`const int ${name} = (-?\\d+);`))?.[1]??'-1'}
  function blankLine(name:string){return block.split('\n').find(line=>line.includes('// BLANK_'+name))}
  function blankValue(name:string){const line=blankLine(name);return name.startsWith('TURN_')?line?.match(/return '([LFRB?])'/)?.[1]:line?.match(/= (\d+);/)?.[1]}
  function fillBlank(name:string,value:string){
    const line=blankLine(name);if(!line)return;
    const next=name.startsWith('TURN_')?line.replace(/return '[LFRB?]'/,`return '${value}'`):line.replace(/= \d+;/,`= ${value};`);
    onChange(block.replace(line,next));
  }
  const assigned=pins.filter(([name])=>pinValue(name)!=='-1').length;
  return <div className="quest-grid">
    <article className="quest-panel">
      <div className="row end"><span className="eyebrow">TRIAL I · WIRING RUNES</span><span className="pill">{assigned}/{pins.length} selected</span></div>
      <h3>Bind your sensors & motors</h3>
      <p className="muted">Match each signal to its connection. IR sensors use MCP3008 channel pins; motors use Arduino Uno digital pins.</p>
      <div className="sensor-runes" aria-label="Five IR sensors ordered from left to right">{['S0','S1','S2','S3','S4'].map((sensor,i)=><div key={sensor}><span aria-hidden="true">◈</span><strong>{sensor}</strong><small>{['Left','Center L','Center','Center R','Right'][i]}</small></div>)}</div>
      <details><summary>Open the wiring scroll</summary><p className="muted">From left to right: S0 → CH0, S1 → CH1, S2 → CH2, S3 → CH3, S4 → CH4. MCP3008 CLK / DOUT / DIN / CS → Uno A0 / A1 / A2 / A3.</p><p className="muted">Left motor PWM / IN A / IN B → D5 / D2 / D3. Right motor PWM / IN A / IN B → D6 / D4 / D7. D8 is the stop button; D9 / D10 are Bluetooth.</p></details>
      <div className="pin-fields">{pins.map(([name,label,kind])=>{
        const exists=new RegExp(`const int ${name} = -?\\d+;`).test(block);
        return <label className={'field '+(checks?(checks.pins[name]?'quest-correct':'quest-incorrect'):'')} key={name}>{label}
          <select aria-label={label+' pin'} disabled={disabled||!exists} value={pinValue(name)} onChange={e=>onChange(block.replace(new RegExp(`const int ${name} = -?\\d+;`),`const int ${name} = ${e.target.value};`))}>
            <option value="-1">Choose a pin…</option>{Array.from({length:kind==='sensor'?8:14},(_,i)=><option key={i} value={i}>{kind==='sensor'?'CH':'D'}{i}</option>)}
          </select>{checks&&<small>{checks.pins[name]?'✓ Correct connection':'↻ Check the wiring scroll'}</small>}
        </label>;
      })}</div>
    </article>
    <article className="quest-panel">
      <div className="row end"><span className="eyebrow">TRIAL IV · PATH ALCHEMY</span><span className="pill">6 blanks</span></div>
      <h3>Turn a detour into a shortcut</h3>
      <p className="muted">Reduce a sequence with B in the middle. Add the three turn angles, wrap at one full rotation, then return the matching direction. Repeat until no detours remain.</p>
      <div className="reduction-equation"><span>first</span><b>+</b><span>B</span><b>+</b><span>last</span><b>→</b><span className="gold-text">one turn</span></div>
      <p className="small">L = 270° · F = 0° · R = 90° · B = half a rotation</p>
      <div className="code reduction-code"><span className="code-comment">// Fill the missing parts of studentReduce()</span><br/>
        {blanks.slice(0,2).map(([name,label,options])=><div key={name}><span>const int {name==='BACK_ANGLE'?'backAngle':'fullTurn'} = </span><select aria-label={label} disabled={disabled||!blankLine(name)} value={['0','1',undefined].includes(blankValue(name))?'':blankValue(name)} onChange={e=>fillBlank(name,e.target.value)}><option value="" disabled>____</option>{[...options].sort((a,b)=>Number(a)-Number(b)).map(v=><option key={v} value={v}>{v}</option>)}</select>;</div>)}
        <div className="formula">net = (firstAngle + backAngle + lastAngle) % fullTurn;</div>
        {blanks.slice(2).map(([name,label,options],index)=><React.Fragment key={name}>
          <div>{index>0?'} ':''}{name==='TURN_270'?'else':`${index>0?'else ':''}if (net == ${name.slice(5)})`}{' {'}</div>
          <div style={{paddingLeft:16}}>return <select aria-label={label} disabled={disabled||!blankLine(name)} value={blankValue(name)==='?'?'':blankValue(name)??''} onChange={e=>fillBlank(name,e.target.value)}><option value="" disabled>____</option>{[...options].sort().map(v=><option key={v} value={v}>{v}</option>)}</select>;</div>
        </React.Fragment>)}
        <div>{'}'}</div>
      </div>
      <p className="small">Your choices update the C++ sketch. The simulator and Arduino both use your reduction function.</p>
      {checks&&<div className={'notice '+(checks.reduction?'success':'')}>{checks.reduction?'✓ All nine reduction rules passed':'↻ Reduction needs work. Review the angles and try again.'}</div>}
      {reductions&&<div className="reduction-results">{Object.entries(reductions).map(([rule,turn])=><span key={rule}>{rule} → {turn}</span>)}</div>}
    </article>
  </div>;
}
