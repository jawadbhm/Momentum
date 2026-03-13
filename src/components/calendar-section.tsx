"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

interface WorkBlock {
    task_id: string;
    action: string;
    hard_deadline: string | null;
    status: string;
    created_at: string;
}

interface CalendarSectionProps {
    tasks: WorkBlock[];
}

const DAYS = ["MON", "TUE", "WED", "THU", "FRI"];
const TIME_SLOTS = ["9:00", "9:15", "9:30", "9:45", "10:00", "10:15", "10:30", "10:45", "11:00"];

const BLOCK_COLORS = [
    "bg-primary/20 border-primary/40 text-primary",
    "bg-teal-500/20 border-teal-500/40 text-teal-400",
    "bg-violet-500/20 border-violet-500/40 text-violet-400",
    "bg-amber-500/20 border-amber-500/40 text-amber-400",
    "bg-rose-500/20 border-rose-500/40 text-rose-400",
];

export function CalendarSection({ tasks }: CalendarSectionProps) {
    // Distribute tasks across days for visual layout
    const tasksByDay: WorkBlock[][] = [[], [], [], [], []];
    tasks.forEach((task, i) => {
        tasksByDay[i % 5].push(task);
    });

    return (
        <Card className="glass border-primary/20 bg-background/60">
            <CardHeader>
                <div className="flex items-center justify-between">
                    <CardTitle className="text-lg">Work Blocks</CardTitle>
                    <Badge variant="outline" className="text-primary border-primary/40 text-xs">
                        ⚡ Architect Agent
                    </Badge>
                </div>
                <p className="text-xs text-muted-foreground">
                    15-minute deep-work blocks scheduled by the Architect Agent
                </p>
            </CardHeader>
            <CardContent>
                {tasks.length === 0 ? (
                    <div className="text-center py-8 text-muted-foreground">
                        <p className="text-sm">No work blocks scheduled yet.</p>
                        <p className="text-xs mt-1">Send a clear task to Slack to see blocks appear here.</p>
                    </div>
                ) : (
                    <div className="grid grid-cols-5 gap-2">
                        {DAYS.map((day, dayIndex) => (
                            <div key={day} className="space-y-2">
                                <p className="text-center text-[10px] font-black text-muted-foreground tracking-widest">{day}</p>
                                <div className="space-y-1 min-h-[120px] rounded-lg border border-white/5 bg-white/[0.01] p-2">
                                    {tasksByDay[dayIndex].map((task, i) => (
                                        <div
                                            key={task.task_id}
                                            className={cn(
                                                "rounded-md border p-2 text-[9px] font-semibold leading-tight",
                                                BLOCK_COLORS[i % BLOCK_COLORS.length]
                                            )}
                                        >
                                            <p className="text-[8px] font-black opacity-60 mb-0.5">15 min block</p>
                                            <p className="truncate">{task.action}</p>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </CardContent>
        </Card>
    );
}
