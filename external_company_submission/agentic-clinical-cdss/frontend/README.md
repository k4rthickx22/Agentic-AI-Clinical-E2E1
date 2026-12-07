# Agentic AI Clinical Decision Support System — Frontend

Next.js 16 + React 19 + TypeScript + Tailwind v4 frontend for the Agentic AI Clinical
Decision Support backend. Matches the `app/`, `components/`, `hooks/`, `lib/`,
`services/` structure of your existing `Agentic-AI-Clinical-E2E1/frontend` project, with
shadcn/ui-style components (`components.json` included).

## 1. Setup

```bash
cd cdss-frontend
npm install
cp .env.local.example .env.local   # set NEXT_PUBLIC_API_BASE if backend isn't on :8000
```

## 2. Run

```bash
npm run dev       # http://localhost:3000
```

Make sure the backend (`cdss-backend`) is running on port 8000 first — see its own
README. CORS on the backend is already open (`allow_origins=["*"]`), so no extra config
needed for local dev.

## 3. What's built

| Route | Purpose |
|---|---|
| `/` | Symptom Checker — form, EN/தமிழ்/हिन्दी selector, full result panel (diagnosis, severity badge, treatment, safety warnings, follow-up questions, PDF download, voice playback) |
| `/history` | Signed-in user's saved consultations |
| `/dashboard` | Analytics: total consultations, top predicted conditions, safety-action breakdown, chatbot usage |
| (floating widget, all pages) | Dr. MedAI chatbot |

**Structure:**
- `components/ui/` — hand-built shadcn-style primitives (Button, Card, Input, Textarea,
  Label, Badge, Dialog) using `class-variance-authority` + Radix — same conventions your
  `components.json` (style: new-york) implies, so `npx shadcn add <component>` will drop
  new components in alongside these without conflict.
- `services/` — one file per backend resource (`authService`, `consultService`,
  `chatService`, `analyticsService`), all going through `lib/api.ts`'s typed fetch
  wrapper.
- `hooks/useAuth.tsx` — auth context (JWT persisted in localStorage), wraps the whole
  app in `app/layout.tsx`.
- `lib/types.ts` — TypeScript types mirroring the backend's Pydantic response shapes
  exactly (verified field-by-field against live backend responses during this build).

## 4. Verified before handoff

- `npx tsc --noEmit` — clean
- `npm run build` — production build succeeds, all routes static-generate
- `npm run lint` — clean
- `npm run start` — booted and served 200 on `/`, `/dashboard`, `/history`
- Every API response shape (`/consult`, `/auth/signup`, `/consult/authenticated`,
  `/consult/history`, `/analytics/summary`) was hit against the real backend and
  diffed key-by-key against the TypeScript types in `lib/types.ts` — all match.

## 5. Next steps / not done yet

- No automated browser (Playwright) click-through was run in this environment (no
  browser binary available) — the build/type/contract verification above is strong but
  not a substitute for opening it in an actual browser once.
- Merge this into your existing `Agentic-AI-Clinical-E2E1` repo: this was built fresh
  rather than editing your real repo (I only have a folder screenshot of it, not its
  contents) — diff/copy the pieces you want in.
- Docker/deployment config, production env vars, HTTPS.
- `node_modules/` is excluded from the zip (too large) — run `npm install` after
  extracting.
