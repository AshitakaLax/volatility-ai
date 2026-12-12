# web/

React 19 + TypeScript + Tailwind v4 + shadcn/ui frontend for `server/`'s
FastAPI backend. Vite dev server + vitest.

```bash
cd web
npm install
npm run dev          # http://127.0.0.1:5173, proxies /api (incl. ws:true) to :8000
npm run typecheck     # tsc -b --noEmit
npm run lint          # eslint . --max-warnings 0
npm run test          # vitest run
npm run build          # tsc -b && vite build -> dist/ (mounted by server/app.py in prod)
```

## Structure

```
src/
├── App.tsx                # tab shell: "backtest" | "result" | "live" | "forecast" | "algorithms" | "ml" | "warehouse" — that order is deliberate;
│                          #   opens on Live, and the tab (and Live's deployment) is in the address: lib/nav.ts (#live/fidelity)
├── components/
│   ├── backtest/          # ParameterForm (+ CompositionEditor for the composed model: buy x sell, several of
│   │                      #   each = the matrix; lib/composition.ts)/ActiveRuns/ShardPanel/RunHistory live on "backtest";
│   │                      #   CompositionMatrix is a composed run's buy x sell heatmap; BacktestResult
│   │                      #   (AnnualPerformance -- each year's return and closing balance beside buy and hold (Fund.hold)
│   │                      #   from the equity curve, lib/annual.ts -- chart, trade log, sweep matrix, fund comparison) is the "result" tab
│   ├── live/               # LiveTab: what needs attention first (lib/attention.ts, also the browser tab's title and the
│   │                      #   deployment shown by default), DeploymentStrip (Alpaca and Fidelity sections), OverviewCard (fund,
│   │                      #   book, today's trades, what the trader will do next), FidelityPanel (the
│   │                      #   connection: verdict, ConnectionChain, what runs, Check connection,
│   │                      #   ConnectionTimeline -- lib/fidelity.ts), ControlBar (commands -> server/live_control.py),
│   │                      #   AlgorithmPanel, LivePriceChart (the TRADER's bars + its fills), TradesCard,
│   │                      #   LiveOrderLedger, PerformanceCard (realised profit by session beside the tracking service's
│   │                      #   shadow backtest -- lib/performance.ts), CommandLog, DeploymentHealth (trader's build), ActivityCard
│   │                      #   RiskReportPanel (paste, check and apply the nightly risk report -- lib/riskReport.ts; Check also keeps it
│   │                      #   in the forecast database, and ForecastChart charts each forecast against its close -- lib/forecastChart.ts)
│   │                      #   and RiskReportHistory,
│   ├── forecast/           # ForecastTab: the next session's report in force, its calendar (DayInputs' ComingSessions: FOMC, earnings,
│   │                      #   CPI, jobs, PPI, PCE), Generate (server/forecast_generator.py; lib/forecast.ts),
│   │                      #   ReportView (one report: the day's inputs -- DayInputs: its events, the FOMC / earnings factor, the
│   │                      #   market readings -- FanChart through a year, DistributionChart for one horizon, what came of
│   │                      #   each horizon, what it read; Keep, or hand it to Live's RiskReportPanel -- sessionStorage, taken
│   │                      #   once) and TrackRecord (every report kept, how often each horizon landed in its ranges) --
│   │                      #   server/risk_forecasts.py's .../reports and .../report; lib/forecastReview.ts
│   ├── algorithms/         # AlgorithmsTab: candidates -> paper trial -> promoted -> live profile (server/algorithms.py; lib/algorithms.ts)
│   ├── ml/                 # ModelInsights — reads server/ml_insights.py's read-only artifacts
│   ├── warehouse/          # WarehouseTab (polls server/warehouse_status.py): funds, sweeps, storage, server
│   └── ui/primitives.tsx  # shadcn/ui-style primitives
├── hooks/                  # useBacktestRun, useLiveState, useDeploymentFills, usePriceBars, useWebSocket, usePolled
├── lib/api.ts               # typed fetch wrappers — see below
├── lib/filters.ts, utils.ts # + their own .test.ts (vitest)
└── types/                   # backtest.ts, ml.ts, telemetry.ts, warehouse.ts — the contract with server/
```

## Conventions worth knowing before editing

- **`@/...` import alias** resolves to `src/` (`vite.config.ts` +
  `tsconfig.app.json`), required because shadcn/ui-generated code emits
  imports in that form — not optional style.
- **No base URL in `lib/api.ts`.** Everything goes through the Vite proxy
  in dev and the same-origin mount in prod, on purpose: introducing a base
  URL would make dev and prod differ exactly the way CORS bugs hide in.
  Don't add one to point at a different host — extend the proxy instead.
- **Dev server binds `127.0.0.1`, not `0.0.0.0`.** This UI renders account
  balances and positions; widening the bind is a deliberate act, matching
  `server/`'s own loopback default. Same reasoning, don't decouple them.
- **`/api` proxy carries `ws: true`.** Sockets live *under* `/api`
  (`/api/live/ws`, `/api/backtest/ws/{id}`), not at a separate `/ws` path —
  a naive separate proxy entry would 404 on the upgrade in a way that
  looks like a dead server, not a routing miss.
- **Light and dark both ship.** `index.css` carries the two palettes; `lib/theme.ts`
  follows the system unless the header's button chose one (kept in this
  browser). Colour a new component with the tokens (`text-foreground`,
  `bg-card`, `text-profit`), never a literal, and look at it in both.
- **Red means something is wrong.** `text-loss` on a figure every row has
  (a drawdown) or on a state that is a choice (a paper deployment left off)
  teaches the eye to skip it; what is wrong goes through `lib/attention.ts`.
- **The page must fit a phone.** Wide tables scroll inside their own card
  (`overflow-x-auto`); nothing may make the page itself wider than the screen.
- Types in `types/*.ts` mirror `server/`'s response shapes by hand — there
  is no shared schema generation, so a backend field rename needs a
  matching edit here. The wire omits what can be derived: a `Param` is
  expanded to a `ParamSpec` by `lib/strategyParams.ts` `paramSpec`, and a
  fill's unique key is `lib/filters.ts` `fillKey`.
- **Big data is queried, never downloaded.** Run History asks the server
  for one page of one fund (`api.historyQuery`, fund required); a report
  carries `fills_count` and the chart / trade log page fills through
  `hooks/useFills` (`GET /runs/{id}/fills`). Don't reintroduce a call that
  pulls every history row or every fill into the browser -- both are
  unbounded (history is uncapped; a busy run has ~850k fills).
