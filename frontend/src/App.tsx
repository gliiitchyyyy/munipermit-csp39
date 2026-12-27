import { useEffect, useState } from 'react';
import { Building2, ClipboardCheck, FilePlus2, Landmark, LockKeyhole, LogOut, RefreshCw, Search, ShieldCheck, Bell, Download } from 'lucide-react';

type Account = { username: string; role: string; department: string; email?: string; token?: string };
type Review = { id: number; department: string; decision: string; notes: string };
type Case = { id: number; applicant_name: string; address: string; zone: string; floors: number; area: string; fee: string; status: string; active_review_days: number; reviews: Review[]; receipt: null | { reference: string; verified: boolean; verified_at: string | null }; permit: null | { id: number; number: string; expires_at: string; conditions: string; extended: boolean } };
type PublicPermit = { number: string; address: string; zone: string; issued_at: string; expires_at: string };
type InformationRequest = { id: number; question: string; replied_at: string | null };
type LoginResponse = Account & { token: string };
type ApplicationList = Case[] | { results: Case[] };
type Notice = { id: number; category: string; message: string; created_at: string };
type Audit = { id: number; actor_id: number | null; application_id: number | null; action: string; details: Record<string, unknown>; created_at: string };
type Metrics = { by_status: { status: string; count: number }[]; average_review_days: number; decided_within_30_percent: number };

const readToken = () => sessionStorage.getItem('munipermit-token') || '';
// Vercel: VITE_API_BASE_URL=https://your-render-service.onrender.com
// Docker local: unset it, and Vite continues to proxy /api to the backend.
const apiBase = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '') + '/api';
async function api<T = unknown>(path: string, method = 'GET', data?: object | FormData): Promise<T> {
  const form = data instanceof FormData;
  const token = readToken();
  const response = await fetch(apiBase + path, {
    method,
    headers: {
      ...(token ? { Authorization: 'Token ' + token } : {}),
      ...(!form && data ? { 'Content-Type': 'application/json' } : {}),
    },
    body: data ? (form ? data : JSON.stringify(data)) : undefined,
  });
  const body: unknown = await response.json().catch(() => ({}));
  if (!response.ok) {
    const fields = body && typeof body === 'object' ? body as Record<string, unknown> : {};
    const detail = fields.detail || fields.non_field_errors || fields.error || body;
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail) || response.statusText);
  }
  return body as T;
}

const labels: Record<string, string> = {
  submitted: 'Submitted', in_review: 'In review', info_requested: 'Information requested',
  rejected: 'Rejected', lapsed: 'Lapsed', approved: 'Approved',
  expired: 'Expired', construction_started: 'Construction started',
};
const roles: Record<string, string> = { applicant: 'Applicant', clerk: 'Permit Clerk', reviewer: 'Department Reviewer', director: 'Director', admin: 'Administrator' };

