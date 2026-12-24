# Online Deployment — Vercel + Render + Neon (free-plan demo)

**Git repository:** gliiitchyyyy/munipermit-csp39. **Frontend:** Vercel (root `frontend`). **Backend:** Render free web service (root `backend`, Docker). **Database:** Neon free PostgreSQL. **Private uploaded files:** Cloudflare R2 S3-compatible object storage, or temporary disposable demo file storage only by explicitly setting `ALLOW_EPHEMERAL_DEMO_FILES=1`. Do **not** deploy genuine deeds/drawings using ephemeral storage.

## 1. Create Neon Postgres
Create a Free Neon project, copy the SSL-enabled pooled or direct `DATABASE_URL`, e.g. `postgresql://.../munipermit?sslmode=require`. Never commit credentials.

## 2. Create Render backend
Connect the existing GitHub repository and create a Docker Web Service with root directory `backend`, branch `phase2/mvp`, instance **Free**, and Dockerfile `./Dockerfile`. Alternatively import root `render.yaml` as a Blueprint and fill required secrets before deploying. Deploy migrations automatically on startup. Required production vars:
```
DJANGO_DEBUG=0
DJANGO_SECRET_KEY=<random string 32+ characters>
DATABASE_URL=<Neon SSL PostgreSQL URL>
DJANGO_ALLOWED_HOSTS=<hostname>.onrender.com
DJANGO_CORS_ORIGINS=https://<project>.vercel.app
FRONTEND_URL=https://<project>.vercel.app
OBJECT_STORAGE_BUCKET=<private R2 bucket>
OBJECT_STORAGE_ENDPOINT=https://<account>.r2.cloudflarestorage.com
OBJECT_STORAGE_ACCESS_KEY=<R2 access key>
OBJECT_STORAGE_SECRET_KEY=<R2 secret>
EMAIL_HOST=<approved SMTP provider>
EMAIL_PORT=2525
EMAIL_HOST_USER=<SMTP account>
EMAIL_HOST_PASSWORD=<SMTP password>
```
Render Free blocks SMTP outbound 25/465/587; use a compatible provider on supported port (e.g., 2525) or an HTTPS-based mail API, then verify a real test message. Do not claim applicant registration is operational until email delivery passes. If any object-storage variable is missing, do not deploy live. Setting `ALLOW_EPHEMERAL_DEMO_FILES=1` is **for fictional-data demonstrations only** and files disappear on service restart or spin-down.

## 3. Create Vercel frontend
Import the **same** GitHub repository, branch `phase2/mvp`, root directory `frontend`, framework Vite, build `npm run build`, output `dist`. Set `VITE_API_BASE_URL=https://<backend>.onrender.com`. Deploy. Use the real Vercel hostname in Render's `DJANGO_CORS_ORIGINS` and `FRONTEND_URL`, redeploy backend if hostname changes. Vercel TLS is automatic.

## 4. Online smoke checklist
- `GET https://<backend>/api/public/permits` returns HTTP 200 JSON.
- Open Vercel site and confirm API requests go to Render with no CORS errors.
- Register a fictional applicant and follow real emailed verification link (or preprovision disposable test accounts securely).
- Log in, submit fictional permit, upload three sample documents and record test receipt.
- Clerk verifies receipt and completeness, reviewers independently approve, director issues permit; public register excludes personal details.
- Backend logs show PostgreSQL migrations and no SECRET_KEY issues; tests and GitHub Actions pass.

## Constraints and operating notes
Render free spins down after idle and has ephemeral disks; Neon free has usage limits. Public demo is not production municipal infrastructure. Municipal OIDC SSO, real mail, records retention, and independent OWASP/WCAG audit remain open sponsor issues. The production code refuses an unconfigured persistent object store unless ephemeral demo is explicitly opted in.


## 5. Safe stage-account login for an online university discussion

For a fictional demonstration without a connected email provider, provision private stage accounts with Render environment variables:
```
MUNIPERMIT_DEMO_MODE=1
MUNIPERMIT_DEMO_PASSWORD=<unique password at least 12 characters, NOT committed to GitHub>
```
These accounts are created on backend start only with explicit opt-in. Remove `MUNIPERMIT_DEMO_MODE` immediately after the discussion. Real applicant registration requires real transactional email and verification.

**Provider access requirement:** Vercel, Render and Neon must be connected to ChatGPT before this assistant can create their resources. As of 24 December 2026 they are not connected. The GitHub connection alone cannot deploy the three services.
