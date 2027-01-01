import { useEffect, useMemo, useRef, useState, type FormEvent } from 'react';
import { Activity, AlertCircle, BarChart3, CheckCircle2, ChevronRight, FileImage, FlaskConical, History, Home, Info, LogOut, Menu, Microscope, Printer, Settings, ShieldCheck, Sun, Moon, UploadCloud, User, Users, X } from 'lucide-react';
import { api, type HistoryBatch, type Prediction } from './api';

type Auth = { configured: boolean; registration_enabled?: boolean; authenticated: boolean; username?: string | null; role: string | null };
type Account = { username: string; role: string; active: boolean; created_at: string };
type Page = 'landing' | 'auth' | 'dashboard' | 'upload' | 'processing' | 'result' | 'history' | 'methodology' | 'performance' | 'team' | 'about' | 'account' | 'users';
const grades = ['KL0', 'KL1', 'KL2', 'KL3', 'KL4'];
const matrix = [[499,111,29,0,0],[111,124,60,1,0],[39,90,304,14,0],[0,5,34,178,6],[0,0,0,14,37]];
const methodologySteps = [
  { n: '01', title: 'Knee X-ray input', body: 'Kaggle knee osteoarthritis radiographs are organized into five ordered Kellgren-Lawrence grades, KL0 to KL4.' },
  { n: '02', title: 'Preprocessing', body: 'The pipeline reads grayscale, corrects flagged inversions, clips intensity at the 1st and 99th percentiles, applies CLAHE, then resizes to 224 x 224.' },
  { n: '03', title: 'Model inference', body: 'A ConvNeXt-Tiny backbone with a soft ordinal objective produces five grade probabilities.' },
  { n: '04', title: 'Grade estimate', body: 'The highest class probability is reported as the model-estimated KL grade.' },
  { n: '05', title: 'Grad-CAM', body: 'A class-activation map is generated for the predicted class to visualize influential image regions.' },
  { n: '06', title: 'Evaluation', body: 'The selected run is reported with accuracy, macro F1, QWK, MAE, and a held-out confusion matrix.' },
];
const teamMembers = [
  { name: 'Fateha Binta Sharraf Tamanna', initials: 'FT', portrait: `${import.meta.env.BASE_URL}team/tamanna.png`, email: 'tamannaaktero228@gmail.com', lead: true },
  { name: 'Esrat Jahan Rimi', initials: 'ER', portrait: `${import.meta.env.BASE_URL}team/rimi.png`, email: 'eisratjahanrimi@gmail.com' },
  { name: 'Mst. Taslima Khatun', initials: 'TK', portrait: `${import.meta.env.BASE_URL}team/taslima.png`, email: 'taslima99250@gmail.com' },
  { name: 'Nure Jannat Sawda', initials: 'NS', portrait: `${import.meta.env.BASE_URL}team/sawda.png`, email: 'nuresabaislam@gmail.com' },
];
const nav = [
  { id: 'dashboard' as Page, title: 'Dashboard', icon: Home },
  { id: 'upload' as Page, title: 'Analyze X-ray', icon: UploadCloud },
  { id: 'history' as Page, title: 'Analysis history', icon: History },
  { id: 'methodology' as Page, title: 'Methodology', icon: FlaskConical },
  { id: 'performance' as Page, title: 'Model performance', icon: BarChart3 },
  { id: 'team' as Page, title: 'Research team', icon: Users },
  { id: 'about' as Page, title: 'About / Research', icon: Info },
];

function MethodologyContent() {
  return <><div className="page-intro"><span className="eyebrow">THESIS METHODOLOGY</span><h2>Research methodology</h2><p>End-to-end knee osteoarthritis grading and explainability workflow used for each uploaded X-ray.</p></div><section className="methodology-grid">{methodologySteps.map(step=><article className="methodology-card" key={step.n}><span className="method-number">{step.n}</span><h3>{step.title}</h3><p>{step.body}</p></article>)}</section><section className="method-notes"><article className="surface-card"><span className="eyebrow">DATA & TASK</span><h3>Five ordered KL classes</h3><p>The project uses labeled knee radiographs and evaluates KL0-KL4 as an ordinal classification task. Training, validation, and held-out test results are reported separately.</p></article><article className="surface-card"><span className="eyebrow">INTERPRETATION</span><h3>Model assistance, not diagnosis</h3><p>Grad-CAM is a visual explanation of model response. It does not identify a clinical lesion or replace a qualified professional's review.</p></article></section></>;
}

