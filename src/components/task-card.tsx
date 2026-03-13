"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

interface TaskCardProps {
  id: string;
  action: string;
  context: string;
  deadline: string | null;
  status: string;
  ambiguityFlag: boolean;
  createdAt: string;
}

export function TaskCard({
  id,
  action,
  context,
  deadline,
  status,
  ambiguityFlag,
  createdAt,
}: TaskCardProps) {
  const isOverdue = deadline && new Date(deadline) < new Date();
  
  const getStatusBadgeClass = () => {
    if (ambiguityFlag) return "text-amber-500 border-amber-500/50 bg-amber-500/10";
    if (isOverdue) return "text-destructive border-destructive/50 bg-destructive/10";
    return "text-teal-400 border-teal-400/50 bg-teal-400/10";
  };

  const getStatusLabel = () => {
    if (ambiguityFlag) return "Needs Clarification";
    if (isOverdue) return "Overdue";
    return status;
  };

  return (
    <Card className={cn("glass border-primary/20 bg-background/60")}>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">{action}</CardTitle>
        <Badge variant="outline" className={cn(getStatusBadgeClass())}>
          {getStatusLabel()}
        </Badge>
      </CardHeader>
      <CardContent className="space-y-2">
        {context && (
          <p className="text-sm text-foreground/60">{context}</p>
        )}
        <div className="flex items-center justify-between text-xs text-muted-foreground">
          <span>Created: {new Date(createdAt).toLocaleDateString()}</span>
          {deadline && (
            <span className={cn(isOverdue && "text-destructive font-medium")}>
              Due: {new Date(deadline).toLocaleString()}
            </span>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
