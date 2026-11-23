export const MAX_SOURCE_LENGTH = 25_000;
export const MAX_FOLLOWUP_LENGTH = 6_000;
export const MIN_SOURCE_LENGTH = 30;

export function workflowAvailable() {
  return Boolean(process.env.MOMENTUM_WORKFLOW_FUNCTION && process.env.MOMENTUM_WORKFLOW_ACCESS_CODE);
}