const arabic: Record<string, string> = {
  "Search applications": "البحث في الطلبات",
  "Search by case, name or address": "ابحث برقم الطلب أو الاسم أو العنوان",
  "Filter by status": "تصفية حسب الحالة",
  "All statuses": "جميع الحالات",
  "No matching applications.": "لا توجد طلبات مطابقة.",
  "Clear filters": "مسح الفلاتر",
  "visible": "ظاهر",
  "All applications": "جميع الطلبات",
  "Under assessment": "قيد التقييم",
  "Permits approved": "طلبات تمت الموافقة عليها",
  "Applications": "الطلبات",
  "New application": "طلب جديد",
  "Director dashboard": "لوحة المدير",
  "Public register": "سجل التصاريح العام",
  "Sign out": "تسجيل الخروج",
  "Secure access": "دخول آمن",
  "MUNICIPALITY": "البلدية",
  "WORKSPACE": "مساحة العمل",
  "CASE MANAGEMENT": "إدارة الطلبات",
  "RESIDENTIAL BUILDING PERMITS": "تصاريح البناء السكنية",
  "EXECUTIVE OVERVIEW": "نظرة عامة",
  "TRANSPARENCY & TRUST": "الشفافية والثقة",
  "MUNICIPAL BUILDING PERMITS": "تصاريح البناء البلدية",
  "Welcome back": "مرحبًا بعودتك",
  "Create applicant account": "إنشاء حساب متقدم",
  "Username": "اسم المستخدم",
  "Email": "البريد الإلكتروني",
  "Password": "كلمة المرور",
  "Sign in to portal": "دخول إلى النظام",
  "Create account": "إنشاء حساب",
  "New applicant? Create account": "ليس لديك حساب؟ أنشئ حسابًا",
  "Already registered? Sign in": "لديك حساب؟ سجّل الدخول",
  "Municipal staff accounts are provisioned by the administrator.": "حسابات الموظفين ينشئها مسؤول النظام.",
  "Refresh": "تحديث",
  "Total cases": "إجمالي الطلبات",
  "In review": "قيد المراجعة",
  "Approved": "موافق عليه",
  "Application list": "قائمة الطلبات",
  "CASE": "الطلب",
  "ADDRESS": "العنوان",
  "ZONE": "المنطقة",
  "STATUS": "الحالة",
  "REVIEW DAYS": "أيام المراجعة",
  "Case details": "تفاصيل الطلب",
  "Applicant": "المتقدم",
  "Zone / Floors": "المنطقة / الطوابق",
  "Floor area": "المساحة",
  "Required fee": "الرسوم المطلوبة",
  "Payment status": "حالة الدفع",
  "Receipt recorded — clerk verification pending": "تم تسجيل الإيصال — بانتظار تحقق الموظف",
  "Payment receipt verified": "تم التحقق من إيصال الدفع",
  "No receipt recorded": "لم يتم تسجيل إيصال",
  "Payment is recorded by receipt; online payment is outside this academic MVP.": "يتم تسجيل الدفع بواسطة إيصال؛ الدفع الإلكتروني خارج نطاق هذه النسخة الأكاديمية.",
  "Active review days": "أيام المراجعة الفعلية",
  "Department reviews": "مراجعات الأقسام",
  "Approve": "موافقة",
  "Condition": "موافقة مشروطة",
  "Reject": "رفض",
  "Request info": "طلب معلومات",
  "Notes / reason": "ملاحظات / السبب",
  "Payment receipt reference": "مرجع إيصال الدفع",
  "Receipt reference": "مرجع الإيصال",
  "Update receipt": "تحديث الإيصال",
  "Waiting for applicant to record a receipt.": "بانتظار تسجيل المتقدم للإيصال.",
  "Review the receipt reference, then verify payment.": "راجع مرجع الإيصال ثم تحقق من الدفع.",
  "Enter any non-empty receipt reference for this academic demo.": "أدخل أي مرجع إيصال غير فارغ لهذه النسخة الأكاديمية.",
  "Record receipt": "تسجيل الإيصال",
  "Verify receipt": "التحقق من الإيصال",
  "Approve completeness & send to departments": "اعتماد الاكتمال وإحالة الطلب للأقسام",
  "Issue permit (requires 3 approvals)": "إصدار التصريح (يتطلب 3 موافقات)",
  "Extend by 6 months": "تمديد 6 أشهر",
  "Report construction start": "الإبلاغ عن بدء البناء",
  "Reply to information request": "الرد على طلب المعلومات",
  "Property information": "معلومات العقار",
  "Property address": "عنوان العقار",
  "Municipal zone": "المنطقة التنظيمية",
  "Number of floors": "عدد الطوابق",
  "Floor area (m²)": "المساحة (م²)",
  "Required documents": "الوثائق المطلوبة",
  "Site plan": "مخطط الموقع",
  "Structural drawings": "الرسومات الإنشائية",
  "Ownership deed": "سند الملكية",
  "Calculated fee": "الرسوم المحسوبة",
  "Submit application": "تقديم الطلب",
  "Average active review days": "متوسط أيام المراجعة الفعلية",
  "Decided within 30 days": "حُسمت خلال 30 يومًا",
  "Total applications": "جميع الطلبات",
  "Applications by state": "الطلبات حسب الحالة",
  "Public permit register": "السجل العام للتصاريح",
  "Issued permits": "التصاريح الصادرة",
  "PERMIT NUMBER": "رقم التصريح",
  "LOCATION": "الموقع",
  "ISSUED": "تاريخ الإصدار",
  "EXPIRES": "تاريخ الانتهاء",
  "Public records only": "معلومات عامة فقط",
  "Sign in": "دخول",
  "Submitted": "مقدم",
  "Information requested": "معلومات مطلوبة",
  "Rejected": "مرفوض",
  "Lapsed": "ملغي لعدم الرد",
  "Expired": "منتهي الصلاحية",
  "Construction started": "بدأ البناء",
  "Permit Clerk": "موظف التصاريح",
  "Department Reviewer": "مراجع القسم",
  "Director": "المدير",
  "Administrator": "مسؤول النظام",
  "SITE": "الموقع",
  "Arabic": "العربية",
  "English": "English",
  "MuniPermit": "MuniPermit",
  "Notifications": "الإشعارات",
  "Audit log": "سجل التدقيق",
  "AUDIT & GOVERNANCE": "التدقيق والحوكمة",
  "Trace application and permit actions.": "تتبع إجراءات الطلبات والتصاريح.",
  "ACTION": "الإجراء",
  "ACTOR": "المنفذ",
  "DATE": "التاريخ",
  "No audit entries available.": "لا توجد سجلات تدقيق.",
  "ACCOUNT NOTICES": "تنبيهات الحساب",
  "Application updates and service reminders": "تحديثات الطلبات وتذكيرات الخدمة",
  "No notifications available.": "لا توجد إشعارات",
  "Protected documents": "مستندات محمية",
  "Return incomplete": "إرجاع الطلب الناقص",
  "Municipal services portal": "بوابة الخدمات البلدية",
  "Manage building permits with transparent, coordinated departmental reviews.": "إدارة تصاريح البناء بمراجعات واضحة ومنسقة بين الأقسام.",
  "Review submitted cases, approvals and permit progress.": "متابعة الطلبات والموافقات وحالة المعاملات.",
  "Select an application to view details and available actions.": "اختر طلبًا لعرض التفاصيل والإجراءات.",
  "Complete the form and attach the three required documents.": "أكمل البيانات وأرفق المستندات الثلاثة المطلوبة.",
  "Zone A permits 4 floors, B permits 3 and C permits 2.": "المنطقة A تسمح بـ4 طوابق، وB بـ3، وC بطابقين.",
  "Each document must be a PDF or image (maximum 10 MB).": "يجب أن يكون كل مستند PDF أو صورة بحد أقصى 10 ميغابايت.",
  "Real-time application status and review performance.": "حالة الطلبات وأداء المراجعات.",
  "Verify issued building permits. Personal information is never displayed.": "تحقق من التصاريح دون عرض بيانات شخصية.",
  "No issued permits found.": "لا توجد تصاريح صادرة."
};