function TeamContent() {
  return <><div className="page-intro"><span className="eyebrow">ACADEMIC THESIS PROJECT</span><h2>Research team & academic supervision</h2><p>Knee osteoarthritis grading from X-ray images | City University, Dhaka, Bangladesh.</p></div><section className="institution-card"><div className="university-lockup"><img className="university-logo" src={`${import.meta.env.BASE_URL}city-university-logo.png`} alt="City University logo"/><div><b>City University</b><small>Dhaka, Bangladesh</small></div></div><div className="institution-detail"><b>Department of Computer Science and Engineering (CSE)</b><span>Research title: Knee Osteoarthritis Grading from X-ray Images</span><span>Academic thesis and research prototype</span></div></section><section className="team-section"><div className="section-heading"><span className="eyebrow">ACADEMIC SUPERVISION</span><h3>Supervisors</h3></div><div className="advisor-grid"><article className="person-card advisor-card"><img className="advisor-photo" src={`${import.meta.env.BASE_URL}team/showrov-hossen.png`} alt="Md. Showrov Hossen"/><div className="advisor-copy"><span className="role-pill">Supervisor</span><h4>Md. Showrov Hossen</h4><p>Designation: Lecturer</p><p>City University | Department of CSE</p></div></article><article className="person-card advisor-card"><img className="advisor-photo" src={`${import.meta.env.BASE_URL}team/al-amin-mridha.png`} alt="Md. Al Amin Mridha"/><div className="advisor-copy"><span className="role-pill">Co-supervisor</span><h4>Md. Al Amin Mridha</h4><p>Designation: Lecturer</p><p>City University | Department of CSE</p></div></article></div></section><section className="team-section"><div className="section-heading"><span className="eyebrow">TEAM OVERVIEW</span><h3>Research team members</h3><p>Student members shown in the requested order.</p></div><div className="team-grid">{teamMembers.map((member,index)=><article className="person-card member-card" key={member.name}><span className="member-avatar">{member.portrait?<img src={member.portrait} alt={member.name}/>:member.initials}</span><span className="member-order">MEMBER {index+1}</span>{member.lead&&<span className="team-lead-pill">Team Lead</span>}<h4>{member.name}</h4><p>Research Team Member | Department of CSE</p><dl className="member-contact"><div><dt>Email</dt><dd><a href={`mailto:${member.email}`}>{member.email}</a></dd></div></dl></article>)}</div></section><p className="team-note">City University | Department of Computer Science and Engineering (CSE)</p></>;
}

