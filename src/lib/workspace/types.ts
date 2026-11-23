export type Decision = {
  id: string;
  category: string;
  issue: string;
  question: string;
  decision_owner: string | null;
  source_ids: string[];
};

export type Requirement = {
  id: string;
  statement: string;
  acceptance: string;
  status: "confirmed" | "proposed" | "blocked";
  source_ids: string[];
  decision_ids: string[];
};

export type Spec = {
  title: string;
  objective: string;
  in_scope: string[];
  out_of_scope: string[];
  requirements: Requirement[];
  raci: {
    requirement_id: string;
    responsible: string | null;
    accountable: string | null;
    consulted: string[];
    informed: string[];
  }[];
  milestones: {
    id: string;
    name: string;
    timing: string | null;
    exit_criteria: string;
    requirement_ids: string[];
    depends_on: string[];
    decision_ids: string[];
  }[];
  dependencies: {
    id: string;
    prerequisite: string;
    receiving_team: string | null;
    effect: string;
    requirement_ids: string[];
    source_ids: string[];
  }[];
  service_levels: {
    requirement_id: string;
    measure: string;
    target: string | null;
    source_ids: string[];
  }[];
  risks: {
    condition: string;
    effect: string;
    mitigation: string;
    decision_ids: string[];
  }[];
};

export type Change = {
  section: string;
  severity: "blocker" | "major" | "minor";
  defect: string;
  before: string | null;
  after: string | null;
};

type Usage = {
  duration_ms: number;
  input_tokens: number | null;
  output_tokens: number | null;
};

export type RunResult = {
  mode: "sample" | "live";
  delivery: {
    intake: {
      facts: { statement: string; source_id: string; quote: string }[];
      decisions: Decision[];
    };
    final: Spec;
  };
  excerpts: Record<string, { origin: string; text: string }>;
  draft: Spec | null;
  findings: Change[];
  qa: {
    passed: number;
    total: number;
    status: "review_required" | "decisions_pending" | "passed";
    checks: { name: string; passed: boolean }[];
  };
  telemetry: (Usage & {
    model_id: string;
    estimated_cost_usd: number | null;
    stages: (Usage & { label: string; id: string })[];
  }) | null;
};

export type Demo = {
  id: string;
  area: string;
  name: string;
  note: string;
  source: string;
  result: RunResult;
};

type Arm = {
  runs: number;
  valid_runs: number;
  schema_validity: number;
  requirement_completeness: number | null;
  ambiguity_detection: number | null;
  unsupported_assumption_rate: number | null;
  structural_qa_pass_rate: number | null;
  p50_latency_ms: number | null;
  p95_latency_ms: number | null;
  mean_cost_usd: number | null;
};

export type Scorecard = {
  status: "pending" | "incomplete" | "complete";
  case_count: number;
  domains: string[];
  suite_sha256: string;
  paired_cases: number;
  run_date?: string;
  model_id?: string;
  region?: string;
  sdk_version?: string;
  arms: { baseline: Arm; workflow: Arm } | null;
};
