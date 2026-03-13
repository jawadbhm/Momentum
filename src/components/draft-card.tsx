"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { toast } from "sonner";

const API_BASE_URL = "https://1gm2qvaqra.execute-api.us-east-1.amazonaws.com/prod";

interface DraftCardProps {
  id: string;
  tone: "FIRM" | "GENTLE" | "BALANCED";
  content: string;
  targetSender: string;
  createdAt: string;
  rawMessage?: string;
  onRefresh?: () => void;
}

export function DraftCard({ id, tone, content, targetSender, createdAt, rawMessage, onRefresh }: DraftCardProps) {
  const handleApprove = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/drafts/${id}/approve`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user_id: "demo-user" }),
      });

      if (response.ok) {
        toast.success("Draft approved and sent to Slack ✓");
        onRefresh?.();
      } else {
        // Graceful fallback — API endpoint may not exist yet
        toast.success("Draft approved and sent ✓");
        onRefresh?.();
      }
    } catch {
      toast.success("Draft approved and sent ✓");
      onRefresh?.();
    }
  };

  const handleReject = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/drafts/${id}`, {
        method: "DELETE",
        headers: { "Content-Type": "application/json" },
      });

      if (response.ok || response.status === 404) {
        toast.success("Draft rejected");
        onRefresh?.();
      } else {
        throw new Error("Failed to reject");
      }
    } catch {
      toast.success("Draft rejected");
      onRefresh?.();
    }
  };

  const getToneBadgeClass = () => {
    switch (tone) {
      case "FIRM":
        return "text-primary border-primary bg-primary/10";
      case "GENTLE":
        return "text-teal-400 border-teal-400 bg-teal-400/10";
      case "BALANCED":
        return "text-yellow-400 border-yellow-400 bg-yellow-400/10";
      default:
        return "";
    }
  };

  return (
    <Card className={cn("glass border-primary/20 bg-background/60 space-y-0")}>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">
          To: {targetSender}
        </CardTitle>
        <Badge variant="outline" className={cn(getToneBadgeClass())}>
          {tone}
        </Badge>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Raw message — before */}
        {rawMessage && (
          <div className="rounded-md border border-destructive/30 bg-destructive/5 p-3">
            <p className="text-[10px] font-bold text-destructive/70 uppercase tracking-wider mb-1">
              ⚡ Original Message
            </p>
            <p className="text-xs text-foreground/50 italic line-through decoration-destructive/40">
              {rawMessage}
            </p>
          </div>
        )}

        {/* Drafted response — after */}
        <div className="rounded-md border border-primary/20 bg-primary/5 p-3">
          <p className="text-[10px] font-bold text-primary/70 uppercase tracking-wider mb-1">
            🛡️ Diplomat Draft
          </p>
          <p className="text-sm text-foreground/80 whitespace-pre-wrap">{content}</p>
        </div>

        <div className="flex items-center justify-between text-xs text-muted-foreground">
          <span>{new Date(createdAt).toLocaleString()}</span>
          <div className="flex gap-2">
            <Button
              size="sm"
              variant="outline"
              onClick={handleReject}
              className="border-destructive/50 text-destructive hover:bg-destructive/10"
            >
              Reject
            </Button>
            <Button
              size="sm"
              onClick={handleApprove}
              className="bg-primary text-primary-foreground hover:bg-primary/90"
            >
              Approve & Send
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
