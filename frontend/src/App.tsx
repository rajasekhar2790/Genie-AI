import React, { useCallback, useEffect, useRef, useState } from 'react';

type Domain = 'personal' | 'devops';
type View = 'chat' | 'knowledge' | 'skills' | 'capabilities' | 'usage' | 'voice' | 'upstreams' | 'connections';
type Message = {role: 'user' | 'assistant'; body: string};
type Skill = {id:string; domain:string; description:string; ready:boolean; origin?:string; source_repo?:string|null; runtime?:string; runtime_installed?:boolean};
type Upstream = {id:string; repo:string; kind:string; license:string; decision:string; accepted_sha?:string; seen_sha?:string; last_checked?:number};
type Capability = {id:string;name:string;owner:string;repo:string;category:string;license:string;risk:string;execution_policy:string;adapter:string;fork:boolean;runtime_installed:boolean;guide_installed:boolean;license_verification:string};
type Usage = {domain:Domain;verified_events:number;providers:{provider:string;model:string;calls:number;input_tokens:number;output_tokens:number;avg_latency_ms:number|null}[];note:string};
type GoogleStatus = {configured:boolean; gmail:string; calendar:string};
type VoiceStatus = {enabled:boolean;architecture:string;connected:boolean;last_seen_seconds_ago:number|null;wake_word:string;stt_model:string;privacy:string;echo_tail_seconds:number;client?:string|null;client_version?:string|null};
type Job = {id:string;category:string;status:string;result:string;created_at:number};
type KnowledgeNote = {id:string;domain:Domain;title:string;body:string;kind:string;source_url?:string|null};
type KnowledgeLink = {id:string;from_id:string;to_id:string;relation:string};
type KnowledgeGraph = {domain:Domain;mode:string;nodes:KnowledgeNote[];links:KnowledgeLink[]};
type Assessment = {domain:Domain;method:string;knowledge:{note_count:number;link_count:number;evidence:string};
  connections:{connected_services:string[];evidence:string};capabilities:{guidance_skill_count:number;evidence:string};
  cadence:{completed_jobs:number;failed_jobs:number;evidence:string};improvements:string[]};