export default function App() {
  const [language, setLanguage] = useState<'en' | 'ar'>('en');
  const [online, setOnline] = useState(navigator.onLine);
  const [installHelp, setInstallHelp] = useState(false);
  useEffect(() => {
    const onOnline = () => setOnline(true);
    const onOffline = () => setOnline(false);
    window.addEventListener('online', onOnline);
    window.addEventListener('offline', onOffline);
    return () => { window.removeEventListener('online', onOnline); window.removeEventListener('offline', onOffline); };
  }, []);
  const tr = (english: string) => language === 'ar' ? (arabic[english] || english) : english;
  useEffect(() => {
    document.documentElement.lang = language;
    document.documentElement.dir = language === 'ar' ? 'rtl' : 'ltr';
    document.title = language === 'ar' ? 'MuniPermit | تصاريح البناء' : 'MuniPermit | Building Permits';
  }, [language]);
  const [account, setAccount] = useState<Account | null>(null);
  const [tab, setTab] = useState('applications');
  const [cases, setCases] = useState<Case[]>([]);
  const [caseQuery, setCaseQuery] = useState('');
  const [caseStatus, setCaseStatus] = useState('');
  const [publicPermits, setPublicPermits] = useState<PublicPermit[]>([]);
  const [notices, setNotices] = useState<Notice[]>([]);
  const [metrics, setMetrics] = useState<Metrics | null>(null);
  const [auditEntries, setAuditEntries] = useState<Audit[]>([]);
  const [selected, setSelected] = useState<Case | null>(null);
  const [formMode, setFormMode] = useState<'login' | 'register'>('login');
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const [authValues, setAuthValues] = useState({ username: '', email: '', password: '' });
  const [application, setApplication] = useState({ address: '', zone: 'A', floors: '1', area: '100' });
  const [files, setFiles] = useState<Record<string, File | null>>({ site_plan: null, structural_drawing: null, ownership_deed: null });
  const [reference, setReference] = useState('');
  const [notes, setNotes] = useState('');
  useEffect(() => { setReference(''); setNotes(''); }, [selected?.id]);
  const [missingDocument, setMissingDocument] = useState<{ id: number; field: string } | null>(null);
  const [restoreUpload, setRestoreUpload] = useState<File | null>(null);

  const action = async (fn: () => Promise<unknown>, refresh = true) => {
    setBusy(true); setMessage('');
    try {
      await fn();
      console.info('[MuniPermit] action completed');
      if (refresh) await loadData();
    }
    catch (e) { setMessage((e as Error).message); }
    finally { setBusy(false); }
  };

  async function loadData() {
    try {
      const result = await api<PublicPermit[]>('/public/permits');
      setPublicPermits(result);
      if (readToken()) {
        const [me, list, notesList] = await Promise.all([api<Account>('/auth/me'), api<ApplicationList>('/applications'), api<Notice[]>('/notifications')]);
        setAccount(me); setCases(Array.isArray(list) ? list : list.results); setNotices(notesList);
        if (me.role === 'director' || me.role === 'admin') setMetrics(await api<Metrics>('/director/metrics'));
        if (me.role === 'admin') setAuditEntries(await api<Audit[]>('/admin/audit'));
      }
    } catch (e) { setMessage((e as Error).message); }
  }
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const verifyToken = params.get('token');
    if (window.location.pathname === '/verify' && verifyToken) {
      api('/auth/verify', 'POST', { token: verifyToken })
        .then(() => console.info('[MuniPermit] email verified'))
        .catch((e: Error) => setMessage(e.message))
        .finally(() => { window.history.replaceState({}, '', '/'); loadData(); });
    } else {
      loadData();
    }
  }, []);

  const login = async () => {
    const data = await api<LoginResponse>('/auth/login', 'POST', { username: authValues.username, password: authValues.password });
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
    const result = await api<Case>('/applications', 'POST', data);
    setSelected(result); setTab('applications');
  };
  
  const downloadDocument = async (id: number, field: string) => {
    setBusy(true);
    try {
      const response = await fetch(apiBase + '/applications/' + id + '/documents/' + field, {
        headers: { Authorization: 'Token ' + readToken() },
      });
      if (!response.ok) {
        if (response.status === 404) {
          if (account?.role === 'applicant') {
            setMissingDocument({ id, field });
            setRestoreUpload(null);
          }
          throw new Error('The original file is missing from storage. The applicant can restore it using the original document.');
        }
        if (response.status === 401) throw new Error('Your session expired. Please sign in again.');
        if (response.status === 403) throw new Error('You do not have permission to access this file.');
        throw new Error('Document download failed. Please retry.');
      }
      setMissingDocument(null);
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      const extension = blob.type.includes('pdf') ? '.pdf'
        : blob.type.includes('png') ? '.png'
        : blob.type.includes('jpeg') ? '.jpg' : '.bin';
      link.download = field + extension;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(url), 30000);
    } catch (e) { setMessage((e as Error).message); }
    finally { setBusy(false); }
  };
  const restoreDocument = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!missingDocument || !restoreUpload) return;
    const data = new FormData();
    data.append('file', restoreUpload);
    await action(async () => {
      await api('/applications/' + missingDocument.id + '/documents/' + missingDocument.field + '/restore', 'POST', data);
      setMissingDocument(null);
      setRestoreUpload(null);
    });
  };
  const selectedCase = cases.find(c => c.id === selected?.id) || selected;
  const visibleCases = cases.filter(c => (!caseStatus || c.status === caseStatus) &&
    [String(c.id), '#' + String(c.id).padStart(4, '0'), c.applicant_name, c.address]
      .some(value => value.toLocaleLowerCase().includes(caseQuery.trim().toLocaleLowerCase())));
  const status = (s: string) => <span className={'status status-' + s}>{tr(labels[s] || s.replaceAll('_', ' '))}</span>;
  const choice = async (reviewId: number, decision: string) => action(async () => {
    await api('/reviews/' + reviewId + '/decision', 'POST', { decision, notes });
    setSelected(null);
  });
  const info = async (reviewId: number) => action(async () => {
    if (!notes.trim()) throw new Error('Enter your information request in the notes field.');
    await api('/reviews/' + reviewId + '/information-requests', 'POST', { question: notes }); setSelected(null);
  });
  const extendPermit = async (permitId: number) => action(() => api('/permits/' + permitId + '/extend', 'POST', {}));
  const reportConstructionStart = async (permitId: number) => action(() => api('/permits/' + permitId + '/construction-start', 'POST', {}));

  return <div className="shell">
    <aside className="sidebar" aria-label="Primary navigation">
      <div className="brand"><div className="brand-icon"><Building2 size={25} strokeWidth={2.3}/></div><div><strong>MuniPermit</strong><small>{tr("Municipal services portal")}</small></div></div>
      <div className="side-title">{tr("WORKSPACE")}</div>
      <button aria-current={tab === 'applications' ? 'page' : undefined} className={tab === 'applications' ? 'nav active' : 'nav'} onClick={() => setTab('applications')}><ClipboardCheck size={19}/> {tr('Applications')}</button>
      {account?.role === 'applicant' && <button aria-current={tab === 'new' ? 'page' : undefined} className={tab === 'new' ? 'nav active' : 'nav'} onClick={() => setTab('new')}><FilePlus2 size={19}/> {tr('New application')}</button>}
      {(account?.role === 'director' || account?.role === 'admin') && <button aria-current={tab === 'dashboard' ? 'page' : undefined} className={tab === 'dashboard' ? 'nav active' : 'nav'} onClick={() => setTab('dashboard')}><Landmark size={19}/> {tr('Director dashboard')}</button>}
      {account?.role === 'admin' && <button aria-current={tab === 'audit' ? 'page' : undefined} className={tab === 'audit' ? 'nav active' : 'nav'} onClick={() => setTab('audit')}><ShieldCheck size={19}/> {tr('Audit log')}</button>}
      {account && <button aria-current={tab === 'notifications' ? 'page' : undefined} className={tab === 'notifications' ? 'nav active' : 'nav'} onClick={() => setTab('notifications')}><Bell size={19}/> {tr('Notifications')} ({notices.length})</button>}
      <button aria-current={tab === 'public' ? 'page' : undefined} className={tab === 'public' ? 'nav active' : 'nav'} onClick={() => setTab('public')}><Search size={19}/> {tr('Public register')}</button>
      <div className="sidebar-bottom"><span className="small-tag">SE440 / CSP39</span><div className="side-help">Academic demonstration.<br/>Fictional municipal data only.</div></div>
    </aside>
    <main className="main">
      <header className="topbar">
        <div className="breadcrumb"><span className="breadcrumb-prefix">MUNIPERMIT <span>/</span></span> {tr(tab === 'new' ? 'New application' : tab === 'dashboard' ? 'Director dashboard' : tab === 'audit' ? 'Audit log' : tab === 'public' ? 'Public register' : tab === 'notifications' ? 'Notifications' : 'Applications')}</div>
        <div className="top-right">
          <button className="quiet" aria-label="Change language" onClick={() => setLanguage(language === 'en' ? 'ar' : 'en')}>{language === 'en' ? 'العربية' : 'English'}</button>
          {account ? <><span className="identity"><span className="avatar" aria-hidden="true">{account.username.slice(0, 1).toUpperCase()}</span><span className="identity-text"><strong>{account.username}</strong><small>{tr(roles[account.role] || account.role)}</small></span></span><button className="quiet" onClick={logout}><LogOut size={17}/> Sign out</button></> : <span className="identity"><LockKeyhole size={15}/> Secure access</span>}
        </div>
      </header>
      <div className="content">
        {!online && <div className="offline-banner" role="status">You are offline. Existing pages remain available, but live permit actions need a connection.</div>}
        <div className="mobile-intro"><span className="mobile-kicker">MUNI PERMIT · DIGITAL SERVICES</span><strong>{account ? tr(roles[account.role] || account.role) : tr("Municipal services portal")}</strong></div>
        {message && <div className="notice" role="alert">{message}<button onClick={() => setMessage('')}>×</button></div>}
        {!account && tab !== 'public' && <div className="auth-wrapper"><div className="auth-panel">
          <span className="eyebrow">{tr("MUNICIPAL BUILDING PERMITS")}</span>
          <h1>{tr(formMode === 'login' ? 'Welcome back' : 'Create applicant account')}</h1>
          <p>{tr("Manage building permits with transparent, coordinated departmental reviews.")}</p>
          <form onSubmit={e => { e.preventDefault(); action(async () => {
            if (formMode === 'login') await login();
            else {
              await api('/auth/register', 'POST', authValues);
              console.info('[MuniPermit] registration accepted; verification email requested');
              setFormMode('login');
            }
          }, false); }}>
            <label>{tr("Username")}<input required autoComplete="username" value={authValues.username} onChange={e => setAuthValues({ ...authValues, username: e.target.value })}/></label>
            {formMode === 'register' && <label>{tr("Email")}<input required type="email" value={authValues.email} onChange={e => setAuthValues({ ...authValues, email: e.target.value })}/></label>}
            <label>{tr("Password")}<input required type="password" minLength={formMode === 'register' ? 10 : 1} autoComplete={formMode === 'login' ? 'current-password' : 'new-password'} value={authValues.password} onChange={e => setAuthValues({ ...authValues, password: e.target.value })}/></label>
            <button disabled={busy || !online} className="primary full" type="submit">{tr(formMode === 'login' ? 'Sign in to portal' : 'Create account')}</button>
          </form>
          <button className="text-button" onClick={() => setFormMode(formMode === 'login' ? 'register' : 'login')}>{tr(formMode === 'login' ? 'New applicant? Create account' : 'Already registered? Sign in')}</button>
          <p className="footnote">{tr("Municipal staff accounts are provisioned by the administrator.")}</p>
        </div></div>}
        {account && tab === 'applications' && <>
          <div className="page-heading"><div><span className="eyebrow">{tr("CASE MANAGEMENT")}</span><h1>{tr("Applications")}</h1><p>{tr("Review submitted cases, approvals and permit progress.")}</p></div><button className="outline" onClick={loadData}><RefreshCw size={17}/> Refresh</button></div>
          <div className="summary"><div className="summary-card"><span><ClipboardCheck size={17}/>{tr("Total cases")}</span><strong>{cases.length}</strong><small>{tr('All applications')}</small></div><div className="summary-card"><span><RefreshCw size={17}/>{tr("In review")}</span><strong>{cases.filter(c => c.status === 'in_review').length}</strong><small>{tr('Under assessment')}</small></div><div className="summary-card"><span><ShieldCheck size={17}/>{tr("Approved")}</span><strong>{cases.filter(c => c.status === 'approved').length}</strong><small>{tr('Permits approved')}</small></div></div>
          <div className="workspace-grid"><div className="panel">
            <div className="panel-header"><h2>{tr("Application list")}</h2><span aria-live="polite">{visibleCases.length} {tr('visible')}</span></div>
            <div className="case-toolbar"><label className="case-search"><Search size={17} aria-hidden="true"/><input aria-label={tr('Search applications')} placeholder={tr('Search by case, name or address')} value={caseQuery} onChange={e => setCaseQuery(e.target.value)}/></label><select aria-label={tr('Filter by status')} value={caseStatus} onChange={e => setCaseStatus(e.target.value)}><option value="">{tr('All statuses')}</option>{Object.entries(labels).map(([value, label]) => <option key={value} value={value}>{tr(label)}</option>)}</select></div>
            {cases.length === 0 ? <div className="empty">No applications available. {account.role === 'applicant' ? 'Submit your first application to begin.' : 'Cases appear here after submission.'}</div> :
              visibleCases.length === 0 ? <div className="empty">{tr('No matching applications.')}<button className="text-button" onClick={() => { setCaseQuery(''); setCaseStatus(''); }}>{tr('Clear filters')}</button></div> : <div className="table-wrap"><table><thead><tr><th>{tr("CASE")}</th><th>{tr("ADDRESS")}</th><th>{tr("ZONE")}</th><th>{tr("STATUS")}</th><th>{tr("REVIEW DAYS")}</th></tr></thead><tbody>{visibleCases.map(c =>
                <tr key={c.id} tabIndex={0} role="button" aria-label={'View application ' + c.id} className={selectedCase?.id === c.id ? 'selected' : ''} onKeyDown={e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); setSelected(c); } }} onClick={() => setSelected(c)}><td><b>#{String(c.id).padStart(4, '0')}</b></td><td>{c.address}</td><td>{c.zone}</td><td>{status(c.status)}</td><td>{c.active_review_days}</td></tr>)}</tbody></table></div>}
          </div><div className="panel detail-panel"><div className="panel-header"><h2>{tr("Case details")}</h2></div>
            {!selectedCase ? <div className="empty">{tr("Select an application to view details and available actions.")}</div> : <>
              <div className="detail-top"><span className="eyebrow">APPLICATION #{selectedCase.id}</span>{status(selectedCase.status)}</div>
              <h3>{selectedCase.address}</h3>
              <div className="key-values"><div><span>{tr("Applicant")}</span><b>{selectedCase.applicant_name}</b></div><div><span>{tr("Zone / Floors")}</span><b>{selectedCase.zone} · {selectedCase.floors}</b></div><div><span>{tr("Floor area")}</span><b>{selectedCase.area} m²</b></div><div><span>{tr("Required fee")}</span><b>{selectedCase.fee} JOD</b></div><div><span>{tr("Payment status")}</span><b>{selectedCase.receipt ? (selectedCase.receipt.verified ? tr('Payment receipt verified') : tr('Receipt recorded — clerk verification pending')) : tr('No receipt recorded')}</b></div>{selectedCase.receipt && <div><span>{tr("Receipt reference")}</span><b className="receipt-reference">{selectedCase.receipt.reference}</b></div>}<div><span>{tr("Active review days")}</span><b>{selectedCase.active_review_days}</b></div></div>
              <p className="payment-note">{tr("Payment is recorded by receipt; online payment is outside this academic MVP.")}</p>
              
              <h4>{tr('Protected documents')}</h4>
              <div className="actions">
                {(['site_plan','structural_drawing','ownership_deed'] as const).map(field =>
                  <button disabled={busy} key={field} onClick={() => downloadDocument(selectedCase.id, field)}>
                    <Download size={14}/> {field.replaceAll('_', ' ')}
                  </button>
                )}
              </div>
              {account.role === 'applicant' && missingDocument?.id === selectedCase.id && <form className="restore-box" onSubmit={restoreDocument}>
                <strong>Restore missing {missingDocument.field.replaceAll('_', ' ')}</strong>
                <p>The previous upload is missing. Choose the original PDF or image to securely save it again. The application record will be kept unchanged.</p>
                <input type="file" aria-label="Replacement document" required accept=".pdf,.png,.jpg,.jpeg"
                  onChange={e => setRestoreUpload(e.target.files?.[0] || null)}/>
                <button className="primary" type="submit" disabled={busy || !online || !restoreUpload}>Restore file</button>
              </form>}
              {selectedCase.permit && <div className="permit-box"><b>Permit {selectedCase.permit.number}</b><small>Valid until {selectedCase.permit.expires_at.slice(0, 10)}</small></div>}
              <h4>{tr("Department reviews")}</h4>
              {selectedCase.reviews.map(r => <div className="review" key={r.id}><div><b>{r.department.toUpperCase()}</b><small>{r.decision}{r.notes ? ': ' + r.notes : ''}</small></div>
                {account.role === 'reviewer' && account.department === r.department && r.decision === 'pending' && selectedCase.status === 'in_review' &&
                  <div className="actions"><button disabled={busy} onClick={() => choice(r.id, 'approved')}>{tr("Approve")}</button><button disabled={busy} onClick={() => choice(r.id, 'conditional')}>{tr("Condition")}</button><button disabled={busy} onClick={() => choice(r.id, 'rejected')}>{tr("Reject")}</button><button disabled={busy} onClick={() => info(r.id)}>{tr("Request info")}</button></div>}</div>)}
              {(['reviewer', 'clerk', 'admin'].includes(account.role)) && <label className="case-notes">{tr("Notes / reason")}<textarea rows={3} dir="auto" value={notes} onChange={e => setNotes(e.target.value)} placeholder="Reason, conditions or requested information"/></label>}
              {account.role === 'applicant' && selectedCase.status === 'submitted' && !selectedCase.receipt?.verified && <form className="action-box receipt-form" onSubmit={e => { e.preventDefault(); action(async () => { await api('/applications/' + selectedCase.id + '/receipts', 'POST', { reference: reference.trim() }); setReference(''); }); }}><label>{tr("Payment receipt reference")}<input dir="auto" required maxLength={120} value={reference} onChange={e => setReference(e.target.value)} placeholder="e.g. DEMO-076"/></label><p className="receipt-help">{tr("Enter any non-empty receipt reference for this academic demo.")}</p><button type="submit" className="primary" disabled={busy || !reference.trim()}>{tr(selectedCase.receipt ? "Update receipt" : "Record receipt")}</button></form>}
              {(account.role === 'clerk' || account.role === 'admin') && selectedCase.status === 'submitted' && <div className="action-box clerk-gate"><strong>Clerk gate: verify payment and completeness before departmental review.</strong>{!selectedCase.receipt && <p className="receipt-help">{tr("Waiting for applicant to record a receipt.")}</p>}{selectedCase.receipt && !selectedCase.receipt.verified && <p className="receipt-help">{tr("Review the receipt reference, then verify payment.")}</p>}<div className="actions"><button disabled={busy || !selectedCase.receipt || selectedCase.receipt.verified} onClick={() => action(() => api('/applications/' + selectedCase.id + '/receipts/verify', 'POST', {}))}>{selectedCase.receipt?.verified ? tr("Payment receipt verified") : tr("Verify receipt")}</button><button disabled={busy} onClick={() => action(() => api('/applications/' + selectedCase.id + '/completeness', 'POST', { complete: false, notes }))}>{tr('Return incomplete')}</button><button className="primary" disabled={busy || !selectedCase.receipt?.verified} onClick={() => action(() => api('/applications/' + selectedCase.id + '/completeness', 'POST', { complete: true }))}>{tr("Approve completeness & send to departments")}</button></div></div>}
              {account.role === 'director' && selectedCase.status === 'in_review' && <button disabled={busy} className="primary full" onClick={() => action(() => api('/applications/' + selectedCase.id + '/issue', 'POST', {}))}>{tr("Issue permit (requires 3 approvals)")}</button>}
              {account.role === 'applicant' && selectedCase.permit && selectedCase.status === 'approved' && <div className="actions"><button disabled={busy || selectedCase.permit.extended} onClick={() => extendPermit(selectedCase.permit!.id)}>{tr('Extend by 6 months')}</button><button disabled={busy} onClick={() => reportConstructionStart(selectedCase.permit!.id)}>{tr('Report construction start')}</button></div>}
              {account.role === 'applicant' && selectedCase.status === 'info_requested' && <button className="primary" disabled={busy} onClick={() => action(async () => { const requests = await api<InformationRequest[]>('/applications/' + selectedCase.id + '/information-requests'); const item = requests.find(r => !r.replied_at); if (!item) throw new Error('No open information request.'); const response = prompt(item.question); if (response) await api('/information-requests/' + item.id + '/reply', 'POST', { response }); })}>{tr("Reply to information request")}</button>}
            </>}
          </div></div>
        </>}
        {account && tab === 'new' && <><div className="page-heading"><div><span className="eyebrow">{tr("RESIDENTIAL BUILDING PERMITS")}</span><h1>{tr("New application")}</h1><p>{tr("Complete the form and attach the three required documents.")}</p></div></div>
          <form className="panel form-panel" onSubmit={e => { e.preventDefault(); action(submit); }}>
            <div className="section-heading"><h2>{tr("Property information")}</h2><p>{tr("Zone A permits 4 floors, B permits 3 and C permits 2.")}</p></div>
            <div className="form-grid"><label className="span-two">{tr("Property address")}<input required value={application.address} onChange={e => setApplication({ ...application, address: e.target.value })} placeholder="Street, plot and district"/></label>
              <label>{tr("Municipal zone")}<select value={application.zone} onChange={e => setApplication({ ...application, zone: e.target.value })}>{['A','B','C'].map(z => <option key={z}>{z}</option>)}</select></label>
              <label>{tr("Number of floors")}<input type="number" required min="1" max={application.zone === 'A' ? 4 : application.zone === 'B' ? 3 : 2} value={application.floors} onChange={e => setApplication({ ...application, floors: e.target.value })}/></label>
              <label>{tr("Floor area (m²)")}<input type="number" min="1" step=".01" required value={application.area} onChange={e => setApplication({ ...application, area: e.target.value })}/></label></div>
            <div className="section-heading"><h2>{tr("Required documents")}</h2><p>{tr("Each document must be a PDF or image (maximum 10 MB).")}</p></div>
            <div className="form-grid">{([['site_plan','Site plan'],['structural_drawing','Structural drawings'],['ownership_deed','Ownership deed']] as const).map(([key,title]) => <label key={key}>{title}<input required type="file" accept=".pdf,.png,.jpg,.jpeg" onChange={e => setFiles({ ...files, [key]: e.target.files?.[0] || null })}/></label>)}</div>
            <div className="submit-row"><div><small>{tr("Calculated fee")}</small><strong>{Math.max(50, Number(application.area || 0) * 0.5).toFixed(2)} JOD</strong></div><button className="primary" disabled={busy || !online}>{tr("Submit application")}</button></div>
          </form></>}
        
        {account && tab === 'notifications' && <>
          <div className="page-heading"><div><span className="eyebrow">{tr('ACCOUNT NOTICES')}</span><h1>{tr('Notifications')}</h1><p>{tr('Application updates and service reminders')}</p></div><button className="outline" onClick={loadData}><RefreshCw size={17}/> {tr('Refresh')}</button></div>
          <div className="panel">{notices.length ? notices.map(n =>
            <div className="review" key={n.id}><div><b>{n.category.replaceAll('_',' ').toUpperCase()}</b><small>{n.message}</small></div><small>{new Date(n.created_at).toLocaleString(language === 'ar' ? 'ar-JO' : 'en-GB')}</small></div>
          ) : <div className="empty">{tr('No notifications available.')}</div>}</div>
        </>}
        {account && tab === 'dashboard' && <><div className="page-heading"><div><span className="eyebrow">{tr("EXECUTIVE OVERVIEW")}</span><h1>{tr("Director dashboard")}</h1><p>{tr("Real-time application status and review performance.")}</p></div></div>
          <div className="summary"><div className="summary-card"><span>{tr("Average active review days")}</span><strong>{metrics?.average_review_days ?? '—'}</strong></div><div className="summary-card"><span>{tr("Decided within 30 days")}</span><strong>{metrics?.decided_within_30_percent ?? 0}%</strong></div><div className="summary-card"><span>{tr("Total applications")}</span><strong>{cases.length}</strong></div></div>
          <div className="panel metrics-panel"><h2>{tr("Applications by state")}</h2>{metrics?.by_status.map(m => <div className="metric-row" key={m.status}><span>{tr(labels[m.status] || m.status)}</span><div className="bar-track"><div style={{ width: Math.max(3, m.count / Math.max(cases.length, 1) * 100) + '%' }}/></div><b>{m.count}</b></div>)}</div></>}
        {account?.role === 'admin' && tab === 'audit' && <><div className="page-heading"><div><span className="eyebrow">{tr('AUDIT & GOVERNANCE')}</span><h1>{tr('Audit log')}</h1><p>{tr('Trace application and permit actions.')}</p></div><button className="outline" onClick={loadData}><RefreshCw size={17}/> {tr('Refresh')}</button></div><div className="panel table-wrap"><table><thead><tr><th>ID</th><th>{tr('ACTION')}</th><th>{tr('CASE')}</th><th>{tr('ACTOR')}</th><th>{tr('DATE')}</th></tr></thead><tbody>{auditEntries.map(entry => <tr key={entry.id}><td>{entry.id}</td><td>{entry.action}</td><td>{entry.application_id ?? '—'}</td><td>{entry.actor_id ?? 'system'}</td><td>{new Date(entry.created_at).toLocaleString(language === 'ar' ? 'ar-JO' : 'en-GB')}</td></tr>)}</tbody></table>{auditEntries.length === 0 && <div className="empty">{tr('No audit entries available.')}</div>}</div></>}
        {tab === 'public' && <><div className="page-heading"><div><span className="eyebrow">{tr("TRANSPARENCY & TRUST")}</span><h1>{tr("Public permit register")}</h1><p>{tr("Verify issued building permits. Personal information is never displayed.")}</p></div><button className="outline" onClick={loadData}><RefreshCw size={17}/> Refresh</button></div>
          <div className="panel"><div className="panel-header"><h2>{tr("Issued permits")}</h2><span>{tr("Public records only")}</span></div><div className="table-wrap"><table><thead><tr><th>{tr("PERMIT NUMBER")}</th><th>{tr("LOCATION")}</th><th>{tr("ZONE")}</th><th>{tr("ISSUED")}</th><th>{tr("EXPIRES")}</th></tr></thead><tbody>{publicPermits.map(p => <tr key={p.number}><td><b>{p.number}</b></td><td>{p.address}</td><td>{p.zone}</td><td>{p.issued_at.slice(0, 10)}</td><td>{p.expires_at.slice(0, 10)}</td></tr>)}</tbody></table>{publicPermits.length === 0 && <div className="empty">{tr("No issued permits found.")}</div>}</div></div></>}
      </div>
    </main>
    <div className="app-utilities"><button type="button" aria-label="How to install MuniPermit" onClick={() => setInstallHelp(!installHelp)}>{installHelp ? "Close" : "Install app"}</button></div>
    {installHelp && <div className="install-help" role="dialog" aria-label="Install MuniPermit"><button type="button" className="install-close" onClick={() => setInstallHelp(false)} aria-label="Close installation instructions">×</button><h2>Install MuniPermit</h2><p><strong>iPhone Safari:</strong> Share → Add to Home Screen → Add.</p><p><strong>Android / Desktop:</strong> browser menu → Install app or Add to Home screen.</p><p>Open from your home screen for the standalone experience.</p></div>}
    {busy && <div className="busy-indicator" role="status" aria-live="polite"><span className="spinner"/> Processing request…</div>}
  </div>;
}
