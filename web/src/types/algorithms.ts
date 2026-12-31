/**
 * The Algorithms tab's contract with server/algorithms.py (mirrored by hand,
 * like the rest of types/). A candidate is a backtest cell kept as a library
 * entry; it is promoted by a passing paper trial or the owner's sign-off, and
 * published into config/live_profiles/.
 */
import type { LegacyLots } from "@/types/control";

export type AlgorithmStage = "candidate" | "paper_trial" | "promoted" | "published";

/** The promotion gate's verdict, or the owner's sign-off (manual). */
export interface Promotion {
  passed: boolean;
  manual?: boolean;
  failures: string[];
  /** Incident counters the trader did not journal for every session of the
   * trial: each fails it (their zeros are not evidence). */
  unmeasured?: string[];
  criteria?: Record<string, number>;
  record?: Record<string, number | string>;
  reason?: string;
  by?: string;
  at?: string;
  evaluated_at?: string;
  /** The window the evaluation counted (ISO times; `until` null while it runs). */
  window?: { from: string | null; until: string | null; state: TrialState };
}

/** pending: its switch is still queued; never_ran: the switch was rejected,
 * expired, superseded or cancelled; ended: another algorithm took the deployment. */
export type TrialState = "pending" | "running" | "ended" | "never_ran" | "unknown";

/** When the trial's algorithm actually traded its deployment: from its switch
 * being applied to the next algorithm change (server/algorithms.py _trial_window). */
export interface TrialWindow {
  state: TrialState;
  from: string | null;
  until: string | null;
  detail: string;
}

export interface Trial {
  deployment: string;
  /** Epoch seconds the trial was queued. */
  started_at: number;
  started: string;
  command: string | null;
  evaluation: Promotion | null;
  window?: TrialWindow;
}

/** The operator's own words about a candidate, kept in the library only. */
export interface CandidateNotes {
  text: string;
  updated_at: string;
  updated_by: string | null;
}

export interface Candidate {
  id: string;
  label: string;
  symbols: string[];
  strategy_id: string;
  strategy_params: Record<string, unknown>;
  step: number | null;
  profit_target: number | null;
  evidence: { backtest?: Record<string, string | number | null> };
  created_at: string;
  created_by: string;
  notes?: CandidateNotes | null;
  trial: Trial | null;
  promotion: Promotion | null;
  published?: { at: string; by: string };
  stage: AlgorithmStage;
  /** Paper deployments whose trader would take it (its own check, not the fund alone). */
  paper_deployments: string[];
  /** Paper deployments on its fund that would refuse it, with the trader's reason
   * (e.g. a sell that may sell below cost needs execution.allow_signal_exit). */
  paper_refused?: { deployment: string; reason: string }[];
  /** A composed candidate's halves; `loss` when its sell may sell below cost. */
  composition?: { buy: string; sell: string; loss: boolean };
}

export interface AlgorithmLibrary {
  candidates: Candidate[];
}

export interface CandidateRequest {
  run: string;
  ticker: string;
  cell: number;
  operator: string;
}

export interface TrialRequest {
  deployment: string;
  operator: string;
  legacy_lots: LegacyLots;
  timing: "now" | "next_session" | "when_flat";
}

/** One engine pick: the cell a stored run ranked first, for the tab's menu. */
export interface EnginePick {
  run: string;
  ticker: string;
  /** The cell's index in the run (an engine pick is always 0). */
  rank: number;
  name: string | null;
  model: string | null;
  grid: number | null;
  target: number | null;
  start: string | null;
  end: string | null;
  m: Record<string, number | null | undefined>;
  /** The id it is kept under, and whether it already is. */
  candidate_id: string;
  added: boolean;
}

/** GET /api/algorithms/picks. `funds` and `models` are the menu's options. */
export interface EnginePicks {
  total: number;
  funds: string[];
  models: string[];
  picks: EnginePick[];
}

export interface EnginePickQuery {
  ticker?: string;
  model?: string;
  name?: string;
  traded_only?: boolean;
  limit?: number;
}
