import { useEffect, useRef, useState, type FormEvent } from 'react';
import { Activity, AlertCircle, CheckCircle2, FileImage, History, LogOut, UploadCloud } from 'lucide-react';
import { api, type HistoryBatch, type Prediction } from './api';

type AuthState = { configured: boolean; authenticated: boolean; role: string | null };
const labels = ['KL0', 'KL1', 'KL2', 'KL3', 'KL4'];

export default function App() {
  const [auth, setAuth] = useState<AuthState | null>(null);
  const [username, setUsername] = useState('researcher');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const [ready, setReady] = useState<boolean | null>(null);
  const [files, setFiles] = useState<File[]>([]);
  const [results, setResults] = useState<Array<{ name: string; result: Prediction }>>([]);
  const [history, setHistory] = useState<HistoryBatch[]>([]);
  const [historyMessage, setHistoryMessage] = useState('');
  const fileInput = useRef<HTMLInputElement>(null);

  async function refreshHistory() {
    try {
      const response = await api<{ items: HistoryBatch[] }>('/history?limit=20');
      setHistory(response.items);
      setHistoryMessage('');
    } catch {
      setHistoryMessage('Could not load local history.');
    }
  }

  useEffect(() => {
    api<AuthState>('/auth/status').then(setAuth).catch(() => setMessage('The local API is unavailable.'));
  }, []);

  useEffect(() => {
    if (!auth?.authenticated) return;
    api<{ status: string }>('/readyz').then((value) => setReady(value.status === 'ready')).catch(() => setReady(false));
    void refreshHistory();
  }, [auth?.authenticated]);

  async function signIn(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setMessage('');
    try {
      await api('/login', { method: 'POST', body: JSON.stringify({ username, password }) });
      setPassword('');
      setAuth({ configured: true, authenticated: true, role: 'researcher' });
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Sign in failed.');
    } finally {
      setBusy(false);
    }
  }

  async function signOut() {
    await api('/logout', { method: 'POST' }).catch(() => undefined);
    setAuth({ configured: auth?.configured ?? false, authenticated: false, role: null });
    setResults([]);
    setFiles([]);
  }

  async function analyze() {
    if (!files.length) return;
    setBusy(true);
    setMessage(`Analyzing ${files.length} image${files.length === 1 ? '' : 's'}…`);
    setResults([]);
    const found: Array<{ name: string; result: Prediction }> = [];
    for (const [index, file] of files.entries()) {
      let createdBatch: string | undefined;
      try {
        const batch = await api<{ batch_id: string }>('/analysis-batches', {
          method: 'POST', body: JSON.stringify({ expected_count: 1 }),
        });
        createdBatch = batch.batch_id;
        const form = new FormData();
        form.append('image', file);
        form.append('batch_id', batch.batch_id);
        form.append('item_index', '1');
        const prediction = await api<Prediction>('/predict', { method: 'POST', body: form });
        await api(`/analysis-batches/${batch.batch_id}/complete`, {
          method: 'POST', body: JSON.stringify({ failure_count: 0 }),
        });
        found.push({ name: file.name, result: prediction });
      } catch (error) {
        if (createdBatch) {
          await api(`/analysis-batches/${createdBatch}/complete`, {
            method: 'POST', body: JSON.stringify({ failure_count: 1 }),
          }).catch(() => undefined);
        }
        setMessage(`${index + 1}/${files.length}: ${error instanceof Error ? error.message : 'Analysis failed.'}`);
        continue;
      }
      setResults([...found]);
      setMessage(`Completed ${index + 1} of ${files.length} images…`);
    }
    setResults(found);
    setMessage(`Analysis finished: ${found.length} succeeded, ${files.length - found.length} failed.`);
    setBusy(false);
    await refreshHistory();
  }

  async function deleteBatch(id: string) {
    if (!window.confirm('Delete this saved analysis summary?')) return;
    try {
      await api(`/history/${id}`, { method: 'DELETE' });
      await refreshHistory();
    } catch {
      setHistoryMessage('Could not delete this history entry.');
    }
  }

  if (!auth) return <main className="center-card" aria-live="polite">{message || 'Loading local research app…'}</main>;

  return (
    <>
      <a className="skip-link" href="#main">Skip to content</a>
      <header className="topbar">
        <a className="brand" href="#top"><span className="brand-mark">KOA</span><span>Knee OA Analyzer<small>Research interface</small></span></a>
        {auth.authenticated && <button className="button quiet" onClick={signOut}><LogOut size={17} /> Sign out</button>}
      </header>
      <main id="main" className="page mx-auto min-h-[70vh]">
        {!auth.authenticated ? (
          <section className="login-card" aria-labelledby="login-title">
            <span className="eyebrow"><Activity size={16} /> Local research workspace</span>
            <h1 id="login-title">Knee X-ray analysis</h1>
            <p>Sign in to analyze authorized research images and review saved summary history.</p>
            {!auth.configured && <div className="notice warning"><AlertCircle /> Authentication is not configured. Set the local account and session secret in <code>.env</code>.</div>}
            <form onSubmit={signIn} className="stack">
              <label>Username<input autoComplete="username" value={username} onChange={(event) => setUsername(event.target.value)} required /></label>
              <label>Password<input autoComplete="current-password" type="password" value={password} onChange={(event) => setPassword(event.target.value)} required /></label>
              <button className="button primary focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2" disabled={busy || !auth.configured}>{busy ? 'Signing in…' : 'Sign in'}</button>
              {message && <p className="feedback error" role="alert">{message}</p>}
            </form>
          </section>
        ) : (
          <>
            <section className="hero" id="top">
              <div><span className="eyebrow">Research support tool</span><h1>Review knee radiographs with model-assisted analysis.</h1><p>Upload JPG or PNG research images to see KL grade probabilities and a Grad-CAM visualization.</p></div>
              <div className={`notice ${ready ? 'success' : 'warning'}`} role="status">
                {ready ? <CheckCircle2 /> : <AlertCircle />}
                <span>{ready ? 'Database and model checkpoint are available.' : 'Database or model checkpoint is unavailable. Check local service readiness.'}</span>
              </div>
            </section>
            <section className="panel" aria-labelledby="upload-title">
              <h2 id="upload-title"><UploadCloud /> Select images</h2>
              <p>Choose up to 10 JPG or PNG files. Each image must be under 20 MB.</p>
              <input ref={fileInput} className="file-input" id="image-files" type="file" accept="image/jpeg,image/png,.jpg,.jpeg,.png" multiple onChange={(event) => setFiles(Array.from(event.target.files ?? []).slice(0, 10))} />
              <label className="dropzone" htmlFor="image-files"><FileImage size={30} /><strong>Choose image files</strong><span>JPG or PNG · up to 10 images</span></label>
              {files.length > 0 && <ul className="file-list">{files.map((file) => <li key={`${file.name}-${file.lastModified}`}>{file.name}<button className="text-button" onClick={() => setFiles(files.filter((item) => item !== file))} aria-label={`Remove ${file.name}`}>Remove</button></li>)}</ul>}
              <button className="button primary" onClick={analyze} disabled={!ready || !files.length || busy}>{busy ? 'Analyzing…' : 'Analyze images'}</button>
              <p className="feedback" role="status" aria-live="polite">{message}</p>
            </section>
            {results.length > 0 && <section className="results" aria-labelledby="results-title"><h2 id="results-title">Analysis results</h2>{results.map(({ name, result }) => <article className="result-card" key={`${name}-${result.batch_id}`}><div className="result-head"><div><span className="eyebrow">{name}</span><h3>{labels[result.grade]} · OA probability {(result.oa_probability * 100).toFixed(1)}%</h3></div><span className="tag">Research estimate</span></div><div className="result-grid"><figure><img src={`data:image/png;base64,${result.original}`} alt="Processed grayscale radiograph" /><figcaption>Processed image</figcaption></figure><figure><img src={`data:image/png;base64,${result.heatmap}`} alt="Grad-CAM model attention visualization" /><figcaption>Grad-CAM visualization</figcaption></figure><div className="probabilities"><h4>Class probabilities</h4>{result.probs.map((probability, index) => <div className="prob-row" key={labels[index]}><span>{labels[index]}</span><progress max="1" value={probability} aria-label={`${labels[index]} probability`} /><span>{(probability * 100).toFixed(1)}%</span></div>)}</div></div></article>)}</section>}
            <section className="panel" aria-labelledby="history-title"><h2 id="history-title"><History /> Recent history</h2><p>Private prediction summaries saved in the local database. Uploaded images are not stored.</p>{historyMessage && <p className="feedback error" role="status">{historyMessage}</p>}{history.length === 0 ? <p>No saved analyses yet.</p> : <div className="history-list">{history.map((item) => <article className="history-row" key={item.id}><div><strong>{new Date(item.started_at).toLocaleString()}</strong><span>{item.succeeded} analyzed · {item.status} · {item.model_name}</span></div><button className="text-button" onClick={() => void deleteBatch(item.id)}>Delete</button></article>)}</div>}</section>
            <p className="disclaimer">Research use only. Model output is not a diagnosis and must not guide care decisions.</p>
          </>
        )}
      </main>
      <footer className="footer">Knee OA Research Project · Local processing and storage</footer>
    </>
  );
}
