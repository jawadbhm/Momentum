import type { RunResult } from "./types";

export const QA_STATUS = {
  review_required: "QA review required",
  decisions_pending: "Decisions pending",
  passed: "QA passed",
};

export const pending = "To confirm";

function csvCell(value: string) {
  const sanitized = /^[\s\uFEFF]*[=+\-@]/u.test(value) || /^[\t\r\n]/u.test(value) ? "'" + value : value;
  return '"' + sanitized.replaceAll('"', '""') + '"';
}

export function toCsv(result: RunResult) {
  const { final } = result.delivery;
  const columns = [
    "Summary", "Issue Type", "Description", "Labels", "Requirement ID", "Requirement Status",
    "Responsible", "Accountable", "Milestones", "Milestone Timing", "Dependencies",
    "Decision IDs", "Source IDs", "Package Status", "Run Type",
  ];
  const rows = final.requirements.map((requirement) => {
    const roles = final.raci.find((row) => row.requirement_id === requirement.id);
    const milestones = final.milestones.filter((item) => item.requirement_ids.includes(requirement.id));
    const dependencies = final.dependencies.filter((item) => item.requirement_ids.includes(requirement.id));
    return [
      requirement.statement.replace(/\s+/g, " ").slice(0, 250), "Task",
      `Requirement: ${requirement.statement}\nAcceptance: ${requirement.acceptance}`,
      "momentum-requirements", requirement.id, requirement.status,
      roles?.responsible ?? pending, roles?.accountable ?? pending,
      milestones.map((item) => `${item.id} ${item.name}`).join(" / "),
      milestones.map((item) => item.timing ?? pending).join(" / "),
      dependencies.map((item) => `${item.id} ${item.prerequisite}`).join(" / "),
      requirement.decision_ids.join(", "),
      requirement.source_ids.join(", "),
      QA_STATUS[result.qa.status],
      result.mode === "sample" ? "Illustrative sample" : "Live Bedrock run",
    ];
  });
  return [columns, ...rows].map((row) => row.map(csvCell).join(",")).join("\r\n") + "\r\n";
}

function md(text: string | null) {
  return (text ?? pending).replace(/[\r\n]+/g, " ").replace(/[\\`*_[\]<>|]/g, "\\$&");
}

function table(head: string[], rows: (string | null)[][]) {
  if (!rows.length) return "None recorded.\n";
  const line = (cells: (string | null)[]) => "| " + cells.map(md).join(" | ") + " |";
  return [
    line(head),
    "| " + head.map(() => "---").join(" | ") + " |",
    ...rows.map(line),
    "",
  ].join("\n");
}

function list(values: string[]) {
  return values.length ? values.map((value) => "- " + md(value)).join("\n") : "None recorded.";
}

export function toMarkdown(result: RunResult) {
  const { final, intake } = result.delivery;
  return [
    `# ${md(final.title)}`,
    `**Status** — ${QA_STATUS[result.qa.status]} · ${result.mode === "sample" ? "Illustrative sample" : "Live Bedrock run"}`,
    `## Business objective\n\n${md(final.objective)}`,
    `## In scope\n\n${list(final.in_scope)}`,
    `## Out of scope\n\n${list(final.out_of_scope)}`,
    "## Business and functional requirements",
    table(["ID", "Requirement", "Acceptance", "Status", "Evidence", "Decisions"], final.requirements.map((row) =>
      [row.id, row.statement, row.acceptance, row.status, row.source_ids.join(", "), row.decision_ids.join(", ")])),
    "## RACI",
    table(["ID", "Responsible", "Accountable", "Consulted", "Informed"], final.raci.map((row) =>
      [row.requirement_id, row.responsible, row.accountable, row.consulted.join(", "), row.informed.join(", ")])),
    "## Milestones",
    table(["ID", "Milestone", "Target", "Exit criteria", "Predecessors", "Requirements", "Decisions"], final.milestones.map((row) =>
      [row.id, row.name, row.timing, row.exit_criteria, row.depends_on.join(", "), row.requirement_ids.join(", "), row.decision_ids.join(", ")])),
    "## Cross-functional dependencies",
    table(["ID", "Prerequisite", "Receiving team", "Effect", "Requirements", "Evidence"], final.dependencies.map((row) =>
      [row.id, row.prerequisite, row.receiving_team, row.effect, row.requirement_ids.join(", "), row.source_ids.join(", ")])),
    "## Service levels",
    table(["Requirement", "Metric", "Target", "Evidence"], final.service_levels.map((row) =>
      [row.requirement_id, row.measure, row.target, row.source_ids.join(", ")])),
    "## Risks",
    table(["Condition", "Effect", "Mitigation", "Decisions"], final.risks.map((row) =>
      [row.condition, row.effect, row.mitigation, row.decision_ids.join(", ")])),
    "## Open decisions",
    table(["ID", "Category", "Issue", "Question", "Decision owner", "Evidence"], intake.decisions.map((row) =>
      [row.id, row.category, row.issue, row.question, row.decision_owner, row.source_ids.join(", ")])),
    "## Source excerpts",
    list(Object.entries(result.excerpts).map(([id, excerpt]) => `${id} (${excerpt.origin}) — ${excerpt.text}`)),
    "",
  ].join("\n\n");
}

export function saveDownload(file: string, body: string, mime: string) {
  const url = URL.createObjectURL(new Blob([body], { type: mime }));
  const link = document.createElement("a");
  link.href = url;
  link.download = file;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1_000);
}
