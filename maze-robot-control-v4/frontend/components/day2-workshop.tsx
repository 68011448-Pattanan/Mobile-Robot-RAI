'use client';
import React,{useEffect,useRef,useState} from 'react';
import {Button} from './ui/button';
import {WorkshopQuests} from './workshop-quests';
import {MazeModel,RobotState} from '../lib/robot';

const API=process.env.NEXT_PUBLIC_API_URL||'http://127.0.0.1:8004';
const BEGIN='// BEGIN STUDENT EXERCISES',END='// END STUDENT EXERCISES';
type Frame={stage:string;pose:{x:number;y:number;theta:number};state:RobotState};
type Profile={sourceHash:string;choices:string[];checks:{lsrb:boolean;motors:Record<string,boolean>;pins:Record<string,boolean>;reduction:boolean};reductions:Record<string,string>;diagnostics:string};
type Run={passed:boolean;certificate:string|null;raw:string;path:string;reason:string;frames:Frame[];profile:Profile;events:{time:number;text:string}[]};
type Results={winner:string|null;results:{group:string;place:number;confirmedAt:number;path:string}[]};
const agenda=[['00–15',15,'Day 1 review','Wheel direction, sensors and PD line following.'],['15–40',25,'Field preparation','Wire the D8 button and review battery power, calibration and start/stop behavior.'],['40–60',20,'LSRB lesson','Left, Straight, Right, Back; junction detection and dead-end reduction.'],['60–105',45,'Simulation exercise','Select sensor and motor pins, complete motor values and LSRB, then fill the path reduction blanks. Compile, observe and debug.'],['105–120',15,'Transfer to Arduino','Pass learning and replay, export the sketch with its path, then flash the Uno.'],['120–170',50,'Real field test','Verify motors, calibrate sensors, run the exported path on battery power and confirm a physical finish.'],['170–180',10,'Winner and debrief','First instructor-confirmed physical finish wins. Review differences from simulation.']];
function save(name:string,text:string,type='text/plain'){
 const url=URL.createObjectURL(new Blob([text],{type}));const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
async function call(path:string,body?:unknown){const response=await fetch(API+'/workshop'+path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});const data=await response.json();if(!response.ok)throw Error(typeof data.detail==='string'?data.detail:JSON.stringify(data.detail));return data;}