export default function App() {
  const publicShowcase = import.meta.env.VITE_PUBLIC_SHOWCASE === 'true';
  const workspaceUrl = import.meta.env.VITE_WORKSPACE_URL?.trim();
  const [auth, setAuth] = useState<Auth | null>(null);
  const [theme, setTheme] = useState<'dark' | 'light'>(() => localStorage.getItem('koa-theme') === 'light' ? 'light' : 'dark');
  const [page, setPage] = useState<Page>('landing');
  const [menuOpen, setMenuOpen] = useState(false);
  const [username, setUsername] = useState('researcher');
  const [password, setPassword] = useState('');
  const [authMode, setAuthMode] = useState<'login' | 'register'>('login');
  const [newPassword, setNewPassword] = useState('');
  const [currentPassword, setCurrentPassword] = useState('');
  const [adminUsername, setAdminUsername] = useState('');
  const [adminPassword, setAdminPassword] = useState('');
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const [progress, setProgress] = useState(0);
  const [ready, setReady] = useState<boolean | null>(null);
  const [files, setFiles] = useState<File[]>([]);
  const [fileMessage, setFileMessage] = useState('');
  const [dragging, setDragging] = useState(false);
  const [results, setResults] = useState<Array<{ name: string; result: Prediction }>>([]);
  const [history, setHistory] = useState<HistoryBatch[]>([]);
  const [summary, setSummary] = useState<{ prediction_count: number; grade_counts: Record<string, number> } | null>(null);
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [historyMessage, setHistoryMessage] = useState('');
  const input = useRef<HTMLInputElement>(null);
  const previews = useMemo(() => files.map(file => ({ file, url: URL.createObjectURL(file) })), [files]);
  useEffect(() => () => previews.forEach(item => URL.revokeObjectURL(item.url)), [previews]);
  useEffect(() => { document.documentElement.dataset.theme = theme; localStorage.setItem('koa-theme', theme); }, [theme]);
  const themeButton = <button className="theme-toggle" type="button" aria-label={theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'} title={theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'} onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}>{theme === 'dark' ? <Sun size={20}/> : <Moon size={20}/>}</button>;

  useEffect(() => {
    if (import.meta.env.VITE_PUBLIC_SHOWCASE === 'true') {
      setAuth({ configured: false, registration_enabled: false, authenticated: false, role: null });
      setPage('landing');
      return;
    }
    api<Auth>('/auth/status').then(value => { setAuth(value); setPage(value.authenticated ? 'dashboard' : 'landing'); })
      .catch(() => setMessage('The local API is unavailable.'));
  }, []);
  useEffect(() => {
    if (!auth?.authenticated) return;
    api<{ status: string }>('/readyz').then(value => setReady(value.status === 'ready')).catch(() => setReady(false));
    void refreshHistory();
    if (auth.role === 'admin') void refreshAccounts();
  }, [auth?.authenticated, auth?.role]);

  async function refreshHistory() {
    try {
      const [records, totals] = await Promise.all([api<{ items: HistoryBatch[] }>('/history?limit=100'), api<{ prediction_count: number; grade_counts: Record<string, number> }>('/history/summary')]);
      setHistory(records.items); setSummary(totals); setHistoryMessage('');
    }
    catch { setHistoryMessage('Could not load local history.'); }
  }
  async function refreshAccounts() {
    try { setAccounts((await api<{ items: Account[] }>('/admin/users')).items); }
    catch { setHistoryMessage('Could not load user management.'); }
  }
  function go(next: Page) { setPage(next); setMenuOpen(false); setMessage(''); }

  function addFiles(incoming: File[]) {
    const accepted: File[] = [];
    const errors: string[] = [];
    for (const file of incoming) {
      if (!['image/jpeg','image/png'].includes(file.type)) errors.push(file.name + ': choose a JPG or PNG image.');
      else if (file.size > 20 * 1024 * 1024) errors.push(file.name + ': the maximum size is 20 MB.');
      else accepted.push(file);
    }
    const merged = [...files, ...accepted.filter(file => !files.some(old => old.name === file.name && old.size === file.size && old.lastModified === file.lastModified))];
    if (merged.length > 10) errors.push('You can analyze up to 10 images at a time.');
    setFiles(merged.slice(0,10)); setFileMessage(errors.join(' '));
  }
  async function signIn(event: FormEvent) {
    event.preventDefault(); setBusy(true); setMessage('');
    try {
      const result = await api<{ username: string; role: string }>(authMode === 'register' ? '/register' : '/login', {
        method: 'POST', body: JSON.stringify({ username, password }),
      });
      setPassword('');
      setAuth({ configured: true, registration_enabled: auth?.registration_enabled, authenticated: true, role: result.role, username: result.username });
      setPage('dashboard');
    } catch (error) { setMessage(error instanceof Error ? error.message : 'Sign in failed.'); }
    finally { setBusy(false); }
  }
  async function signOut() {
    await api('/logout',{method:'POST'}).catch(()=>undefined);
    setAuth({ configured: auth?.configured ?? false, registration_enabled: auth?.registration_enabled, authenticated: false, username: null, role: null });
    setFiles([]); setResults([]); setPage('landing');
  }
  async function changePassword(event: FormEvent) {
    event.preventDefault(); setBusy(true); setMessage('');
    try {
      await api('/account/password',{method:'POST',body:JSON.stringify({current_password:currentPassword,new_password:newPassword})});
      setCurrentPassword(''); setNewPassword(''); setMessage('Password updated.');
    } catch (error) { setMessage(error instanceof Error ? error.message : 'Could not update password.'); }
    finally { setBusy(false); }
  }
  async function analyze() {
    if (!files.length) return;
    setBusy(true); setProgress(0); setResults([]); setPage('processing');
    const found: Array<{name:string;result:Prediction}> = [];
    for (const [index,file] of files.entries()) {
      let batchId: string | undefined;
      try {
        const batch = await api<{batch_id:string}>('/analysis-batches',{method:'POST',body:JSON.stringify({expected_count:1})});
        batchId = batch.batch_id;
        const form = new FormData(); form.append('image',file); form.append('batch_id',batch.batch_id); form.append('item_index','1');
        const prediction = await api<Prediction>('/predict',{method:'POST',body:form});
        await api('/analysis-batches/' + batch.batch_id + '/complete',{method:'POST',body:JSON.stringify({failure_count:0})});
        found.push({name:file.name,result:prediction});
      } catch (error) {
        if (batchId) await api('/analysis-batches/' + batchId + '/complete',{method:'POST',body:JSON.stringify({failure_count:1})}).catch(()=>undefined);
        setMessage((index+1) + '/' + files.length + ': ' + (error instanceof Error ? error.message : 'Analysis failed.'));
      }
      setProgress(Math.round((index+1)/files.length*100));
    }
    setResults(found); setBusy(false);
    setMessage('Analysis finished: ' + found.length + ' succeeded, ' + (files.length-found.length) + ' failed.');
    await refreshHistory(); setPage(found.length ? 'result' : 'upload');
  }
  async function deleteBatch(id: string) {
    if (!window.confirm('Delete this saved analysis summary?')) return;
    try { await api('/history/' + id,{method:'DELETE'}); await refreshHistory(); }
    catch { setHistoryMessage('Could not delete this history entry.'); }
  }
  async function createAccount(event: FormEvent) {
    event.preventDefault(); setBusy(true);
    try {
      await api('/admin/users',{method:'POST',body:JSON.stringify({username:adminUsername,password:adminPassword})});
      setAdminUsername(''); setAdminPassword(''); await refreshAccounts();
      setHistoryMessage('Researcher account created. Share its initial password securely.');
    } catch (error) { setHistoryMessage(error instanceof Error ? error.message : 'Could not create this account.'); }
    finally { setBusy(false); }
  }
  async function setAccountActive(account: Account) {
    try { await api('/admin/users/' + encodeURIComponent(account.username),{method:'PATCH',body:JSON.stringify({active:!account.active})}); await refreshAccounts(); }
    catch { setHistoryMessage('Could not update this account.'); }
  }
  const predictions = history.flatMap(item=>item.predictions);
  const total = summary?.prediction_count ?? history.reduce((sum,item)=>sum+item.succeeded,0);
  const normal = summary?.grade_counts['0'] ?? predictions.filter(item=>item.predicted_grade===0).length;
  const oa = summary ? ['2','3','4'].reduce((sum,key)=>sum+(summary.grade_counts[key]||0),0) : predictions.filter(item=>item.predicted_grade>=2).length;
  const pageTitle = ({dashboard:'Dashboard',upload:'Analyze X-ray',processing:'Processing image',result:'Analysis result',history:'Analysis history',methodology:'Research methodology',performance:'Model performance',team:'Research team',about:'About / Research',account:'Account settings',users:'User management'} as Partial<Record<Page,string>>)[page] || 'Welcome';
  if (!auth) return <main className="app-loading" aria-live="polite">{message || 'Loading Knee OA Research workspace...'}</main>;


  if (!auth.authenticated) return (
    <div className="public-shell">
      <header className="public-nav" aria-label="Knee OA research project"><a className="public-brand" href="#home"><span className="brand-symbol"><Activity/></span><span>Knee OA <b>Research</b></span></a>{themeButton}<button className="public-menu-toggle" aria-label="Toggle public navigation" onClick={()=>setMenuOpen(!menuOpen)}>{menuOpen?<X size={20}/>:<Menu size={20}/>}</button><nav className={menuOpen?'public-links public-links-open':'public-links'} aria-label="Public navigation"><a href="#features">Features</a><a href="#methodology">Methodology</a><a href="#performance">Performance</a><a href="#team">Team</a><a href="#disclaimer">Disclaimer</a><button className="button button-primary" onClick={()=>{setAuthMode('login');go('auth');}}>Get started <ChevronRight size={16}/></button></nav></header>
      {page==='auth' ? <><main className="auth-wrap"><button className="back-link" onClick={()=>go('landing')}>← Back to project overview</button><section className="auth-card"><span className="auth-icon"><Activity/></span><span className="eyebrow">SECURE RESEARCH WORKSPACE</span><h1>{publicShowcase?(workspaceUrl?'Open the hosted workspace':'Workspace sign-in unavailable here'):authMode==='login'?'Welcome back':'Create your account'}</h1><p>{publicShowcase?(workspaceUrl?'Sign in and analysis are available in the hosted research workspace.':'This GitHub Pages site is a static project showcase. Sign-in and X-ray analysis require the hosted full-stack app.'):'Sign in to continue your knee X-ray research workflow.'}</p>
        {publicShowcase ? <><div className="inline-notice"><Info size={18}/>{workspaceUrl?'The hosted workspace uses the project’s existing account and sign-in flow.':'The workspace link will appear here after the hosted app URL is configured.'}</div>{workspaceUrl?<a className="button button-primary full-width" href={workspaceUrl}>Open research workspace <ChevronRight size={16}/></a>:<a className="button button-primary full-width" href="https://github.com/fatehabintasharraftamanna/KOA-Project#installation-and-execution">View local setup instructions <ChevronRight size={16}/></a>}</> : !auth.configured&&<div className="inline-notice warning"><AlertCircle size={18}/>Authentication is not configured. Set the local account in <code>.env</code>.</div>}
        {!publicShowcase&&<form className="form-stack" onSubmit={signIn}><label>Username<input autoComplete="username" minLength={authMode==='register'?3:1} maxLength={32} value={username} onChange={event=>setUsername(event.target.value)} required/></label><label>Password<input autoComplete={authMode==='register'?'new-password':'current-password'} minLength={authMode==='register'?8:1} type="password" value={password} onChange={event=>setPassword(event.target.value)} required/></label>{authMode==='register'&&<p className="form-hint">Use 3 to 32 letters, numbers, dots, underscores, or hyphens for your username. Passwords need at least 8 characters.</p>}<button className="button button-primary full-width" disabled={busy||!auth.configured}>{busy?'Please wait...':authMode==='register'?'Create account':'Sign in'}</button>{message&&<p className="form-error" role="alert">{message}</p>}</form>}
        {!publicShowcase&&auth.registration_enabled&&<p className="auth-switch">{authMode==='login'?'New to the project?':'Already have an account?'} <button className="link-button" onClick={()=>{setMessage('');setAuthMode(authMode==='login'?'register':'login');}}>{authMode==='login'?'Create a researcher account':'Sign in'}</button></p>}
      </section></main><footer className="auth-university-footer"><b>City University</b><span>Department of Computer Science and Engineering | Dhaka, Bangladesh</span><small>Academic research prototype | Not for clinical use</small></footer></> : <><main id="home" className="landing-content"><section className="landing-hero"><div className="landing-copy"><span className="eyebrow"><i className="pulse-dot"/>RESEARCH SUPPORT TOOL</span><h1>Understand knee X-rays with <em>clear AI research insights.</em></h1><p>Explore model-assisted KL grading, class probabilities, and visual explanations in one simple workspace.</p><div className="landing-actions"><button className="button button-primary button-large" onClick={()=>{setAuthMode('login');go('auth');}}>Get started <ChevronRight size={18}/></button><a className="button button-secondary button-large" href="#research">Learn about the research</a></div><div className="landing-trust"><span><ShieldCheck size={17}/>Private account history</span><span><Activity size={17}/>Local model processing</span></div></div><div className="landing-art" aria-hidden="true"><div className="art-ring ring-a"/><div className="art-ring ring-b"/><div className="art-knee"><Activity size={76}/><span className="art-knee-core"/></div><div className="art-badge badge-a"><span/>Five-grade KL classification</div><div className="art-badge badge-b"><Microscope size={18}/>Explainable model output</div></div></section>
        <section id="features" className="feature-section"><div className="section-intro"><span className="eyebrow">A FOCUSED RESEARCH WORKFLOW</span><h2>From image upload to reviewable results</h2><p>Each step is clear, traceable, and easy to revisit.</p></div><div className="feature-grid">{[{icon:UploadCloud,title:'Guided X-ray upload',body:'Preview JPG or PNG images before analysis.'},{icon:BarChart3,title:'Five-grade probabilities',body:'Review model scores for KL grades 0 through 4.'},{icon:Activity,title:'Grad-CAM explanation',body:'Compare the input image with the model attention view.'},{icon:History,title:'Private history',body:'Return to your saved analysis summaries.'}].map(({icon:Icon,title,body})=><article className="feature-card" key={title}><span><Icon size={20}/></span><h3>{title}</h3><p>{body}</p></article>)}</div></section>
        <section id="methodology" className="public-section"><span className="eyebrow">THESIS METHODOLOGY</span><h2>Research methodology</h2><p className="public-section-lead">A transparent workflow for five-grade knee osteoarthritis analysis.</p><div className="methodology-grid">{methodologySteps.map(step=><article className="methodology-card" key={step.n}><span className="method-number">{step.n}</span><h3>{step.title}</h3><p>{step.body}</p></article>)}</div><a className="section-link" href="#team">See research team <ChevronRight size={15}/></a></section>
        <section id="performance" className="public-section public-performance"><span className="eyebrow">HELD-OUT RESEARCH EVALUATION</span><h2>Model performance</h2><p className="public-section-lead">Selected ConvNeXt-Tiny run | Soft ordinal loss | Seed 42 | Test set n = 1,656.</p><div className="public-metric-grid"><article><small>Accuracy</small><b>68.96%</b></article><article><small>Macro F1</small><b>69.64%</b></article><article><small>QWK</small><b>0.839</b></article><article><small>MAE</small><b>0.355</b></article></div><div className="table-scroll public-confusion"><table className="confusion-table"><caption className="sr-only">Held-out test confusion matrix for KL grades zero to four</caption><thead><tr><th>True / predicted</th>{grades.map(g=><th key={g}>{g}</th>)}</tr></thead><tbody>{matrix.map((row,i)=><tr key={grades[i]}><th>{grades[i]}</th>{row.map((value,j)=><td className={i===j?'matrix-diagonal':''} key={j}>{value}</td>)}</tr>)}</tbody></table></div><p className="metric-warning">These are experimental test-set results. They do not establish clinical performance or generalization to other populations.</p></section>
        <section id="team" className="public-section public-team"><span className="eyebrow">CITY UNIVERSITY | CSE</span><h2>Research team & academic supervision</h2><p className="public-section-lead">Knee Osteoarthritis Grading from X-ray Images ? Dhaka, Bangladesh.</p><div className="public-advisors"><article><img className="public-advisor-photo" src={`${import.meta.env.BASE_URL}team/showrov-hossen.png`} alt="Md. Showrov Hossen"/><div><small>SUPERVISOR</small><b>Md. Showrov Hossen</b><span>Lecturer | City University</span><span>Department of CSE</span></div></article><article><img className="public-advisor-photo" src={`${import.meta.env.BASE_URL}team/al-amin-mridha.png`} alt="Md. Al Amin Mridha"/><div><small>CO-SUPERVISOR</small><b>Md. Al Amin Mridha</b><span>Lecturer | City University</span><span>Department of CSE</span></div></article></div><div className="public-members">{teamMembers.map((member,index)=><article key={member.name}><span>{member.portrait?<img className="public-member-photo" src={member.portrait} alt={member.name}/>:member.initials}</span><small>{member.lead?'TEAM LEAD':`TEAM MEMBER ${index+1}`}</small><b>{member.name}</b><a className="public-member-email" href={`mailto:${member.email}`}>{member.email}</a></article>)}</div></section>
        <section id="disclaimer" className="public-disclaimer"><AlertCircle size={20}/><div><b>Academic research prototype</b><p>Predictions are not medical diagnoses. Do not use the output to make care decisions; consult a qualified professional.</p></div></section>
        <section id="research" className="landing-research"><div><span className="eyebrow">ABOUT THE PROJECT</span><h2>Research support, with limitations in view.</h2><p>This application presents experimental knee osteoarthritis grading and a Grad-CAM visualization. Results are for research review and are not a medical diagnosis.</p></div><button className="button button-secondary" onClick={()=>{setAuthMode('login');go('auth');}}>Open the workspace <ChevronRight size={16}/></button></section></main><footer className="project-footer"><div className="project-footer-main"><div className="university-lockup"><img className="university-logo" src={`${import.meta.env.BASE_URL}city-university-logo.png`} alt="City University logo"/><div><b>City University</b><small>Department of CSE | Dhaka, Bangladesh</small></div></div><p>Knee OA academic research prototype</p></div><nav className="project-footer-links" aria-label="Footer sections"><b>SECTIONS</b><a href="#features">Upload</a><a href="#methodology">Methodology</a><a href="#performance">Performance</a><a href="#team">Team</a></nav><a className="footer-back-top" href="#home">Back to top</a><div className="project-footer-bottom"><span>Knee OA Research Project | City University</span><span>Academic research demonstration | Not for clinical use</span></div></footer></>}
    </div>
  );

  return <div className="workspace-shell">
    {menuOpen&&<button className="sidebar-backdrop" aria-label="Close navigation" onClick={()=>setMenuOpen(false)}/>}
    <aside className={'sidebar '+(menuOpen?'sidebar-open':'')}><a className="sidebar-brand" href="#dashboard" onClick={event=>{event.preventDefault();go('dashboard');}}><span className="brand-symbol"><Activity/></span><span>Knee OA <b>Research</b><small>Analysis workspace</small></span></a><div className="sidebar-label">WORKSPACE</div><nav className="side-nav">{nav.map(({id,title,icon:Icon})=><button className={'side-link '+(page===id?'side-active':'')} key={id} onClick={()=>go(id)}><Icon size={18}/><span>{title}</span></button>)}</nav><div className="sidebar-label">ACCOUNT</div><nav className="side-nav"><button className={'side-link '+(page==='account'?'side-active':'')} onClick={()=>go('account')}><Settings size={18}/><span>Settings</span></button>{auth.role==='admin'&&<button className={'side-link '+(page==='users'?'side-active':'')} onClick={()=>go('users')}><Users size={18}/><span>User management</span></button>}</nav><div className="sidebar-bottom"><div className="sidebar-user"><span className="avatar">{auth.username?.slice(0,1).toUpperCase()}</span><span><b>{auth.username}</b><small>{auth.role==='admin'?'Administrator':'Researcher'}</small></span></div><button className="side-link" onClick={signOut}><LogOut size={17}/><span>Sign out</span></button></div></aside>
    <div className="workspace-main"><header className="workspace-topbar"><div className="topbar-title"><button className="menu-toggle" aria-label="Open navigation" onClick={()=>setMenuOpen(true)}><Menu/></button><div><small>KOA RESEARCH WORKSPACE</small><h1>{pageTitle}</h1></div></div><div className="topbar-tools"><span className={'ready-pill '+(ready?'ready':'not-ready')}><i/>{ready?'Model ready':'Checking model'}</span>{themeButton}<span className="top-avatar" title={auth.username||''}>{auth.username?.slice(0,1).toUpperCase()}</span></div></header>
    <main className="workspace-content">


      {page==='dashboard'&&<><section className="welcome-row"><div><span className="eyebrow">YOUR RESEARCH OVERVIEW</span><h2>Welcome back, {auth.username}.</h2><p>Your account's private analysis activity at a glance.</p></div><button className="button button-primary" onClick={()=>go('upload')}><UploadCloud size={17}/>New analysis</button></section><section className="stats-grid"><article className="stat-card stat-blue"><span><FileImage/></span><div><small>Total analyses</small><strong>{total}</strong><em>Saved predictions</em></div></article><article className="stat-card stat-green"><span><CheckCircle2/></span><div><small>KL0 predictions</small><strong>{normal}</strong><em>From your history</em></div></article><article className="stat-card stat-orange"><span><Activity/></span><div><small>KL2–KL4 predictions</small><strong>{oa}</strong><em>From your history</em></div></article></section><section className="dashboard-grid"><article className="surface-card"><div className="card-heading"><div><small className="eyebrow">YOUR ACTIVITY</small><h3>Recent analyses</h3></div><button className="link-button" onClick={()=>go('history')}>View all <ChevronRight size={15}/></button></div>{history.length===0?<div className="empty-state"><History/><b>No analyses yet</b><p>Start with an X-ray image to see results here.</p><button className="button button-secondary" onClick={()=>go('upload')}>Analyze an image</button></div>:history.slice(0,5).map(item=><div className="recent-row" key={item.id}><span className="recent-icon"><FileImage size={17}/></span><div><b>{item.model_name}</b><small>{new Date(item.started_at).toLocaleString()} · {item.succeeded} image(s)</small></div><span className="status-tag">{item.status}</span><button className="icon-button" aria-label="Open history" onClick={()=>go('history')}><ChevronRight size={17}/></button></div>)}</article><article className="surface-card quick-card"><span className="eyebrow">QUICK START</span><span className="quick-icon"><UploadCloud/></span><h3>Analyze a knee X-ray</h3><p>Choose a JPG or PNG image, preview it, and run model-assisted grading.</p><button className="button button-primary" onClick={()=>go('upload')}>Choose an image <ChevronRight size={16}/></button><small className="privacy-line"><ShieldCheck size={15}/>Local processing; images are not saved.</small></article></section><div className="research-note"><Info size={18}/><p><b>Research use only.</b> Model output is experimental and must not guide care decisions.</p></div></>}
      {page==='upload'&&<><div className="page-intro"><span className="eyebrow">STEP 1 · IMAGE INPUT</span><h2>Analyze your knee X-ray</h2><p>Upload a clear JPG or PNG image. You can review it before running the model.</p></div><section className="upload-layout"><article className="surface-card upload-card"><label className={'dropzone '+(dragging?'dropzone-active':'')} htmlFor="image-files" onDragOver={event=>{event.preventDefault();setDragging(true);}} onDragLeave={()=>setDragging(false)} onDrop={event=>{event.preventDefault();setDragging(false);addFiles(Array.from(event.dataTransfer.files));}}><span className="upload-icon"><UploadCloud size={29}/></span><b>Drag and drop an X-ray image</b><span>or <strong>browse files</strong></span><small>JPG or PNG · Up to 10 images · 20 MB each</small></label><input ref={input} id="image-files" className="file-input" type="file" accept="image/jpeg,image/png,.jpg,.jpeg,.png" multiple onChange={event=>{addFiles(Array.from(event.target.files||[]));event.currentTarget.value='';}}/>{fileMessage&&<p className="form-error" role="alert">{fileMessage}</p>}{previews.length>0&&<div className="preview-grid">{previews.map(({file,url})=><article className="preview-card" key={file.name+file.lastModified}><img src={url} alt={'Preview of '+file.name}/><span><b>{file.name}</b><small>{(file.size/1024/1024).toFixed(2)} MB</small></span><button className="icon-button" aria-label={'Remove '+file.name} onClick={()=>setFiles(files.filter(item=>item!==file))}><X size={17}/></button></article>)}</div>}<div className="upload-footer"><span><ShieldCheck size={16}/>Local processing · images are not stored</span><button className="button button-primary" onClick={()=>void analyze()} disabled={!ready||!files.length||busy}>{busy?'Preparing...':'Start analysis'} <ChevronRight size={16}/></button></div>{!ready&&<p className="form-hint">The model is not ready yet. Check the local API and checkpoint.</p>}</article><aside className="surface-card tips-card"><span className="eyebrow">BEFORE YOU UPLOAD</span><h3>Tips for a clearer input</h3><ul><li><CheckCircle2 size={16}/>Keep the knee joint visible.</li><li><CheckCircle2 size={16}/>Avoid screenshots with labels or borders.</li><li><CheckCircle2 size={16}/>Use an image you are authorized to analyze.</li></ul><p className="inline-notice"><Info size={17}/>This is a research tool, not a diagnostic service.</p></aside></section></>}
      {page==='processing'&&<section className="processing-card surface-card"><span className="processing-icon"><Activity size={42}/></span><span className="eyebrow">STEP 2 · MODEL INFERENCE</span><h2>Analyzing your X-ray...</h2><p>Preparing image, calculating grade probabilities, and generating a Grad-CAM view.</p><div className="progress-track"><span style={{width:progress+'%'}}/></div><div className="progress-meta"><span>Processing images</span><b>{progress}%</b></div><div className="process-steps"><span className="current"><i>1</i>Image input</span><span className={progress>0?'current':''}><i>2</i>Model inference</span><span className={progress===100?'current':''}><i>3</i>Prepare results</span></div><span className="processing-live" role="status">{message||'Please keep this tab open while inference runs.'}</span></section>}
      {page==='result'&&<><div className="page-intro result-intro"><div><span className="eyebrow">STEP 3 · RESULTS</span><h2>Analysis results</h2><p>Review the model estimate and visual explanation.</p></div><button className="button button-secondary" onClick={()=>window.print()}><Printer size={16}/>Print / Save PDF</button></div>{results.length===0?<section className="surface-card empty-state"><b>No current results</b><button className="button button-primary" onClick={()=>go('upload')}>Analyze an image</button></section>:results.map(({name,result})=><article className="surface-card result-panel" key={name+result.batch_id}><div className="result-summary"><div><span className="eyebrow">{name}</span><h3>Predicted KL Grade {result.grade}</h3><p>{result.grade<2?'Model estimate below KL2':'Model estimate at KL2 or above'}</p></div><div className="result-score"><small>Top-grade model score</small><strong>{(result.probs[result.grade]*100).toFixed(1)}%</strong><span>Not diagnosis certainty</span></div></div><div className="explain-grid"><figure className="image-figure"><div className="figure-label">Original X-ray <span>INPUT</span></div><img src={'data:image/png;base64,'+result.original} alt={'Processed original X-ray for '+name}/><figcaption>Preprocessed model input</figcaption></figure><figure className="image-figure"><div className="figure-label">Grad-CAM visualization <span>EXPLANATION</span></div><img src={'data:image/png;base64,'+result.heatmap} alt={'Grad-CAM heatmap for '+name}/><figcaption>Visual attention estimate, not a diagnosis map</figcaption></figure></div><div className="probability-section"><div className="card-heading"><div><span className="eyebrow">FIVE-GRADE OUTPUT</span><h3>Class probabilities</h3></div><small>Scores may not be calibrated</small></div><div className="probability-grid">{result.probs.map((prob,index)=><div className={'probability-card '+(index===result.grade?'prob-selected':'')} key={grades[index]}><span>{grades[index]}</span><div><i style={{width:Math.max(2,prob*100)+'%'}}/></div><b>{(prob*100).toFixed(1)}%</b></div>)}</div></div><div className="result-actions"><button className="button button-secondary" onClick={()=>go('upload')}>Analyze another</button><button className="button button-primary" onClick={()=>go('history')}>View history <ChevronRight size={15}/></button></div><div className="research-note"><Info size={18}/><p><b>Not a medical diagnosis.</b> Do not use this estimate to make care decisions.</p></div></article>)}</>}


      {page==='history'&&<><div className="page-intro"><span className="eyebrow">YOUR PRIVATE RECORDS</span><h2>Analysis history</h2><p>Review saved summaries for your account. Uploaded images are not stored.</p></div>{historyMessage&&<p className="form-error" role="status">{historyMessage}</p>}<section className="surface-card history-surface">{history.length===0?<div className="empty-state"><History/><b>Your history is empty</b><p>Completed predictions will appear here.</p><button className="button button-primary" onClick={()=>go('upload')}>Start an analysis</button></div>:<div className="table-scroll"><table className="data-table"><thead><tr><th>Date and time</th><th>Model</th><th>Images</th><th>Status</th><th>Grades</th><th>Action</th></tr></thead><tbody>{history.map(item=><tr key={item.id}><td>{new Date(item.started_at).toLocaleString()}</td><td>{item.model_name}<small>{item.version_label||'Local checkpoint'}</small></td><td>{item.succeeded}</td><td><span className="status-tag">{item.status}</span></td><td>{item.predictions.length?item.predictions.map((pred,index)=><span className="grade-chip" key={index}>KL{pred.predicted_grade}</span>):'—'}</td><td><button className="text-button danger-link" onClick={()=>void deleteBatch(item.id)}>Delete</button></td></tr>)}</tbody></table></div>}</section></>}
      {page==='methodology'&&<MethodologyContent/>}
      {page==='team'&&<TeamContent/>}
      {page==='performance'&&<><div className="page-intro"><span className="eyebrow">RESEARCH EVALUATION</span><h2>Model performance</h2><p>Selected five-class checkpoint evaluation on the held-out test split.</p></div><section className="metric-grid">{[{label:'Accuracy',value:'68.96%',icon:CheckCircle2},{label:'Macro F1',value:'69.64%',icon:BarChart3},{label:'Quadratic weighted kappa',value:'0.839',icon:ShieldCheck},{label:'Mean absolute error',value:'0.355',icon:Activity}].map(({label,value,icon:Icon})=><article className="metric-card" key={label}><span><Icon size={19}/></span><small>{label}</small><strong>{value}</strong></article>)}</section><section className="performance-grid"><article className="surface-card"><div className="card-heading"><div><span className="eyebrow">HELD-OUT TEST SPLIT</span><h3>Confusion matrix</h3></div><small>Rows: true grade · columns: predicted</small></div><div className="table-scroll"><table className="confusion-table"><caption className="sr-only">Confusion matrix for KL grades zero to four</caption><thead><tr><th>True / Pred.</th>{grades.map(g=><th key={g}>{g}</th>)}</tr></thead><tbody>{matrix.map((row,i)=><tr key={grades[i]}><th>{grades[i]}</th>{row.map((value,j)=><td className={i===j?'matrix-diagonal':''} key={j}>{value}</td>)}</tr>)}</tbody></table></div><p className="matrix-caption">ConvNeXt-Tiny · Soft ordinal loss · Seed 42 · n = 1,656.</p></article><aside className="surface-card metric-context"><FlaskConical size={25}/><h3>How to read these metrics</h3><p><b>Accuracy</b> is exact grade agreement. <b>Macro F1</b> averages class precision and recall. <b>QWK</b> weights larger ordinal errors more heavily. <b>MAE</b> is average absolute grade difference.</p><div className="inline-notice warning"><AlertCircle size={17}/>These figures describe a recorded test split. They do not establish clinical performance or generalization to other populations.</div><small>Source: selected ConvNeXt-Tiny test metrics, seed 42.</small></aside></section></>}
      {page==='about'&&<><div className="page-intro"><span className="eyebrow">ABOUT THIS WORKSPACE</span><h2>About the research</h2><p>What the application shows and the limits of its output.</p></div><section className="about-grid"><article className="surface-card about-main"><span className="about-emblem"><Microscope size={28}/></span><h3>Knee OA Research Project</h3><p>This workspace supports research exploration of knee radiographs using a five-class Kellgren–Lawrence grading model. It presents per-grade probabilities and a Grad-CAM visualization to help researchers inspect model behavior.</p><h4>Method overview</h4><ol className="method-list"><li><b>Image input</b><span>JPG or PNG image is validated and prepared for inference.</span></li><li><b>Ordinal grade estimate</b><span>The configured checkpoint returns probabilities for KL grades 0–4.</span></li><li><b>Visual explanation</b><span>Grad-CAM highlights regions associated with the model output.</span></li></ol><p className="inline-notice warning"><AlertCircle size={18}/>Research use only. This is not a medical diagnosis and must not guide treatment.</p></article><aside className="surface-card project-details"><span className="eyebrow">PROJECT INFORMATION</span><dl><div><dt>Project</dt><dd>Knee OA Research Project</dd></div><div><dt>Model family</dt><dd>ConvNeXt-Tiny</dd></div><div><dt>Output</dt><dd>KL grades 0 to 4</dd></div><div><dt>Processing</dt><dd>Local inference service</dd></div><div><dt>Team</dt><dd>KOA Project Team</dd></div><div><dt>Contributor in project history</dt><dd>Fateha Binta Sharraf</dd></div></dl></aside></section></>}
      {page==='account'&&<><div className="page-intro"><span className="eyebrow">SECURITY</span><h2>Account settings</h2><p>Manage your sign-in credentials for this workspace.</p></div><section className="surface-card settings-card"><div className="settings-identity"><span className="large-avatar">{auth.username?.slice(0,1).toUpperCase()}</span><div><h3>{auth.username}</h3><small>{auth.role==='admin'?'Administrator':'Researcher'} account</small></div></div><form className="form-stack" onSubmit={changePassword}><label>Current password<input autoComplete="current-password" type="password" value={currentPassword} onChange={event=>setCurrentPassword(event.target.value)} required/></label><label>New password<input autoComplete="new-password" type="password" minLength={8} value={newPassword} onChange={event=>setNewPassword(event.target.value)} required/></label><small className="form-hint">Use at least 8 characters. Other active sessions will be signed out.</small><button className="button button-primary" disabled={busy}>Update password</button>{message&&<p className="form-hint" role="status">{message}</p>}</form></section></>}
      {page==='users'&&auth.role==='admin'&&<><div className="page-intro"><span className="eyebrow">ADMINISTRATION</span><h2>User management</h2><p>Create researcher accounts and manage access.</p></div>{historyMessage&&<p className="form-hint" role="status">{historyMessage}</p>}<section className="surface-card settings-card"><h3>Create researcher account</h3><form className="admin-form" onSubmit={event=>void createAccount(event)}><label>Username<input value={adminUsername} onChange={event=>setAdminUsername(event.target.value)} minLength={3} maxLength={32} required/></label><label>Initial password<input type="password" value={adminPassword} onChange={event=>setAdminPassword(event.target.value)} minLength={8} required/><small>At least 8 characters.</small></label><button className="button button-primary" disabled={busy}>Create account</button></form><div className="admin-list">{accounts.map(account=><div className="admin-row" key={account.username}><span className="avatar"><User size={16}/></span><div><b>{account.username}</b><small>{account.role} · Created {new Date(account.created_at).toLocaleDateString()}</small></div><span className="status-tag">{account.active?'Active':'Disabled'}</span>{account.username!==auth.username&&<button className="text-button" onClick={()=>void setAccountActive(account)}>{account.active?'Disable':'Enable'}</button>}</div>)}</div></section></>}
    </main><footer className="project-footer workspace-project-footer"><div className="project-footer-main"><div className="university-lockup"><img className="university-logo" src={`${import.meta.env.BASE_URL}city-university-logo.png`} alt="City University logo"/><div><b>City University</b><small>Department of CSE | Dhaka, Bangladesh</small></div></div><p>Knee OA academic research prototype</p></div><nav className="project-footer-links" aria-label="Footer sections"><b>SECTIONS</b><button onClick={()=>go('upload')}>Upload</button><button onClick={()=>go('methodology')}>Methodology</button><button onClick={()=>go('performance')}>Performance</button><button onClick={()=>go('team')}>Team</button></nav><button className="footer-back-top" onClick={()=>window.scrollTo({top:0,behavior:'smooth'})}>Back to top</button><div className="project-footer-bottom"><span>Knee OA Research Project | City University</span><span>Academic research demonstration | Not for clinical use</span></div></footer></div>
  </div>;
}
