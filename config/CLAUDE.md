# config/

Every file here is a `BacktestConfig` YAML (`engine/core/config.py`). Three
kinds live side by side — check which one before editing:

| Kind | Examples | `live.enabled` | Purpose |
|---|---|---|---|
| **Sweep** | `search_hf_*.yaml`, `sweep_5y*.yaml`, `probe_*.yaml`, `lotcap_test_*.yaml` | false/absent | a `grid`/`bayesian`/`random` search space for `research/run_hf_sweep.py` or `python cli.py search`/`backtest` |
| **Pinned champion** | `best_known_2026-08-24.yaml`, `ultimate_tqqq.yaml`, `daily_ultimate_tqqq.yaml`, `daily_ultimate_reserve_tqqq.yaml`, `daily_ultimate_governed_tqqq.yaml`, `soxl_champion.yaml` | false | a single-point config reproducing one specific best-known result — not a search space, don't add a grid to it |
| **Deployment** | `paper_aggressive.yaml`, `ultimate_paper.yaml`, `production.yaml`, `staging.yaml`, `staging_hf_local_reference.yaml` | **true** | drives `python cli.py live` and the compose trading services: `paper` → `paper_aggressive.yaml` (`.env`), `paper-ultimate` → `ultimate_paper.yaml` (`.env.ultimate`), `live` → `production.yaml` (`.env.production` + a passing `PromotionEvaluation`), `fidelity` → `fidelity_live.yaml` (copied from its `.example`; git-ignored and kept out of the image, it names the account; real money through the browser extension). Each must pass `live_algorithm.build_strategy`'s live rules (`tools/tests/test_compose_deployment.py`). Never sweep configs. |

Two more things live here that are not `BacktestConfig`s:

- `deployments.yaml` — the Live page's map of the deployments
  (`server/live_registry.py`): each one's config, ledger and control
  directory **as the `web` container sees them**, and -- for one whose
  config does not exist yet -- its `broker` (`alpaca` or `fidelity`), so the
  page can place it in its section and say how to set it up.
  `tools/tests/test_compose_deployment.py` holds it to `docker-compose.yml`.
  `deployments.local.yaml` beside it is this machine's own (git-ignored), read with it
  by `engine/core/deployments.py`: the paper accounts `tools/paper_account.py` adds, whose
  configs are `paper_accounts/<id>.yaml`, made from `paper_account.yaml.example`.
- `live_profiles/<id>.yaml` — the committed algorithms a deployment may
  switch to from the Live page (`research/strategies/live_profiles.py`):
  strategy, parameters, step and target, with the evidence behind them.
  Real money takes only a profile whose `evidence.promotion` names a
  passing paper promotion. `research/tests/test_live_profiles.py` requires
  every profile to trade on some deployment it fits.
  The Algorithms tab can publish one into this folder (it is the one folder `web` may write); the
  file lands uncommitted, for you to review and commit.
- `matrix/<name>.yaml` — buy × sell MATRIX configs for `python cli.py matrix`
  (`research/composition/matrix.py`): a `matrix:` section naming buy and sell
  policies, funds, `min_history_years` (never below 5, 10+ recommended) and an
  equal `trials_per_cell`, plus the `BacktestConfig` sections every cell is built
  from (no `strategy:`). Not `BacktestConfig`s themselves.
- `ml/<name>.yaml` — TRAINING configs for `python cli.py train`, by `kind`.
  `meta_label` (the default; `research/ml/meta_training.py`): a `base_config`
  (an `hf_local_reference` BacktestConfig with one step and one target, whose
  grid the model filters), the label's barriers, the walk-forward, LightGBM
  parameters and the sizing thresholds. `tft` (`research/ml/tft_training.py`):
  a `base_config` for the fund, grid, costs and fills, the encoder and
  horizon lengths, quantiles, the outside series, the TFT and trainer
  settings, `validation_start` and the `ml_tft` sizing. Not `BacktestConfig`s
  themselves; the trainer writes the `backtest.yaml` that runs the model.
  `tft_tqqq.yaml` / `tft_rsp.yaml` read price alone; `tft_*_inputs.yaml` are
  the same models reading the three outside series too
  (`tools/build_tft_inputs.py`). `tft_rsp.yaml`'s base is
  `hf_entry_gated_rsp.yaml`, the live RSP profile's algorithm as a
  single-point config.
- `proposed_profiles/<id>.yaml` — profiles kept for later that no committed
  deployment can trade yet (nothing loads this directory). Move one into
  `live_profiles/` once a deployment trading its symbol is committed.

What the Live page may do to a deployment is that deployment's own
`live.control` (`LiveControlConfig`): pausing buys is always allowed;
`resume_buys`, `enable_disable`, `algorithm_changes`, `ledger_reset` and
`risk_reports` (the nightly risk report, docs/daily_risk_report_plan.md) are
off unless granted, and real money is profiles-only with no ledger reset.
What a report does is the config's own `risk.overlay`: `mode: advisory`
(shown, archived, shadowed, nothing traded) on every deployment for now;
real money cannot be set to `enforce` until a lever passes its paper gate.

`fidelity_local.yaml.example` is a template for local Fidelity-broker
credentials — copy, don't edit in place, and never commit the real one.

`fidelity_live.yaml.example` is the deployment template for trading a
Fidelity account through the Fidelity Bridge extension (`live.broker:
fidelity`, real orders). Copy it to `fidelity_live.yaml`, which is
git-ignored because it names your account; its header walks through
setup. `tests/test_cli_live_fidelity.py` keeps the template valid.

## Naming tells you the axis under test

`probe_*.yaml` files are **controlled, single-variable probes** — e.g.
`probe_vol_scaling.yaml` sweeps only `vol_scale_exponent` with everything
else pinned at a prior sweep's best. `lotcap_test_*.yaml` differ only in
`risk.max_concurrent_lots`. Read the target file's own header comment for
its specific rationale before assuming what it isolates.

## Reproducing a result

[`docs/sweeps.md`'s Simulations run to date](../docs/sweeps.md#simulations-run-to-date)
table is the authoritative reproduction index: every config that has
actually been swept, the question it answered, the exact command, and
where its output CSV lives (or the commit it was recorded in, if the CSV
wasn't retained). Check there before re-running a sweep from scratch.

`live.step` / `live.profit_target` in a deployment config are **separate**
from a sweep's `grid.steps` / `grid.profit_targets` — the loop refuses to
start without them stated explicitly, on purpose (see
`README.md#configuration`).