export function Day2Workshop({source,setSource,active,stopRequest}:{source:string;setSource:(source:string)=>void;active:boolean;stopRequest:number}){
 const [maze,setMaze]=useState<MazeModel|null>(null),[profile,setProfile]=useState<Profile|null>(null),[run,setRun]=useState<Run|null>(null),[index,setIndex]=useState(0),[playing,setPlaying]=useState(false),[rate,setRate]=useState(2),[busy,setBusy]=useState(false),[error,setError]=useState(''),[message,setMessage]=useState(''),[fieldConfirmed,setFieldConfirmed]=useState(false),[group,setGroup]=useState(''),[physicalConfirmed,setPhysicalConfirmed]=useState(false),[results,setResults]=useState<Results>({winner:null,results:[]});

 const generation=useRef(0);

 const certificate=run?.passed?run.certificate:null;
 const frame=run?.frames[index];
 const first=source.indexOf(BEGIN)+BEGIN.length,last=source.indexOf(END);
 const block=source&&first>=BEGIN.length&&last>first?source.slice(first,last):'';
 function invalidate(){generation.current++;setRun(null);setProfile(null);setPlaying(false);setPhysicalConfirmed(false);setIndex(0);}
 function changeSource(next:string){invalidate();setSource(next);setMessage('');setError('');}
 async function action(fn:()=>Promise<void>){setBusy(true);setError('');setMessage('');try{await fn()}catch(e){setError((e as Error).message)}finally{setBusy(false)}}
 async function load(){const setup=await call('/setup');invalidate();setSource(setup.source);setMaze(setup.maze);setFieldConfirmed(false);setResults(await call('/results'));setMessage('Loaded the saved Version 4 student sketch.');}
 useEffect(()=>{let dead=false;call('/setup').then(setup=>{if(!dead){setSource(setup.source);setMaze(setup.maze)}}).catch(e=>{if(!dead)setError(e.message)});call('/results').then(r=>{if(!dead)setResults(r)}).catch(()=>{});return()=>{dead=true}},[setSource]);
 useEffect(()=>{if(!active){generation.current++;setPlaying(false)}},[active]);
 useEffect(()=>{if(stopRequest){generation.current++;setPlaying(false);setPhysicalConfirmed(false)}},[stopRequest]);

 useEffect(()=>{if(!playing||!run)return;const timer=setInterval(()=>setIndex(i=>{if(i>=run.frames.length-1){setPlaying(false);return i}return Math.min(run.frames.length-1,i+1)}),250/rate);return()=>clearInterval(timer)},[playing,run,rate]);
 async function compile(){setProfile(null);const revision=generation.current;const p=await call('/compile',{source});if(revision!==generation.current)return;setProfile(p);setMessage('C++ compiled. Inspect the wiring, reduction, motor and branch checks, then observe a run.');}
 async function simulate(){setPlaying(false);setRun(null);const revision=generation.current;const result=await call('/simulate',{source,fieldConfirmed});if(revision!==generation.current)return;setProfile(result.profile);setRun(result);setIndex(0);setPlaying(true);setMessage(result.passed?'Simulation passed. Replay or export the verified sketch and path.':result.reason);}

 async function exportSketch(){const response=await fetch(API+'/workshop/export',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({certificate})});if(!response.ok){const data=await response.json();throw Error(data.detail)}save('workshop_robot.ino',await response.text());setMessage('Put the downloaded file in a workshop_robot folder and upload it with Arduino IDE.');}


 return <div className="stack workshop">
  <section className="card workshop-hero"><div className="hero-sigil" aria-hidden="true">✦</div><div className="eyebrow">THE ARCANE ROBOT ACADEMY · DAY II</div><h2>The labyrinth awaits.</h2><p className="hero-copy">Wire your familiar. Master its movement. Distill a winding path into a single spell, and guide your robot to the finish bar.</p><div className="hero-facts"><span>◈ <b>5</b> IR sensors</span><span>✧ <b>4</b> coding trials</span><span>◷ <b>180</b> minutes</span><span>★ <b>1</b> final goal</span></div><details><summary>180-minute workshop agenda</summary><div className="table-wrap"><table><thead><tr><th>Minutes</th><th>Session</th><th>Activity</th></tr></thead><tbody>{agenda.map(([range,minutes,title,description])=><tr key={String(range)}><td>{range} ({minutes} min)</td><td>{title}</td><td>{description}</td></tr>)}</tbody></table></div></details></section>

  <section className="card"><div className="row end"><h2>1. Complete the four trials</h2><Button variant="secondary" disabled={busy} onClick={()=>action(load)}>Reload saved .ino</Button></div><p className="muted">Edit <code>firmware/workshop_robot/workshop_robot.ino</code> in Arduino IDE and reload it here, or edit the exercise block below and download your sketch. Only this block is editable for the workshop.</p><p><strong>Trial II · Motor incantations.</strong> F = forward, L = left pivot, R = right pivot, B = clockwise U-turn. Return left and right wheel commands using <code>speed</code> and <code>-speed</code>. <strong>Trial III · Junction wisdom.</strong> LSRB: choose Left → Straight (F) → Right → Back from the available branches.</p><WorkshopQuests block={block} onChange={next=>changeSource(source.slice(0,first)+next+source.slice(last))} disabled={busy||!source} checks={profile?.checks} reductions={profile?.reductions}/><details className="source-scroll"><summary>Open the C++ spellbook · motor values, LSRB & full exercise source</summary><p className="muted">Complete Trial II in studentMotors and Trial III in studentChoose. Guided pin and reduction choices above stay synchronized with this source.</p><label className="field">Student C++ exercise block<textarea aria-label="Student Arduino exercises" spellCheck={false} rows={21} value={block} disabled={busy||!source} onChange={e=>changeSource(source.slice(0,first)+e.target.value+source.slice(last))}/></label></details><div className="toolbar" style={{marginTop:16}}><Button disabled={busy||!source} onClick={()=>action(compile)}>{busy?'Working…':'Compile exercises'}</Button><Button variant="secondary" disabled={busy||!source} onClick={()=>save('workshop_robot.ino',source)}>Download current sketch</Button><label className="field">Load edited .ino<input aria-label="Load student ino" disabled={busy} type="file" accept=".ino" onChange={e=>{const file=e.target.files?.[0];e.target.value='';if(file)action(async()=>{const next=await file.text();if(!next.includes(BEGIN)||!next.includes(END))throw Error('Load the complete workshop_robot.ino sketch, including the marked student exercises.');changeSource(next)})}}/></label></div>{profile&&<><div className="notice">Wiring: {Object.values(profile.checks.pins).every(Boolean)?'PASS':'Needs work'} · Path reduction: {profile.checks.reduction?'PASS':'Needs work'} · LSRB branch checks: {profile.checks.lsrb?'PASS':'Needs work'} · Motor checks: {Object.entries(profile.checks.motors).map(([turn,pass])=>`${turn}: ${pass?'PASS':'Needs work'}`).join(' · ')}</div><div className="table-wrap"><table><thead><tr><th>Left</th><th>Straight</th><th>Right</th><th>Your choice</th></tr></thead><tbody>{profile.choices.map((choice,mask)=><tr key={mask}><td>{mask&4?'Yes':'No'}</td><td>{mask&2?'Yes':'No'}</td><td>{mask&1?'Yes':'No'}</td><td>{choice}</td></tr>)}</tbody></table></div>{profile.diagnostics&&<pre className="code">{profile.diagnostics}</pre>}</>}</section>
  <section className="card"><h2>2. Check the shared field and observe the simulation</h2><p className="muted">Print this field at actual size. {maze?`${maze.width*maze.scale} × ${maze.height*maze.scale} mm; line ${maze.lineWidth*maze.scale} mm; start heading ${maze.heading}° (up the first corridor)`:'Loading field…'}. Use the start and finish bars shown on the map.</p><div className="toolbar"><Button variant="secondary" disabled={!maze} onClick={()=>action(async()=>{const response=await fetch(API+'/workshop/field.svg');if(!response.ok)throw Error('Field unavailable');save('day2-field-v4.svg',await response.text(),'image/svg+xml')})}>Download physical field SVG</Button><Button variant="secondary" disabled={!maze} onClick={()=>save('day2-field-v4.json',JSON.stringify(maze,null,2),'application/json')}>Download maze JSON</Button></div><label className="row"><input type="checkbox" disabled={busy} checked={fieldConfirmed} onChange={e=>{invalidate();setFieldConfirmed(e.target.checked)}}/>Instructor confirms the real field matches this layout, dimensions, line width, start heading and finish marker.</label><div className="toolbar" style={{marginTop:16}}><Button disabled={busy||!source||!maze} onClick={()=>action(simulate)}>Run student simulation</Button><Button variant="secondary" disabled={!run} onClick={()=>setPlaying(!playing)}>{playing?'Pause animation':'Play animation'}</Button><Button variant="secondary" disabled={!run} onClick={()=>{setPlaying(false);setIndex(i=>Math.min(i+1,(run?.frames.length||1)-1))}}>Step</Button><select aria-label="Workshop animation speed" value={rate} onChange={e=>setRate(Number(e.target.value))}>{[1,2,4,8].map(v=><option key={v} value={v}>{v}×</option>)}</select></div>
   {maze&&<WorkshopMap maze={maze} run={run} index={index}/>}
   {run&&<><input aria-label="Workshop simulation frame" className="progress" type="range" min={0} max={run.frames.length-1} value={index} onChange={e=>{setPlaying(false);setIndex(Number(e.target.value))}}/><div className="metrics"><div className="metric">Stage<div className="value" style={{fontSize:19}}>{frame?.stage}</div><small>{frame?.state.mode}</small></div><div className="metric">Simulation time<div className="value">{((frame?.state.runtime||0)/1000).toFixed(1)} s</div></div><div className="metric">Left / right motor<div className="value">{frame?.state.leftMotor.toFixed(0)} / {frame?.state.rightMotor.toFixed(0)}</div></div><div className="metric">Position error<div className="value">{frame?.state.error.toFixed(0)}</div></div></div><p className="muted">Sensor ADC: {frame?.state.sensors.join(' · ')}<br/>Raw path: {frame?.state.rawPath||'—'} · Reduced path: {frame?.state.optimizedPath||'—'}</p><div className={'notice '+(run.passed?'success':'')}>{run.passed?'PASS':'Not certified'} · {run.reason}{!fieldConfirmed&&' Instructor field confirmation is required for export.'}</div><details><summary>Robot decision timeline</summary><div className="timeline">{run.events.map((event,i)=><p key={i}>{event.time.toFixed(2)} s · {event.text}</p>)}</div></details></>}
  </section>
  <section className="card guide">
   <h2>3. Run the exported sketch on the field</h2>
   <p>Export the passed sketch, put it in a folder named <code>workshop_robot</code>, and flash the Arduino Uno using USB and the Adafruit MCP3008 and BusIO libraries. Then unplug USB and power the robot from its battery.</p>
   <div className="toolbar">
    <Button disabled={busy||!certificate} onClick={()=>action(exportSketch)}>Export passed Arduino sketch + path</Button>
    <Button variant="secondary" disabled={!certificate} onClick={()=>save('passed_path.txt',run!.path+'\n')}>Download passed path TXT</Button>
   </div>
   <ol>
    <li>To calibrate, hold D8 while powering on. Place all five sensors over white, then release D8. Sweep all sensors over the black line and press D8 to save. A rapid LED blink means calibration failed. Power cycle with D8 held to retry.</li>
    <li>Place the robot at the lower-right START facing up the first corridor. Hold D8 for one second and release. The robot waits 1.5 seconds before moving.</li>
    <li>Press D8 during the countdown or run to stop. A solid LED indicates the robot reached the finish. Return the robot to START before starting another run.</li>
   </ol>
  </section>
  <section className="card"><h2>4. First group to pass the physical test wins</h2><p className="muted">The instructor records each finish after observing the real robot reach the field&apos;s finish without assistance. Simulation completion alone does not win.</p><div className="fields"><label className="field">Group name<input aria-label="Workshop group name" value={group} maxLength={60} onChange={e=>{setGroup(e.target.value);setPhysicalConfirmed(false)}}/></label></div><label className="row"><input type="checkbox" checked={physicalConfirmed} disabled={!certificate} onChange={e=>setPhysicalConfirmed(e.target.checked)}/>Instructor confirms this group completed the real field without touching or repositioning the robot.</label><div className="toolbar" style={{marginTop:16}}><Button disabled={busy||!certificate||!group.trim()||!physicalConfirmed} onClick={()=>action(async()=>{setResults(await call('/results',{certificate,group,physicalFinishConfirmed:physicalConfirmed}));setPhysicalConfirmed(false);setMessage('Physical finish recorded.');})}>Record confirmed finish</Button><Button variant="secondary" onClick={()=>action(async()=>setResults(await call('/results')))}>Refresh results</Button></div>{results.winner&&<div className="notice success">Winner: {results.winner}</div>}<table><thead><tr><th>Place</th><th>Group</th><th>Confirmed finish</th><th>Path</th></tr></thead><tbody>{results.results.map(row=><tr key={row.place}><td>{row.place}</td><td>{row.group}</td><td>{new Date(row.confirmedAt*1000).toLocaleString()}</td><td>{row.path}</td></tr>)}</tbody></table></section>
  {message&&<div role="status" className="notice success workshop-feedback" onClick={()=>setMessage('')}>{message}</div>}{error&&<div role="alert" className="notice error workshop-feedback" onClick={()=>setError('')}><pre style={{whiteSpace:'pre-wrap',margin:0}}>{error}</pre></div>}
 </div>;
}