export default function App() {
  const [key,setKey] = useState('');
  const [session,setSession] = useState(false);
  const [domain,setDomain] = useState<Domain>('personal');
  const [view,setView] = useState<View>('chat');
  const [message,setMessage] = useState('');
  const [messages,setMessages] = useState<Message[]>([]);
  const [conversationId,setConversationId] = useState<string|null>(null);
  const [busy,setBusy] = useState(false);
  const [skills,setSkills] = useState<Skill[]>([]);
  const [capabilityList,setCapabilityList] = useState<Capability[]>([]);
  const [capabilitySearch,setCapabilitySearch] = useState('');
  const [capabilityOwner,setCapabilityOwner] = useState('all');
  const [usage,setUsage] = useState<Usage|null>(null);
  const [upstreams,setUpstreams] = useState<Upstream[]>([]);
  const [jobs,setJobs] = useState<Job[]>([]);
  const [google,setGoogle] = useState<GoogleStatus|null>(null);
  const [voiceStatus,setVoiceStatus] = useState<VoiceStatus|null>(null);
  const [notice,setNotice] = useState('');
  const [notes,setNotes] = useState<KnowledgeNote[]>([]);
  const [graph,setGraph] = useState<KnowledgeGraph|null>(null);
  const [assessment,setAssessment] = useState<Assessment|null>(null);
  const [noteTitle,setNoteTitle] = useState('');
  const [noteBody,setNoteBody] = useState('');
  const [noteKind,setNoteKind] = useState('note');
  const [noteSource,setNoteSource] = useState('');
  const [selectedNote,setSelectedNote] = useState<string|null>(null);
  const [linkFrom,setLinkFrom] = useState('');
  const [linkTo,setLinkTo] = useState('');
  const noticeTimer = useRef<number|null>(null);
  const feed = useRef<HTMLDivElement|null>(null);

  const toast = useCallback((text:string) => {
    setNotice(text);
    if (noticeTimer.current !== null) window.clearTimeout(noticeTimer.current);
    noticeTimer.current = window.setTimeout(()=>setNotice(''),5000);
  }, []);
  const call = useCallback(async <T,>(path:string, init?: RequestInit):Promise<T> => {
    const resp = await fetch('/api'+path, {...init, headers: {
      'X-Genie-Key':key, ...(init?.body ? {'Content-Type':'application/json'} : {}),
      ...(init?.headers || {})
    }});
    if (!resp.ok) {
      const err = await resp.json().catch(()=>({detail:resp.statusText}));
      throw new Error(err.detail || resp.statusText);
    }
    return resp.json();
  },[key]);

  const refresh = useCallback(async () => {
    if (!session) return;
    try {
      const [s,u,j,g,n,kg,a,cp,us,vs]=await Promise.all([
        call<Skill[]>('/skills'),call<Upstream[]>('/upstreams'),
        call<Job[]>('/jobs'),call<GoogleStatus>('/google/status'),
        call<KnowledgeNote[]>('/knowledge/notes?domain='+domain),
        call<KnowledgeGraph>('/knowledge/graph?domain='+domain),
        call<Assessment>('/assessment?domain='+domain),
        call<{items:Capability[]}>('/capabilities'),
        call<Usage>('/telemetry/summary?domain='+domain),
        call<VoiceStatus>('/voice/status')
      ]);
      setSkills(s);setUpstreams(u);setJobs(j);setGoogle(g);setNotes(n);setGraph(kg);setAssessment(a);setCapabilityList(cp.items);setUsage(us);setVoiceStatus(vs);
    } catch(e) { toast(String(e)); }
  },[call,session,domain,toast]);

  useEffect(()=>{refresh();},[refresh]);
  useEffect(()=>{if(session){const interval=window.setInterval(refresh,30000);return ()=>window.clearInterval(interval);}},[session,refresh]);
  useEffect(()=>{feed.current?.scrollTo(0,feed.current.scrollHeight);},[messages,busy]);
  useEffect(()=>()=>{if(noticeTimer.current !== null)window.clearTimeout(noticeTimer.current);},[]);
  const changeDomain=(next:Domain)=>{setDomain(next);setConversationId(null);setMessages([]);setSelectedNote(null);setLinkFrom('');setLinkTo('');};
  const createNote=async(e:React.FormEvent)=>{
    e.preventDefault();
    try{
      await call('/knowledge/notes',{method:'POST',body:JSON.stringify({domain,title:noteTitle,body:noteBody,kind:noteKind,
        source_url:noteSource.trim()||null})});
      setNoteTitle('');setNoteBody('');setNoteSource('');toast('Saved to '+domain+' knowledge');await refresh();
    } catch(e){toast(String(e));}
  };
  const createLink=async(e:React.FormEvent)=>{
    e.preventDefault();
    if(!linkFrom||!linkTo||linkFrom===linkTo)return;
    try{
      await call('/knowledge/links',{method:'POST',body:JSON.stringify({domain,from_id:linkFrom,to_id:linkTo,relation:'related to'})});
      toast('Knowledge relationship saved');await refresh();
    }catch(e){toast(String(e));}
  };
  const visibleNodes=(graph?.nodes||[]).slice(0,36);
  const nodePositions=new Map<string,{x:number;y:number}>(visibleNodes.map((n,i):[string,{x:number;y:number}]=>[n.id,{x:240+195*Math.cos(i*2*Math.PI/Math.max(1,visibleNodes.length)),
    y:225+185*Math.sin(i*2*Math.PI/Math.max(1,visibleNodes.length))}]));
  const signIn = async (e:React.FormEvent)=>{
    e.preventDefault();
    try {
      await call('/status'); setSession(true);toast('Connected to your Genie');
    }catch(e){toast('Access denied: '+String(e));}
  };
  const send = async(e:React.FormEvent)=>{
    e.preventDefault();const text=message.trim();if(!text||busy)return;
    setMessage('');setBusy(true);setMessages(prev=>[...prev,{role:'user',body:text}]);
    try {
      const result=await call<{answer:string;conversation_id:string;skills_used:string[]}>('/chat',
        {method:'POST',body:JSON.stringify({message:text,domain,conversation_id:conversationId})});
      setConversationId(result.conversation_id);
      setMessages(prev=>[...prev,{role:'assistant',body:result.answer}]);
    }catch(e){setMessages(prev=>[...prev,{role:'assistant',body:'Genie could not answer: '+String(e)}]);}
    finally{setBusy(false);}
  };
  const checkUpstreams = async()=>{
    try{const result=await call<{job_id:string}>('/upstreams/check',{method:'POST'});
      toast('Update check queued: '+result.job_id.slice(0,8));refresh();}
    catch(e){toast(String(e));}
  };
  const discoverUpstreams=async()=>{
    try {const r=await call<{job_id:string}>('/upstreams/discover',{method:'POST'});
      toast('Owner discovery queued: '+r.job_id.slice(0,8));refresh();}
    catch(e){toast(String(e));}
  };
  const connectGoogle = async(service:'gmail'|'calendar')=>{
    try{const result=await call<{url:string}>('/google/start?service='+service);window.location.assign(result.url);}
    catch(e){toast(String(e));}
  };
  const disconnectGoogle = async(service:'gmail'|'calendar')=>{
    if(!window.confirm('Disconnect '+service+' from Genie?')) return;
    try{await call('/google/'+service,{method:'DELETE'});toast(service+' disconnected');refresh();}
    catch(e){toast(String(e));}
  };

  if(!session) return <div className="entry"><form className="entryCard" onSubmit={signIn}>
    <div className="mark">G</div><h1>Genie</h1><p>One assistant. Your everyday life and engineering work.</p>
    <label htmlFor="secret">Genie access key</label>
    <input id="secret" type="password" required value={key} onChange={e=>setKey(e.target.value)}
           placeholder="Paste GENIE_API_TOKEN" autoComplete="off" />
    <button type="submit">Unlock Genie</button>
    <small>Key stays in this tab's memory. This interface is intended for your private localhost or protected network.</small>
    {notice && <p role="alert" className="notice">{notice}</p>}
  </form></div>;

  return <div className="shell">
    <aside className="sidebar"><div className="brand"><div className="mark">G</div><div><strong>Genie</strong><small>Unified Assistant</small></div></div>
      <div className="navGroup" aria-label="Navigation">
        {(['chat','knowledge','skills','capabilities','usage','voice','upstreams','connections'] as View[]).map(item=><button
          key={item} className={'nav '+(view===item?'selected':'')} onClick={()=>setView(item)}>
          <span>{item==='chat'?'◉':item==='knowledge'?'◎':item==='skills'?'◈':item==='upstreams'?'↗':'◉'}</span>
          {item==='upstreams'?'Upstream updates':item.charAt(0).toUpperCase()+item.slice(1)}</button>)}
      </div>
      <div className="sidebarBottom"><div className="online"><i/> Local-first · Private</div>
        <button className="nav" onClick={()=>{setSession(false);setKey('');setMessages([]);setConversationId(null);}}>Lock session</button>
      </div>
    </aside>
    <main className="main">
      <header className="topbar"><div><span className="eyebrow">YOUR WORKSPACE</span><h2>{view==='chat'?'Ask Genie':view==='knowledge'?'Knowledge & Audit':view==='skills'?'Native Skills':view==='capabilities'?'Capability Registry':view==='usage'?'Model Usage':view==='voice'?'Voice Companion':view==='upstreams'?'Tracked Open Source':'Connections'}</h2></div>
        <span className="pill">One deployment</span></header>
      {view==='chat' && <div className="chatLayout">
        <div className="domainControl" role="group" aria-label="Assistant domain">
          <button className={domain==='personal'?'active':''} onClick={()=>changeDomain('personal')}>✦ Personal</button>
          <button className={domain==='devops'?'active':''} onClick={()=>changeDomain('devops')}>⌘ DevOps</button>
          <button className="newChat" onClick={()=>{setConversationId(null);setMessages([])}}>+ New conversation</button>
        </div>
        <div className="feed" ref={feed} aria-live="polite">
          {messages.length===0 && <div className="empty"><span className="orb">G</span>
            <h3>What can I do for you?</h3><p>{domain==='devops'
              ? 'Investigate Spark failures, improve CI pipelines, review React dashboards and plan safe remediations.'
              : 'Plan your day, research topics, draft prompts and connect Gmail or Calendar when you’re ready.'}</p>
            <div className="chips">{(domain==='devops'?['Investigate a failing Spark pod','Design a GitLab CI pipeline']:
              ['Help me plan tomorrow','How do I connect Gmail?']).map(x=><button key={x} onClick={()=>setMessage(x)}>{x}</button>)}</div>
          </div>}
          {messages.map((m,i)=><div key={i} className={'bubble '+m.role}><span className="speaker">{m.role==='user'?'YOU':'Genie'}</span><div>{m.body}</div></div>)}
          {busy && <div className="thinking">Genie is processing…</div>}
        </div>
        <form className="composer" onSubmit={send}><input aria-label="Message" value={message} onChange={e=>setMessage(e.target.value)}
          placeholder={domain==='devops'?'Ask about infrastructure, coding, incidents…':'Ask anything about your day…'} disabled={busy}/>
          <button disabled={busy||!message.trim()} type="submit">Send ↗</button></form>
        <p className="disclaimer">Infrastructure changes, external messages, and deletions require explicit approval. No actions are simulated as completed.</p>
      </div>}
      {view==='knowledge' && <section className="content">
        <div className="toolbar"><p className="lede">Local context and evidence-based reliability checks. Nothing is sent to a public knowledge service.</p>
          <div className="domainControl smallDomain" role="group" aria-label="Knowledge workspace">
            <button className={domain==='personal'?'active':''} onClick={()=>changeDomain('personal')}>Personal</button>
            <button className={domain==='devops'?'active':''} onClick={()=>changeDomain('devops')}>DevOps</button>
          </div></div>
        {assessment && <div className="auditMetrics">
          <div><strong>{assessment.knowledge.note_count}</strong><small>Saved notes</small></div>
          <div><strong>{assessment.knowledge.link_count}</strong><small>Knowledge links</small></div>
          <div><strong>{assessment.capabilities.guidance_skill_count}</strong><small>Guidance skills</small></div>
          <div><strong>{assessment.cadence.completed_jobs}</strong><small>Completed worker jobs</small></div>
        </div>}
        <p className="subtle">These counts are evidence of stored data and recorded jobs—not proof that integrations or agents work end to end.</p>
        {assessment && <div className="dataCard"><strong>Genie capability audit</strong><p>Context: {assessment.knowledge.evidence} · Connections: {assessment.connections.evidence} · Agent capabilities: {assessment.capabilities.evidence} · Cadence: {assessment.cadence.evidence}</p>
          {assessment.improvements.filter(Boolean).map((x,i)=><p className="auditImprovement" key={i}>Next: {x}</p>)}</div>}
        <div className="knowledgeColumns">
          <div><h3>Add knowledge</h3><form className="knowledgeForm" onSubmit={createNote}>
            <label>Title<input value={noteTitle} onChange={e=>setNoteTitle(e.target.value)} maxLength={150} required /></label>
            <label>Type<select value={noteKind} onChange={e=>setNoteKind(e.target.value)}><option value="note">Note</option><option value="decision">Decision</option><option value="project">Project</option><option value="source">Source</option></select></label>
            <label>Details<textarea value={noteBody} onChange={e=>setNoteBody(e.target.value)} maxLength={12000} rows={5} required/></label>
            <label>Source URL (optional)<input value={noteSource} onChange={e=>setNoteSource(e.target.value)} placeholder="https://…"/></label>
            <button type="submit" disabled={!noteTitle.trim()||!noteBody.trim()}>Save to {domain}</button>
          </form></div>
          <div><h3>Knowledge map</h3><div className="graphFrame">
            {visibleNodes.length===0 ? <div className="graphEmpty">Add your first note to start a knowledge map.</div> :
              <svg viewBox="0 0 480 450" role="img" aria-label="Interactive two-dimensional knowledge relationships">
                {graph?.links.map(e=>{const a=nodePositions.get(e.from_id),b=nodePositions.get(e.to_id);
                  return a&&b?<line key={e.id} x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke="#4b8d88" strokeWidth="2"/>:null;})}
                {visibleNodes.map(n=>{const pos=nodePositions.get(n.id)!;return <g key={n.id} onClick={()=>setSelectedNote(n.id)}
                  tabIndex={0} role="button" aria-label={'Select '+n.title} onKeyDown={e=>{if(e.key==='Enter')setSelectedNote(n.id);}} style={{cursor:'pointer'}}>
                    <circle cx={pos.x} cy={pos.y} r={selectedNote===n.id?27:22} fill={n.kind==='decision'?'#6c7ec1':n.kind==='project'?'#439a7f':'#246e87'} stroke="#b0e7de" strokeWidth="1.5" />
                    <text x={pos.x} y={pos.y+4} textAnchor="middle" fontSize="11" fill="#fff">{n.title.slice(0,9)}</text>
                  </g>})}
              </svg>}
          </div><p className="subtle">2D Genie explorer; the upstream AIS-OS 3D renderer has not been installed. Graph displays up to 36 recent notes.</p></div>
        </div>
        {notes.length>1 && <form className="knowledgeForm knowledgeLinks" onSubmit={createLink}><strong>Link related notes</strong>
          <select value={linkFrom} onChange={e=>setLinkFrom(e.target.value)} required><option value="">From…</option>{notes.map(n=><option key={n.id} value={n.id}>{n.title}</option>)}</select>
          <select value={linkTo} onChange={e=>setLinkTo(e.target.value)} required><option value="">To…</option>{notes.map(n=><option key={n.id} value={n.id}>{n.title}</option>)}</select>
          <button type="submit" disabled={!linkFrom||!linkTo||linkFrom===linkTo}>Save relationship</button></form>}
        <h3>Saved knowledge</h3><div className="cards">{notes.map(n=><article key={n.id} className="dataCard">
          <div className="cardTop"><strong>{n.title}</strong><span className="tinyTag">{n.kind}</span></div>
          <p>{selectedNote===n.id?n.body:n.body.slice(0,180)}</p>
          {n.source_url&&<a href={n.source_url} rel="noreferrer" target="_blank">Source</a>}
          <p><button onClick={()=>setSelectedNote(selectedNote===n.id?null:n.id)}>{selectedNote===n.id?'Show less':'Read note'}</button></p>
        </article>)}</div></section>}
      {view==='skills' && <section className="content"><p className="lede">These skills are active in the Genie runtime. Community workflows are integrated as reviewed Genie-native adapters; source provenance is shown when available.</p>
        <p className="subtle">{skills.length} active skills. Invoke one directly with /skill &lt;id&gt; followed by your request.</p><div className="cards">{skills.filter(s=>!s.id.startsWith('ext-')).map(s=><article key={s.id} className="dataCard"><div className="cardTop"><strong>{s.id}</strong><span className="tinyTag">{s.domain}</span></div><p>{s.description}</p><small>{s.ready?'Installed · '+(s.runtime||'native')+(s.origin&&s.origin!=='genie'?' · '+s.origin:''):'Not configured'}</small></article>)}</div></section>}
      {view==='capabilities' && <section className="content">
        <p className="lede">{capabilityList.length} curated upstream source families back the installed Genie-native adapters. Standalone runtimes such as browsers, renderers, payment services or external applications remain separate dependencies when a task needs them.</p>
        <div className="capabilityControls">
          <input aria-label="Search capabilities" value={capabilitySearch} onChange={e=>setCapabilitySearch(e.target.value)} placeholder="Filter names or categories…" />
          <select aria-label="Filter owner" value={capabilityOwner} onChange={e=>setCapabilityOwner(e.target.value)}>
            <option value="all">All sources</option><option value="nateherkai">Nate Herk</option><option value="Jakeschincariol">Jake Schincariol</option><option value="remotion-dev">Remotion</option><option value="tashfeenahmed">FreeLLMAPI</option><option value="thiruking">Open Ultron</option>
          </select>
        </div>
        <p className="subtle">Use the Skills view or invoke <code>/skill &lt;skill-id&gt;</code> directly. Capability entries here show provenance and integration boundaries.</p>
        <div className="cards">{capabilityList.filter(c=>(capabilityOwner==='all'||c.owner===capabilityOwner) &&
          [c.name,c.category,c.id,c.risk].join(' ').toLowerCase().includes(capabilitySearch.toLowerCase())).map(c=><article className="dataCard" key={c.id}>
          <div className="cardTop"><strong>{c.name}</strong><span className="tinyTag">{c.category.replaceAll('_',' ')}</span></div>
          <p>Source: {c.owner} {c.fork?'· Fork':''}<br/>License: {c.license} ({c.license_verification})</p>
          <p>Policy: <strong>{c.execution_policy}</strong><br/>Genie adapter: installed · Separate upstream runtime: task-dependent</p>
          <a href={c.repo} target="_blank" rel="noreferrer">Repository</a>
          <p><button onClick={()=>{setView('chat');setMessage('Show me the installed Genie skills sourced from '+c.repo+' and help me choose one');}}>Ask Genie about this</button></p>
        </article>)}</div>
      </section>}
      {view==='usage' && <section className="content">
        <p className="lede">Only provider-reported token usage is counted. No prompt bodies or estimated prices are stored.</p>
        <div className="auditMetrics"><div><strong>{usage?.verified_events ?? 0}</strong><small>Verified model responses · {domain}</small></div></div>
        <div className="tableScroll"><table><thead><tr><th>Model</th><th>Calls</th><th>Input tokens</th><th>Output tokens</th><th>Mean latency (ms)</th></tr></thead><tbody>
          {(usage?.providers||[]).map((u,i)=><tr key={i}><td>{u.provider} / {u.model}</td><td>{u.calls}</td><td>{u.input_tokens}</td><td>{u.output_tokens}</td><td>{u.avg_latency_ms??'—'}</td></tr>)}
        </tbody></table></div><p className="subtle">{usage?.note}</p>
      </section>}
      {view==='voice' && <section className="content">
        <p className="lede">The microphone runtime stays on your Windows host. Audio is transcribed locally; only redacted text is sent to the authenticated Genie API.</p>
        <div className="cards">
          <article className="dataCard"><div className="cardTop"><strong>Windows voice companion</strong><span className="tinyTag">{voiceStatus?.connected?'Connected':'Offline'}</span></div>
            <p>Wake word: <strong>{voiceStatus?.wake_word||'genie'}</strong><br/>STT: {voiceStatus?.stt_model||'tiny.en'}<br/>Echo tail: {voiceStatus?.echo_tail_seconds??0.8}s</p>
            <p>{voiceStatus?.privacy||'Local microphone/STT with transcript redaction.'}</p>
            <small>{voiceStatus?.connected?`Last heartbeat ${voiceStatus.last_seen_seconds_ago ?? 0}s ago`:'Run the host companion to establish a heartbeat.'}</small>
          </article>
          <article className="dataCard"><strong>Install / start</strong>
            <p><code>powershell -ExecutionPolicy Bypass -File .\scripts\setup_voice_windows.ps1 -FixMicLevel -WarmModel</code></p>
            <p><code>.\.venv-voice\Scripts\python.exe .\desktop_voice\genie_voice.py</code></p>
            <small>Desktop mutations are deliberately disabled in v0.6.0; voice uses the existing Genie approval/security boundary.</small>
          </article>
        </div>
      </section>}
      {view==='upstreams' && <section className="content"><div className="toolbar"><p className="lede">{upstreams.length} projects tracked. Review before importing any changes.</p><div className="toolbarButtons"><button onClick={checkUpstreams}>Check new commits</button><button onClick={discoverUpstreams}>Discover new projects</button></div></div>
        <div className="tableScroll"><table><thead><tr><th>Repository</th><th>Usage decision</th><th>License</th><th>Update status</th></tr></thead><tbody>
          {upstreams.map(s=><tr key={s.id}><td><a href={s.repo} target="_blank" rel="noreferrer">{s.id}</a></td><td>{s.decision}</td><td>{s.license}</td><td>{s.seen_sha?(s.accepted_sha===s.seen_sha?'Current':'Review available'):'Not checked'}</td></tr>)}
        </tbody></table></div><h3>Background jobs</h3>{jobs.length===0?<p className="muted">No jobs yet</p>:
         jobs.slice(0,8).map(j=><div className="job" key={j.id}><code>{j.category}</code><span>{j.status}</span>
           {j.category==='owner_discovery'&&j.status==='completed'&&<details><summary>Discovery details</summary><pre>{j.result}</pre></details>}
         </div>)}</section>}
      {view==='connections' && <section className="content"><p className="lede">Integrations use your own Google OAuth credentials. Both start with read-only permissions.</p>
        <div className="cards">{(['gmail','calendar'] as const).map(service=><article key={service} className="dataCard"><div className="cardTop"><strong>{service==='gmail'?'Gmail':'Google Calendar'}</strong><span className="tinyTag">Read only</span></div>
          <p>{service==='gmail'?'Read message headers and recent email summaries. No sending or deleting.':'See your upcoming events. No changes or invitations.'}</p>
          <p className="muted">{google?.[service]||'Unknown'}</p>
          {google?.[service].startsWith('connected')?<button onClick={()=>disconnectGoogle(service)}>Disconnect</button>:
          <button disabled={!google?.configured} onClick={()=>connectGoogle(service)}>Connect securely</button>}
        </article>)}</div>
        {!google?.configured&&<p className="subtle">Configure GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, and an encryption key in your Docker .env before connecting.</p>}
        <p className="subtle">GitHub watch: add GITHUB_TOKEN to raise update-check limits. External write operations stay disabled.</p>
      </section>}
    </main>
    {notice&&<div className="toast" role="status">{notice}<button onClick={()=>setNotice('')} aria-label="Dismiss">×</button></div>}
  </div>;
}
