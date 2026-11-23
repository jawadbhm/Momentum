import { InvokeCommand, LambdaClient } from "@aws-sdk/client-lambda";
import { awsCredentialsProvider } from "@vercel/oidc-aws-credentials-provider";
import { createHash, timingSafeEqual } from "node:crypto";
import { MAX_FOLLOWUP_LENGTH, MAX_SOURCE_LENGTH, MIN_SOURCE_LENGTH, workflowAvailable } from "@/lib/workspace/config";
import type { RunResult } from "@/lib/workspace/types";

export const runtime = "nodejs";
export const maxDuration = 165;

function error(message: string, status: number) {
  return Response.json({ error: message }, { status, headers: { "Cache-Control": "no-store" } });
}

function hash(value: string) {
  return createHash("sha256").update(value).digest();
}

export async function POST(request: Request) {
  const functionName = process.env.MOMENTUM_WORKFLOW_FUNCTION;
  const accessCode = process.env.MOMENTUM_WORKFLOW_ACCESS_CODE;
  if (!workflowAvailable() || !functionName || !accessCode) {
    return error("Live Bedrock runs are awaiting connection. Choose a sample to explore the workflow.", 503);
  }
  const supplied = request.headers.get("x-momentum-access-code") ?? "";
  if (!supplied || !timingSafeEqual(hash(supplied), hash(accessCode))) {
    return error("Enter a valid live-run access code.", 403);
  }

  let data: { source?: unknown; clarification?: unknown } | null;
  try {
    const body = await request.text();
    if (body.length > 200_000) return error("That request is too large. Shorten the input and try again.", 413);
    data = JSON.parse(body);
  } catch {
    return error("The request body must be valid JSON.", 400);
  }
  const source = typeof data?.source === "string" ? data.source.trim() : "";
  const clarification = typeof data?.clarification === "string" ? data.clarification.trim() : "";
  if (source.length < MIN_SOURCE_LENGTH || source.length > MAX_SOURCE_LENGTH || clarification.length > MAX_FOLLOWUP_LENGTH) {
    return error("Provide 30–25,000 characters of source text and up to 6,000 characters of follow-up.", 400);
  }

  const roleArn = process.env.AWS_ROLE_ARN;
  const client = new LambdaClient({
    region: process.env.MOMENTUM_WORKFLOW_REGION ?? "us-east-1",
    credentials: roleArn ? awsCredentialsProvider({ roleArn }) : undefined,
    maxAttempts: 1,
  });
  try {
    const response = await client.send(new InvokeCommand({
      FunctionName: functionName,
      Payload: Buffer.from(JSON.stringify({ source, clarification })),
    }), { abortSignal: AbortSignal.timeout(155_000) });
    if (response.FunctionError || !response.Payload) {
      return error("The workflow service could not return a draft. Try again.", 502);
    }
    const result = JSON.parse(Buffer.from(response.Payload).toString("utf8")) as RunResult & { error?: string };
    if (result.error || result.mode !== "live") {
      return error(result.error ?? "The workflow service could not return a draft. Try again.", 502);
    }
    return Response.json(result, { headers: { "Cache-Control": "no-store" } });
  } catch (exception) {
    console.error("Requirements workflow invocation failed", exception instanceof Error ? exception.name : "UnknownError");
    return error("The workflow service could not be reached. Try again.", 502);
  } finally {
    client.destroy();
  }
}
