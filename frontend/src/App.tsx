import { useEffect, useState } from 'react';
import { Building2, ClipboardCheck, FilePlus2, Landmark, LockKeyhole, LogOut, RefreshCw, Search, ShieldCheck } from 'lucide-react';

type Account = { username: string; role: string; department: string; email?: string; token?: string };
type Review = { id: number; department: string; decision: string; notes: string };
type Case = { id: number; applicant_name: string; address: string; zone: string; floors: number; area: string; fee: string; status: string; active_review_days: number; reviews: Review[]; permit: null | { id: number; number: string; expires_at: string; conditions: string; extended: boolean } };
type PublicPermit = { number: string; address: string; zone: string; issued_at: string; expires_at: string };
type Metrics = { by_status: { status: string; count: number }[]; average_review_days: number; decided_within_30_percent: number };

const readToken = () => sessionStorage.getItem('munipermit-token') || '';
async function api(path: string, method = 'GET', data?: object | FormData): Promise<any> {
  const form = data instanceof FormData;
  const response = await fetch('/api' + path, {
    method,
    headers: {
      ...(readToken() ? { Authorization: 'Token ' + readToken() } : {}),
      ...(!form && data ? { 'Content-Type': 'application/json' } : {}),
    },
    body: data ? (form ? data : JSON.stringify(data)) : undefined,
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = body.detail || body.non_field_errors || body.error || body;
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail));
  }
  return body;
}

const labels: Record<string, string> = {
  submitted: 'Submitted', in_review: 'In review', info_requested: 'Information requested',
  rejected: 'Rejected', lapsed: 'Lapsed', approved: 'Approved',
  expired: 'Expired', construction_started: 'Construction started',
};
const roles: Record<string, string> = { applicant: 'Applicant', clerk: 'Permit Clerk', reviewer: 'Department Reviewer', director: 'Director', admin: 'Administrator' };

