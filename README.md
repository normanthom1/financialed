# FinEd Studio

A two-in-one MVP for the **NZ Y1–10 financial education** strand (gazetted 2026,
required 2027):

- **For teachers** — draft a curriculum-aligned lesson plan (intentions, success
  criteria, outline, worksheet, exit ticket, te reo glossary, suggested free
  providers) in under a minute, via Groq.
- **For principals** — a coverage heatmap and printable term report,
  automatically built from the lessons teachers already make.

> ⚠️ **Preview build.** The curriculum strand structure is a reasonable
> preview based on the published topic descriptions. It will be swapped for the
> gazetted codes when the Ministry publishes them.

---

## Stack

- Django 5.2 LTS · SQLite
- HTMX 2 + Alpine 3 + Tailwind 3 (Play CDN) — no Node toolchain required for MVP
- django-allauth (email/password)
- Groq (`llama-3.3-70b-versatile`) via the official `groq` Python SDK
- pytest + pytest-django

For design decisions and the upgrade path off the CDN, see [`DESIGN.md`](DESIGN.md).

---

## Quick start

```powershell
# from C:\Users\tomrn\repos\finance_ed

# 1. activate the venv
.\.venv\Scripts\Activate.ps1

# 2. copy env template and add your Groq key
Copy-Item .env.example .env
# then edit .env and set GROQ_API_KEY=gsk_...

# 3. migrate (already done once; re-run after any model change)
python manage.py migrate

# 4. seed the curriculum (idempotent)
python manage.py load_curriculum

# 5. seed a demo school + classes + 4 demo lessons (for a meaningful heatmap)
python manage.py seed_demo

# 6. create a superuser if you want admin access
python manage.py createsuperuser

# 7. run
python manage.py runserver
```

Visit http://127.0.0.1:8000/.

### Demo accounts

After `seed_demo`:

| Role | Email | Password |
|---|---|---|
| Principal | `principal@demo.finedstudio.test` | `demopassword` |
| Teacher 1 | `teacher.one@demo.finedstudio.test` | `demopassword` |
| Teacher 2 | `teacher.two@demo.finedstudio.test` | `demopassword` |

Sign in as the principal and visit **Coverage** in the header to see the heatmap
populated with the seeded lessons. Sign in as a teacher to plan a new lesson —
this will hit Groq for real.

---

## What's in the box

| Path | What |
|---|---|
| `accounts/` | `User`, `School`, `SchoolClass`, `Invite` models; principal coverage views |
| `curriculum/` | `Strand`, `Objective` models; `load_curriculum` fixture loader |
| `lessons/` | `Lesson` model, the create/generate/view/list/print flow, Groq service |
| `templates/` | All templates. Edit these to change the UI. |
| `DESIGN.md` | The design system spec |
| `conftest.py` | pytest fixtures |

---

## Useful commands

```powershell
# tests
python -m pytest

# refresh the curriculum seed
python manage.py load_curriculum

# wipe and re-seed the demo
python manage.py seed_demo --reset

# format / lint
python -m ruff check .
python -m ruff format .

# Django admin
python manage.py createsuperuser
# then visit /admin/
```

---

## Pragmatic MVP deviations from the original spec

These were chosen to keep the project runnable on Windows in one session.
Each has a documented swap path:

1. **Tailwind via Play CDN (v3)** rather than `django-tailwind` + Node.
   Production: install the standalone Tailwind CLI binary or `django-tailwind`,
   move the inline config from `templates/base.html` to `tailwind.config.js`.
2. **Browser print-to-PDF** rather than server-side WeasyPrint. WeasyPrint on
   Windows needs GTK runtime; on Linux containers it's fine. Production: add
   `weasyprint`, render the existing print templates to PDF and serve as a
   download.
3. **Sync generation** rather than HTMX SSE streaming. Groq is fast enough
   (~1–3 s) that a clean loading state is enough. If your model latency grows,
   switch the generate view to a Server-Sent Events response and use
   `hx-ext="sse"` on the client.
4. **Django 5.2 LTS** rather than 6.0 — django-allauth's 6.0 support is still
   settling. Swap by bumping `requirements.txt` once you've verified your
   third-party deps are 6.x-clean.

---

## Roadmap (after MVP)

- Stripe payments (currently a paywall placeholder after 3 free generations)
- Google SSO via allauth
- Real-time streaming generation (HTMX SSE)
- Per-class drilldown in the principal report
- Bilingual UI (currently only the te reo glossary in lesson output is bilingual)
- Hook into Tāhūrangi resource map once available