function WorkshopMap({maze,run,index}:{maze:MazeModel;run:Run|null;index:number}){
 const start=maze.graph.nodes.find(node=>node.id===maze.start)!;
 const finish=maze.graph.nodes.find(node=>node.id===maze.finish)!;
 const frame=run?.frames[index];
 const pose=frame?.pose??{...start,theta:maze.heading*Math.PI/180};
 const trail=run?.frames.slice(0,index+1).filter(item=>item.stage===frame?.stage);
 return <svg className="maze" viewBox={`0 0 ${maze.width} ${maze.height}`} role="img" aria-label="Workshop robot simulation">
   <rect width={maze.width} height={maze.height} fill="#0b1422"/>
   {maze.graph.edges.map(edge=><polyline key={edge.id} points={edge.points.map(p=>`${p.x},${p.y}`).join(' ')} fill="none" stroke="#f2f5fa" strokeWidth={maze.lineWidth} strokeLinecap="round"/>)}
   {maze.markers&&Object.entries(maze.markers).map(([name,marker])=><rect key={name} {...marker} fill={name==='start'?'#f2f5fa':'#f4cf83'}/>)}
   <text x={start.x} y={start.y+55} textAnchor="middle" fill="#b6cce5" fontSize="29">START</text>
   <text x={finish.x-42} y={finish.y+9} textAnchor="end" fill="#f4cf83" fontSize="29">FINISH</text>
   {trail&&<polyline fill="none" stroke="#58e9bb" strokeWidth="4" points={trail.map(item=>`${item.pose.x},${item.pose.y}`).join(' ')}/>}
   <g transform={`translate(${pose.x} ${pose.y}) rotate(${pose.theta*180/Math.PI}) scale(${1/maze.scale})`}>
     <rect x="-28" y="-38" width="56" height="76" rx="9" fill="#17394f" stroke="#58e9bb" strokeWidth="2"/>
     {[-12,-6,0,6,12].map((y,i)=><circle key={i} aria-label={`IR sensor S${i}`} cx="24" cy={y} r="2.5" fill={(frame?.state.normalized[i]??0)>400?'#f4cf83':'#af8df4'}/>)}
     <path d="M8 -10L22 0L8 10" fill="none" stroke="#58e9bb" strokeWidth="3"/>
   </g>
 </svg>
}