export default function App() {
  const [account, setAccount] = useState<Account | null>(null);
  const [tab, setTab] = useState('applications');
  const [cases, setCases] = useState<Case[]>([]);
  const [publicPermits, setPublicPermits] = useState<PublicPermit[]>([]);
  const [metrics, setMetrics] = useState<Metrics | null>(null);
  const [selected, setSelected] = useState<Case | null>(null);
  const [formMode, setFormMode] = useState<'login' | 'register'>('login');
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const [authValues, setAuthValues] = useState({ username: '', email: '', password: '' });
  const [application, setApplication] = useState({ address: '', zone: 'A', floors: '1', area: '100' });
  const [files, setFiles] = useState<Record<string, File | null>>({ site_plan: null, structural_drawing: null, ownership_deed: null });
  const [reference, setReference] = useState('');
  const [notes, setNotes] = useState('');

  const action = async (fn: () => Promise<unknown>, refresh = true) => {
    setBusy(true); setMessage('');
    try { await fn(); setMessage('Action completed successfully.'); if (refresh) await loadData(); }
    catch (e) { setMessage((e as Error).message); }
    finally { setBusy(false); }
  };

  async function loadData() {
    try {
      const result = await api('/public/permits');
      setPublicPermits(result);
      if (readToken()) {
        const [me, list] = await Promise.all([api('/auth/me'), api('/applications')]);
        setAccount(me); setCases(list.results || list);
        if (me.role === 'director' || me.role === 'admin') setMetrics(await api('/director/metrics'));
      }
    } catch (e) { setMessage((e as Error).message); }
  }
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const verifyToken = params.get('token');
    if (window.location.pathname === '/verify' && verifyToken) {
      api('/auth/verify', 'POST', { token: verifyToken })
        .then(() => setMessage('Email verified. You can now sign in.'))
        .catch((e: Error) => setMessage(e.message))
        .finally(() => { window.history.replaceState({}, '', '/'); loadData(); });
    } else {
      loadData();
    }
  }, []);

  const login = async () => {
    const data = await api('/auth/login', 'POST', { username: authValues.username, password: authValues.password });
    sessionStorage.setItem('munipermit-token', data.token);
    setAccount(data); await loadData();
  };
  const logout = async () => {
    try { await api('/auth/logout', 'POST', {}); }
    catch (e) { console.warn('Server token revocation failed:', e); }
    finally { sessionStorage.removeItem('munipermit-token'); setAccount(null); setCases([]); setSelected(null); setTab('applications'); }
  };
  const submit = async () => {
    const data = new FormData();
    Object.entries(application).forEach(([key, value]) => data.append(key, value));
    Object.entries(files).forEach(([key, value]) => { if (value) data.append(key, value); });
    const result = await api('/applications', 'POST', data);
    setSelected(result); setTab('applications');
  };
  const selectedCase = cases.find(c => c.id === selected?.id) || selected;
  const status = (s: string) => <span className={'status status-' + s}>{labels[s] || s.replaceAll('_', ' ')}</span>;
  const choice = async (reviewId: number, decision: string) => action(async () => {
    await api('/reviews/' + reviewId + '/decision', 'POST', { decision, notes });
    setSelected(null);
  });
  const info = async (reviewId: number) => action(async () => {
    if (!notes.trim()) throw new Error('Enter your information request in the notes field.');
    await api('/reviews/' + reviewId + '/information-requests', 'POST', { question: notes }); setSelected(null);
  });

  return <div className="shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-icon"><Building2 size={26}/></div><div><strong>MuniPermit</strong><small>Municipal services portal</small></div></div>
      <div className="side-title">WORKSPACE</div>
      <button className={tab === 'applications' ? 'nav active' : 'nav'} onClick={() => setTab('applications')}><ClipboardCheck size={19}/> Applications</button>
      {account?.role === 'applicant' && <button className={tab === 'new' ? 'nav active' : 'nav'} onClick={() => setTab('new')}><FilePlus2 size={19}/> New application</button>}
      {(account?.role === 'director' || account?.role === 'admin') && <button className={tab === 'dashboard' ? 'nav active' : 'nav'} onClick={() => setTab('dashboard')}><Landmark size={19}/> Director dashboard</button>}
      <button className={tab === 'public' ? 'nav active' : 'nav'} onClick={() => setTab('public')}><Search size={19}/> Public register</button>
      <div className="sidebar-bottom"><span className="small-tag">SE440 • CSP39</span><div className="side-help">Academic demonstration system<br/>Fictional municipal data only.</div></div>
    </aside>
    <main className="main">
      <header className="topbar">
        <div className="breadcrumb">MUNICIPALITY <span>/</span> {tab === 'new' ? 'New application' : tab === 'dashboard' ? 'Dashboard' : tab === 'public' ? 'Public register' : 'Applications'}</div>
        <div className="top-right">
          {account ? <><span className="identity"><ShieldCheck size={15}/> {account.username} · {roles[account.role]}</span><button className="quiet" onClick={logout}><LogOut size={17}/> Sign out</button></> : <span className="identity"><LockKeyhole size={15}/> Secure access</span>}
        </div>
      </header>
      <div className="content">
        {message && <div className="notice" role="alert">{message}<button onClick={() => setMessage('')}>×</button></div>}
        {!account && tab !== 'public' && <div className="auth-wrapper"><div className="auth-panel">
          <span className="eyebrow">MUNICIPAL BUILDING PERMITS</span>
          <h1>{formMode === 'login' ? 'Welcome back' : 'Create applicant account'}</h1>
          <p>Manage building permits with transparent, coordinated departmental reviews.</p>
          <form onSubmit={e => { e.preventDefault(); action(async () => {
            if (formMode === 'login') await login();
            else { await api('/auth/register', 'POST', authValues); setMessage('Registration accepted. Check your verification email.'); setFormMode('login'); }
          }, false); }}>
            <label>Username<input required autoComplete="username" value={authValues.username} onChange={e => setAuthValues({ ...authValues, username: e.target.value })}/></label>
            {formMode === 'register' && <label>Email<input required type="email" value={authValues.email} onChange={e => setAuthValues({ ...authValues, email: e.target.value })}/></label>}
            <label>Password<input required type="password" minLength={formMode === 'register' ? 10 : 1} autoComplete={formMode === 'login' ? 'current-password' : 'new-password'} value={authValues.password} onChange={e => setAuthValues({ ...authValues, password: e.target.value })}/></label>
            <button disabled={busy} className="primary full" type="submit">{formMode === 'login' ? 'Sign in to portal' : 'Create account'}</button>
          </form>
          <button className="text-button" onClick={() => setFormMode(formMode === 'login' ? 'register' : 'login')}>{formMode === 'login' ? 'New applicant? Create account' : 'Already registered? Sign in'}</button>
          <p className="footnote">Municipal staff accounts are provisioned by the administrator.</p>
        </div></div>}
        {account && tab === 'applications' && <>
          <div className="page-heading"><div><span className="eyebrow">CASE MANAGEMENT</span><h1>Applications</h1><p>Review submitted cases, approvals and permit progress.</p></div><button className="outline" onClick={loadData}><RefreshCw size={17}/> Refresh</button></div>
          <div className="summary"><div className="summary-card"><span>Total cases</span><strong>{cases.length}</strong></div><div className="summary-card"><span>In review</span><strong>{cases.filter(c => c.status === 'in_review').length}</strong></div><div className="summary-card"><span>Approved</span><strong>{cases.filter(c => c.status === 'approved').length}</strong></div></div>
          <div className="workspace-grid"><div className="panel">
            <div className="panel-header"><h2>Application list</h2><span>{cases.length} visible</span></div>
            {cases.length === 0 ? <div className="empty">No applications available. {account.role === 'applicant' ? 'Submit your first application to begin.' : 'Cases appear here after submission.'}</div> :
              <div className="table-wrap"><table><thead><tr><th>CASE</th><th>ADDRESS</th><th>ZONE</th><th>STATUS</th><th>REVIEW DAYS</th></tr></thead><tbody>{cases.map(c =>
                <tr key={c.id} className={selectedCase?.id === c.id ? 'selected' : ''} onClick={() => setSelected(c)}><td><b>#{String(c.id).padStart(4, '0')}</b></td><td>{c.address}</td><td>{c.zone}</td><td>{status(c.status)}</td><td>{c.active_review_days}</td></tr>)}</tbody></table></div>}
          </div><div className="panel detail-panel"><div className="panel-header"><h2>Case details</h2></div>
            {!selectedCase ? <div className="empty">Select an application to view details and available actions.</div> : <>
              <div className="detail-top"><span className="eyebrow">APPLICATION #{selectedCase.id}</span>{status(selectedCase.status)}</div>
              <h3>{selectedCase.address}</h3>
              <div className="key-values"><div><span>Applicant</span><b>{selectedCase.applicant_name}</b></div><div><span>Zone / Floors</span><b>{selectedCase.zone} · {selectedCase.floors}</b></div><div><span>Floor area</span><b>{selectedCase.area} m²</b></div><div><span>Required fee</span><b>{selectedCase.fee} JOD</b></div><div><span>Active review days</span><b>{selectedCase.active_review_days}</b></div></div>
              {selectedCase.permit && <div className="permit-box"><b>Permit {selectedCase.permit.number}</b><small>Valid until {selectedCase.permit.expires_at.slice(0, 10)}</small></div>}
              <h4>Department reviews</h4>
              {selectedCase.reviews.map(r => <div className="review" key={r.id}><div><b>{r.department.toUpperCase()}</b><small>{r.decision}{r.notes ? ': ' + r.notes : ''}</small></div>
                {account.role === 'reviewer' && account.department === r.department && r.decision === 'pending' && selectedCase.status === 'in_review' &&
                  <div className="actions"><button disabled={busy} onClick={() => choice(r.id, 'approved')}>Approve</button><button disabled={busy} onClick={() => choice(r.id, 'conditional')}>Condition</button><button disabled={busy} onClick={() => choice(r.id, 'rejected')}>Reject</button><button disabled={busy} onClick={() => info(r.id)}>Request info</button></div>}</div>)}
              {(account.role === 'reviewer' || account.role === 'clerk') && <label>Notes / reason<textarea rows={2} value={notes} onChange={e => setNotes(e.target.value)} placeholder="Reason, conditions or requested information"/></label>}
              {account.role === 'applicant' && selectedCase.status === 'submitted' && <div className="action-box"><label>Payment receipt reference<input value={reference} onChange={e => setReference(e.target.value)}/></label><button className="primary" disabled={busy} onClick={() => action(() => api('/applications/' + selectedCase.id + '/receipts', 'POST', { reference }))}>Record receipt</button></div>}
              {(account.role === 'clerk' || account.role === 'admin') && selectedCase.status === 'submitted' && <div className="actions"><button disabled={busy} onClick={() => action(() => api('/applications/' + selectedCase.id + '/receipts/verify', 'POST', {}))}>Verify receipt</button><button className="primary" disabled={busy} onClick={() => action(() => api('/applications/' + selectedCase.id + '/completeness', 'POST', { complete: true }))}>Complete / Open reviews</button></div>}
              {account.role === 'director' && selectedCase.status === 'in_review' && <button disabled={busy} className="primary full" onClick={() => action(() => api('/applications/' + selectedCase.id + '/issue', 'POST', {}))}>Issue permit (requires 3 approvals)</button>}
              {account.role === 'applicant' && selectedCase.status === 'approved' && <p className="footnote">Extension and construction start are available through the permit API.</p>}
              {account.role === 'applicant' && selectedCase.status === 'info_requested' && <button className="primary" disabled={busy} onClick={() => action(async () => { const requests = await api('/applications/' + selectedCase.id + '/information-requests'); const item = requests.find((r: { replied_at: string | null }) => !r.replied_at); if (!item) throw new Error('No open information request.'); const response = prompt(item.question); if (response) await api('/information-requests/' + item.id + '/reply', 'POST', { response }); })}>Reply to information request</button>}
            </>}
          </div></div>
        </>}
        {account && tab === 'new' && <><div className="page-heading"><div><span className="eyebrow">RESIDENTIAL BUILDING PERMITS</span><h1>New application</h1><p>Complete the form and attach the three required documents.</p></div></div>
          <form className="panel form-panel" onSubmit={e => { e.preventDefault(); action(submit); }}>
            <div className="section-heading"><h2>Property information</h2><p>Zone A permits 4 floors, B permits 3 and C permits 2.</p></div>
            <div className="form-grid"><label className="span-two">Property address<input required value={application.address} onChange={e => setApplication({ ...application, address: e.target.value })} placeholder="Street, plot and district"/></label>
              <label>Municipal zone<select value={application.zone} onChange={e => setApplication({ ...application, zone: e.target.value })}>{['A','B','C'].map(z => <option key={z}>{z}</option>)}</select></label>
              <label>Number of floors<input type="number" required min="1" max={application.zone === 'A' ? 4 : application.zone === 'B' ? 3 : 2} value={application.floors} onChange={e => setApplication({ ...application, floors: e.target.value })}/></label>
              <label>Floor area (m²)<input type="number" min="1" step=".01" required value={application.area} onChange={e => setApplication({ ...application, area: e.target.value })}/></label></div>
            <div className="section-heading"><h2>Required documents</h2><p>Each document must be a PDF or image (maximum 10 MB).</p></div>
            <div className="form-grid">{([['site_plan','Site plan'],['structural_drawing','Structural drawings'],['ownership_deed','Ownership deed']] as const).map(([key,title]) => <label key={key}>{title}<input required type="file" accept=".pdf,.png,.jpg,.jpeg" onChange={e => setFiles({ ...files, [key]: e.target.files?.[0] || null })}/></label>)}</div>
            <div className="submit-row"><div><small>Calculated fee</small><strong>{Math.max(50, Number(application.area || 0) * 0.5).toFixed(2)} JOD</strong></div><button className="primary" disabled={busy}>Submit application</button></div>
          </form></>}
        {account && tab === 'dashboard' && <><div className="page-heading"><div><span className="eyebrow">EXECUTIVE OVERVIEW</span><h1>Director dashboard</h1><p>Real-time application status and review performance.</p></div></div>
          <div className="summary"><div className="summary-card"><span>Average active review days</span><strong>{metrics?.average_review_days ?? '—'}</strong></div><div className="summary-card"><span>Decided within 30 days</span><strong>{metrics?.decided_within_30_percent ?? 0}%</strong></div><div className="summary-card"><span>Total applications</span><strong>{cases.length}</strong></div></div>
          <div className="panel metrics-panel"><h2>Applications by state</h2>{metrics?.by_status.map(m => <div className="metric-row" key={m.status}><span>{labels[m.status] || m.status}</span><div className="bar-track"><div style={{ width: Math.max(3, m.count / Math.max(cases.length, 1) * 100) + '%' }}/></div><b>{m.count}</b></div>)}</div></>}
        {tab === 'public' && <><div className="page-heading"><div><span className="eyebrow">TRANSPARENCY & TRUST</span><h1>Public permit register</h1><p>Verify issued building permits. Personal information is never displayed.</p></div><button className="outline" onClick={loadData}><RefreshCw size={17}/> Refresh</button></div>
          <div className="panel"><div className="panel-header"><h2>Issued permits</h2><span>Public records only</span></div><div className="table-wrap"><table><thead><tr><th>PERMIT NUMBER</th><th>LOCATION</th><th>ZONE</th><th>ISSUED</th><th>EXPIRES</th></tr></thead><tbody>{publicPermits.map(p => <tr key={p.number}><td><b>{p.number}</b></td><td>{p.address}</td><td>{p.zone}</td><td>{p.issued_at.slice(0, 10)}</td><td>{p.expires_at.slice(0, 10)}</td></tr>)}</tbody></table>{publicPermits.length === 0 && <div className="empty">No issued permits found.</div>}</div></div></>}
      </div>
    </main>
  </div>;
}
