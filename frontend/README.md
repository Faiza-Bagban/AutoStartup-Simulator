# AutoStartup Simulator — Demo UI

A 3D animated demo front-end for the live presentation: type a one-line startup idea,
watch a 5-node agent swarm (CEO / CMO / CTO / CFO / Investor) light up in real time as the
LangGraph pipeline actually runs, then get a staggered reveal of the landing page, financials,
and investor Q&A.

## Stack

Next.js 16 (App Router, TypeScript) · `@react-three/fiber` + `@react-three/drei` +
`@react-three/postprocessing` (3D scene, bloom) · Framer Motion (screen transitions,
staggered reveals) · Zustand (pipeline/agent state) · Tailwind CSS v4.

## Running it

**Backend** (from the repo root, in the Python venv):

```powershell
python -m uvicorn backend.api.main:app --reload --port 8000
```

Needs `GROQ_API_KEY` and `TAVILY_API_KEY` in `.env` at the repo root for a real run (see
the root README) — without them the pipeline starts but the CMO-agent step fails fast
(`TAVILY_API_KEY not set`), which the UI surfaces as an error in the log panel rather than
hanging.

**Frontend**:

```powershell
cd frontend
npm install
npm run dev
```

Copy `.env.local.example` to `.env.local` if the backend isn't on `http://localhost:8000`:

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Open `http://localhost:3000`.

## How the live streaming works

`GET /run/stream?idea=...&category=...` (backend/api/main.py) is a Server-Sent Events
endpoint built on LangGraph's own `graph.stream(state, stream_mode="updates")` — it yields
one event per node as it *actually* finishes (real pipeline progress, not a simulated
timer). The frontend (`src/lib/api.ts` + `src/lib/store.ts`) opens an `EventSource`,
maps each completed graph node to one of the 5 visualized agents, and merges each event's
delta into a running result object — so by the time the `done` event arrives, the full
result (market data, MVP spec, landing page, financials, Q&A transcript) is already
assembled client-side, no second round-trip needed.

SSE was used directly rather than falling back to polling — `stream_mode="updates"` made
real per-node events straightforward enough that the polling fallback wasn't needed. The
transport is isolated behind `streamPipeline()` in `src/lib/api.ts`, so swapping in a
`/status/{run_id}` polling implementation later wouldn't touch the store or any screen
component.

## Known limitations

- **Category selection isn't threaded into the agents yet.** The UI's category selector
  is sent to `/run/stream`, but `backend/orchestration/graph.py`'s nodes call each agent's
  `run(idea)` without passing it through — every agent still auto-classifies via
  `classify_idea(idea)` internally. Wiring category end-to-end touches agent internals
  other teammates own, so it was left as-is; the request plumbing is there for whenever
  that's picked up.
- **No run history / multi-run state.** Starting a new run resets everything; there's no
  way to revisit a previous run's results.
- **CORS is hardcoded to `http://localhost:3000`** in `backend/api/main.py` — update
  `allow_origins` before deploying anywhere else.
- **WebGL fallback (`SwarmFallback2D`) is a simplified 2D version**, not a pixel-perfect
  match of the 3D scene — it exists so the demo never just breaks on unsupported hardware,
  not to be visually equivalent.
- Only manually tested with mocked LLM/search calls in this environment (no real
  `GROQ_API_KEY`/`TAVILY_API_KEY` available here) — `npm run build`, `npm run lint`, and a
  live SSE round-trip against the real backend were verified; a full happy-path run with
  real generated content was not.
