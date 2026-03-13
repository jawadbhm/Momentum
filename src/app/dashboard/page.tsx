"use client";

import React, { useEffect, useState } from "react";
import { Inbox, CheckSquare, Calendar, Settings, Activity } from "lucide-react";
import { cn } from "@/lib/utils";
import { toast } from "sonner";

const API_BASE_URL = "https://1gm2qvaqra.execute-api.us-east-1.amazonaws.com/prod";
const USER_ID = "demo-user";

interface Draft {
  draft_id: string;
  target_sender: string;
  body: string;
  tone_mode: "FIRM" | "GENTLE" | "BALANCED";
  status: string;
  created_at: string;
  raw_message?: string;
}

interface Task {
  task_id: string;
  action: string;
  context: string;
  hard_deadline: string | null;
  status: string;
  ambiguity_flag: boolean;
  created_at: string;
  raw_message?: string;
}

interface Profile {
  focus_mode: "pomodoro" | "deep_work";
  tone_preference: string;
  auto_send: boolean;
  adhd_mode: boolean;
  timezone: string;
  calendar_provider: string;
}

type NavSection = "inbox" | "drafts" | "tasks" | "calendar" | "profile";

// ─── Sidebar ─────────────────────────────────────────────────────────────────
function Sidebar({
  active,
  onNavigate,
  onStartDemo,
  onStartTaskDemo,
  isDemoRunning,
}: {
  active: NavSection;
  onNavigate: (s: NavSection) => void;
  onStartDemo: () => void;
  onStartTaskDemo: () => void;
  isDemoRunning: boolean;
}) {
  const items: { id: NavSection; label: string; icon: React.ElementType }[] = [
    { id: "inbox", label: "Inbox", icon: Inbox },
    { id: "drafts", label: "Drafts", icon: Activity },
    { id: "tasks", label: "Tasks", icon: CheckSquare },
    { id: "calendar", label: "Calendar", icon: Calendar },
    { id: "profile", label: "Profile", icon: Settings },
  ];

  return (
    <aside className={cn(
      "fixed left-0 top-0 w-52 h-screen border-r flex flex-col py-6 px-4 z-40",
      "bg-sidebar border-sidebar-border overflow-y-auto"
    )}>
      {/* Logo */}
      <div className="flex items-center gap-2 mb-10 px-2">
        <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
          <span className="text-white text-[10px] font-black">M</span>
        </div>
        <span className="text-xs font-bold tracking-[0.2em] uppercase text-sidebar-foreground">
          Momentum
        </span>
      </div>

      {/* Demo Trigger Buttons */}
      <div className="mb-6 space-y-2">
        <button
          onClick={onStartDemo}
          disabled={isDemoRunning}
          className={cn(
            "w-full px-4 py-3 rounded-lg font-semibold text-sm text-white transition-all duration-300",
            "bg-gradient-to-r from-rose-600 to-red-600",
            "hover:from-rose-500 hover:to-red-500",
            "disabled:opacity-50 disabled:cursor-not-allowed",
            !isDemoRunning && "animate-pulse"
          )}
        >
          ⚡ SIMULATE CRISIS
        </button>
        
        <button
          onClick={onStartTaskDemo}
          disabled={isDemoRunning}
          className={cn(
            "w-full px-4 py-3 rounded-lg font-semibold text-sm text-white transition-all duration-300",
            "bg-gradient-to-r from-emerald-600 to-green-600",
            "hover:from-emerald-500 hover:to-green-500",
            "disabled:opacity-50 disabled:cursor-not-allowed",
            !isDemoRunning && "animate-pulse"
          )}
        >
          📋 SIMULATE TASK
        </button>
      </div>

      {/* Nav */}
      <nav className="flex flex-col gap-1">
        {items.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => onNavigate(id)}
            className={cn(
              "flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 text-left",
              active === id
                ? "bg-sidebar-accent text-sidebar-accent-foreground border border-sidebar-primary/40"
                : "text-sidebar-foreground/60 hover:text-sidebar-foreground hover:bg-sidebar-accent/50"
            )}
          >
            <Icon size={16} className={active === id ? "text-sidebar-primary" : ""} />
            {label}
          </button>
        ))}
      </nav>
    </aside>
  );
}

// ─── Status Badge ─────────────────────────────────────────────────────────────
function StatusBadge({ type }: { type: "decoded" | "shielded" | "pending" }) {
  if (type === "decoded") {
    return (
      <span className="inline-flex items-center gap-1 px-3 py-1 rounded-md bg-emerald-900/60 border border-emerald-500/40 text-emerald-400 text-[10px] font-bold tracking-wider uppercase">
        DECODED ✓
      </span>
    );
  }
  if (type === "shielded") {
    return (
      <span className="inline-flex items-center gap-1 px-3 py-1 rounded-md bg-blue-900/60 border border-blue-500/40 text-blue-300 text-[10px] font-bold tracking-wider uppercase">
        SHIELDED 🔒
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-3 py-1 rounded-md bg-yellow-900/60 border border-yellow-500/40 text-yellow-400 text-[10px] font-bold tracking-wider uppercase">
      PENDING
    </span>
  );
}

// ─── Inbox Row Card ───────────────────────────────────────────────────────────
function InboxCard({
  rawInput,
  decodedTask,
  badgeType,
  sender,
  isProcessing,
  processingStep,
}: {
  rawInput: string;
  decodedTask: string;
  badgeType: "decoded" | "shielded" | "pending";
  sender?: string;
  isProcessing?: boolean;
  processingStep?: "decoder" | "architect" | "diplomat" | null;
}) {
  const getProcessingText = () => {
    switch (processingStep) {
      case "decoder":
        return "[DECODER: Neutralizing hostility...]";
      case "architect":
        return "[ARCHITECT: Calculating cognitive load...]";
      case "diplomat":
        return "[DIPLOMAT: Scripting professional boundary...]";
      default:
        return "[PROCESSING...]";
    }
  };

  return (
    <div className="relative flex items-center gap-6 bg-card border border-border rounded-xl px-8 py-5 hover:border-primary/20 hover:bg-accent transition-all duration-1000 ease-in-out">
      {/* Processing Overlay */}
      {isProcessing && (
        <div className="absolute inset-0 bg-primary/20 backdrop-blur-sm rounded-xl flex items-center justify-center z-10 animate-pulse">
          <div className="text-primary font-bold text-sm tracking-wider uppercase">
            {getProcessingText()}
          </div>
        </div>
      )}

      {/* Sender (if demo) */}
      {sender && (
        <div className="absolute -top-3 left-6 px-3 py-1 bg-rose-600/80 rounded-md">
          <span className="text-[9px] text-white font-bold uppercase tracking-wider">
            SENDER: {sender}
          </span>
        </div>
      )}

      {/* Raw Input */}
      <div className="w-[38%]">
        <p className="text-[9px] text-muted-foreground uppercase tracking-widest font-semibold mb-1.5">Raw Input</p>
        <p className="text-muted-foreground text-sm italic line-through decoration-muted-foreground/50">
          &ldquo;{rawInput}&rdquo;
        </p>
      </div>

      {/* Arrow */}
      <div className="flex-shrink-0 text-muted-foreground text-base select-none">→</div>

      {/* Decoded Task */}
      <div className="flex-1 min-w-0">
        <p className="text-[9px] text-muted-foreground uppercase tracking-widest font-semibold mb-1.5">Decoded Task</p>
        <p className="text-foreground font-semibold text-sm">{decodedTask}</p>
      </div>

      {/* Badge */}
      <div className="flex-shrink-0">
        <StatusBadge type={badgeType} />
      </div>
    </div>
  );
}

// ─── Decoded Inbox Section ────────────────────────────────────────────────────
function DecodedInboxSection({ 
  drafts, 
  tasks, 
  loading, 
  demoItem, 
  isProcessing, 
  processingStep 
}: { 
  drafts: Draft[]; 
  tasks: Task[]; 
  loading: boolean;
  demoItem?: any;
  isProcessing?: boolean;
  processingStep?: "decoder" | "architect" | "diplomat" | null;
}) {
  // Build items from tasks (decoded) and drafts (shielded)
  const inboxItems: { id: string; rawInput: string; decodedTask: string; badge: "decoded" | "shielded" | "pending"; sender?: string }[] = [];

  // Add demo item first if present
  if (demoItem) {
    inboxItems.push(demoItem);
  }

  tasks.forEach((t) => {
    inboxItems.push({
      id: t.task_id,
      rawInput: t.context || "Incoming message",
      decodedTask: t.action,
      badge: t.ambiguity_flag ? "pending" : "decoded",
    });
  });

  drafts.forEach((d) => {
    inboxItems.push({
      id: d.draft_id,
      rawInput: d.raw_message || "Ambiguous message",
      decodedTask: d.body.substring(0, 60) + (d.body.length > 60 ? "…" : ""),
      badge: "shielded",
    });
  });

  // Demo items if nothing from API and no demo
  const displayItems =
    inboxItems.length > 0
      ? inboxItems
      : [
          { id: "1", rawInput: "WHERE IS THE REPORT??", decodedTask: "Deliver Q3 report by Friday 5PM", badge: "decoded" as const },
          { id: "2", rawInput: "Can you handle this?", decodedTask: "Pending clarification", badge: "shielded" as const },
          { id: "3", rawInput: "Update for board meeting", decodedTask: "Prepare board summary", badge: "decoded" as const },
        ];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-48">
        <div className="flex gap-1.5">
          {[0, 1, 2].map((i) => (
            <span
              key={i}
              className="w-2 h-2 rounded-full bg-blue-500 animate-bounce"
              style={{ animationDelay: `${i * 150}ms` }}
            />
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-3">
      {displayItems.map((item, idx) => (
        <InboxCard 
          key={item.id} 
          rawInput={item.rawInput} 
          decodedTask={item.decodedTask} 
          badgeType={item.badge}
          sender={item.sender}
          isProcessing={idx === 0 && isProcessing}
          processingStep={processingStep}
        />
      ))}
    </div>
  );
}

// ─── Drafts Section ────────────────────────────────────────────────────────────
function DraftsSection({ 
  drafts, 
  loading, 
  mounted,
  demoDraft 
}: { 
  drafts: Draft[]; 
  loading: boolean; 
  mounted: boolean;
  demoDraft?: Draft | null;
}) {
  if (loading) {
    return (
      <div className="flex items-center justify-center h-48">
        <div className="flex gap-1.5">
          {[0, 1, 2].map((i) => (
            <span
              key={i}
              className="w-2 h-2 rounded-full bg-blue-500 animate-bounce"
              style={{ animationDelay: `${i * 150}ms` }}
            />
          ))}
        </div>
      </div>
    );
  }

  // Add demo draft if present
  const displayDrafts = demoDraft ? [demoDraft, ...drafts] : drafts;

  // Demo drafts if nothing from API
  const items = displayDrafts.length > 0
    ? displayDrafts
    : [
        {
          draft_id: "demo-1",
          target_sender: "Aggressive Manager",
          body: "I understand you need the Q3 review urgently. I'm prioritizing this and will have it completed by end of day. I've blocked focused time to ensure quality delivery.",
          tone_mode: "FIRM" as const,
          status: "pending",
          created_at: new Date().toISOString(),
          raw_message: "WHERE IS THE Q3 REVIEW?? I needed it an hour ago!! Stop wasting time and get it to me NOW..."
        },
        {
          draft_id: "demo-2", 
          target_sender: "Project Lead",
          body: "Thanks for reaching out about the project status. I'd be happy to provide an update. Could you clarify which specific aspects you'd like me to focus on - timeline, deliverables, or team progress?",
          tone_mode: "GENTLE" as const,
          status: "pending",
          created_at: new Date(Date.now() - 300000).toISOString(),
          raw_message: "Can you handle this project thing?"
        }
      ];

  return (
    <div className="flex flex-col gap-4">
      {items.map((draft) => (
        <div key={draft.draft_id} className="bg-card border border-border rounded-xl p-6 hover:border-primary/20 hover:bg-accent transition-all duration-200">
          {/* Header */}
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-primary/20 flex items-center justify-center">
                <span className="text-primary text-xs font-bold">🛡️</span>
              </div>
              <div>
                <p className="text-foreground font-semibold text-sm">To: {draft.target_sender}</p>
                <p className="text-muted-foreground text-xs">{new Date(draft.created_at).toLocaleString()}</p>
              </div>
            </div>
            <div className={cn(
              "px-3 py-1 rounded-md text-[10px] font-bold uppercase tracking-wider",
              draft.tone_mode === "FIRM" && "bg-rose-900/60 border border-rose-500/40 text-rose-400",
              draft.tone_mode === "GENTLE" && "bg-emerald-900/60 border border-emerald-500/40 text-emerald-400", 
              draft.tone_mode === "BALANCED" && "bg-blue-900/60 border border-blue-500/40 text-blue-400"
            )}>
              {draft.tone_mode}
            </div>
          </div>

          {/* Original Message */}
          {draft.raw_message && (
            <div className="mb-4 p-3 rounded-lg bg-rose-900/10 border border-rose-500/20">
              <p className="text-[9px] text-rose-400/70 uppercase tracking-widest font-semibold mb-1.5">⚡ Original Message</p>
              <p className="text-muted-foreground text-sm italic line-through decoration-rose-400/30">
                "{draft.raw_message}"
              </p>
            </div>
          )}

          {/* Diplomat Response */}
          <div className="mb-4 p-3 rounded-lg bg-primary/10 border border-primary/20">
            <p className="text-[9px] text-primary/70 uppercase tracking-widest font-semibold mb-1.5">🛡️ Diplomat Draft</p>
            <p className="text-foreground text-sm leading-relaxed">
              {draft.body}
            </p>
          </div>

          {/* Actions */}
          <div className="flex items-center justify-end gap-3">
            <button className="px-4 py-2 rounded-lg border border-rose-500/50 text-rose-400 text-sm font-medium hover:bg-rose-500/10 transition-colors">
              Reject
            </button>
            <button className="px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:bg-primary/90 transition-colors">
              Approve & Send
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}

// ─── Task Card ──────────────────────────────────────────────────────────────
function TaskCardPolished({ task, mounted }: { task: Task; mounted: boolean }) {
  const isOverdue = mounted && task.hard_deadline && new Date(task.hard_deadline) < new Date();
  
  return (
    <div className="bg-card border border-border rounded-xl p-6 hover:border-primary/20 hover:bg-accent transition-all duration-200">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-emerald-600/20 flex items-center justify-center">
            <span className="text-emerald-400 text-xs font-bold">📋</span>
          </div>
          <div>
            <p className="text-foreground font-semibold text-sm">{task.action}</p>
            <p className="text-muted-foreground text-xs">{new Date(task.created_at).toLocaleString()}</p>
          </div>
        </div>
        <div className="flex items-center gap-4">
          {/* Deadline */}
          {task.hard_deadline && (
            <div className="text-right">
              <p className="text-[9px] text-muted-foreground uppercase tracking-widest font-semibold mb-1">Deadline</p>
              <span className={cn(
                "text-[10px] font-medium px-2 py-0.5 rounded",
                isOverdue ? "text-rose-400 bg-rose-400/10" : "text-muted-foreground"
              )}>
                {new Date(task.hard_deadline).toLocaleDateString()}
              </span>
            </div>
          )}
          {/* Badge */}
          <StatusBadge type={task.ambiguity_flag ? "pending" : "decoded"} />
        </div>
      </div>

      {/* Original Message */}
      {task.raw_message && (
        <div className="mb-4 p-3 rounded-lg bg-primary/10 border border-primary/20">
          <p className="text-[9px] text-primary/70 uppercase tracking-widest font-semibold mb-1.5">📥 Original Request</p>
          <p className="text-muted-foreground text-sm italic line-through decoration-primary/30">
            "{task.raw_message}"
          </p>
        </div>
      )}

      {/* Decoded Task */}
      <div className="p-3 rounded-lg bg-emerald-900/10 border border-emerald-500/20">
        <p className="text-[9px] text-emerald-400/70 uppercase tracking-widest font-semibold mb-1.5">📋 Decoded Task</p>
        <div className="space-y-2">
          <p className="text-foreground font-semibold text-sm">{task.action}</p>
          {task.context && (
            <p className="text-muted-foreground text-sm">{task.context}</p>
          )}
        </div>
      </div>
    </div>
  );
}

// ─── Tasks Section ────────────────────────────────────────────────────────────
function TasksSection({ 
  tasks, 
  loading, 
  mounted, 
  demoTask 
}: { 
  tasks: Task[]; 
  loading: boolean; 
  mounted: boolean;
  demoTask?: Task | null;
}) {
  if (loading) {
    return (
      <div className="flex items-center justify-center h-48">
        <div className="flex gap-1.5">
          {[0, 1, 2].map((i) => (
            <span key={i} className="w-2 h-2 rounded-full bg-blue-500 animate-bounce" style={{ animationDelay: `${i * 150}ms` }} />
          ))}
        </div>
      </div>
    );
  }

  // Add demo task if present
  const allTasks = demoTask ? [demoTask, ...tasks] : tasks;

  const items = allTasks.length > 0
    ? allTasks
    : [
        { 
          task_id: "t1", 
          action: "Deliver Q3 report by Friday 5PM", 
          context: "Finance Dept request for quarterly metrics", 
          hard_deadline: mounted ? new Date(Date.now() + 86400000).toISOString() : null, 
          status: "active", 
          ambiguity_flag: false, 
          created_at: new Date().toISOString(),
          raw_message: "We need the Q3 financial report completed by Friday 5 PM for the board review."
        },
        { 
          task_id: "t2", 
          action: "Prepare board summary", 
          context: "Summarize previous board meeting notes", 
          hard_deadline: null, 
          status: "active", 
          ambiguity_flag: false, 
          created_at: new Date().toISOString(),
          raw_message: "Can you prepare a summary of the last board meeting for distribution?"
        },
        { 
          task_id: "t3", 
          action: "Feedback loop on API v2", 
          context: "Engineering team review", 
          hard_deadline: mounted ? new Date(Date.now() - 86400000).toISOString() : null, 
          status: "active", 
          ambiguity_flag: false, 
          created_at: new Date().toISOString(),
          raw_message: "Please coordinate with the engineering team to get feedback on the new API version."
        },
      ];

  return (
    <div className="flex flex-col gap-3">
      {items.map((task) => (
        <TaskCardPolished key={task.task_id} task={task} mounted={mounted} />
      ))}
    </div>
  );
}

// ─── Calendar Section ─────────────────────────────────────────────────────────
function CalendarSectionSimple({ tasks, mounted, demoBlock }: { tasks: Task[]; mounted: boolean; demoBlock?: boolean }) {
  const days = ["Mon", "Tue", "Wed", "Thu", "Fri"];
  const hours = ["09", "10", "11", "12", "13", "14", "15"];

  return (
    <div className="bg-card border border-border rounded-xl p-8 overflow-x-auto">
      <div className="grid min-w-[600px]" style={{ gridTemplateColumns: `60px repeat(${days.length}, 1fr)` }}>
        {/* Header Days */}
        <div />
        {days.map((d) => (
          <div key={d} className="text-center text-[10px] text-muted-foreground font-bold uppercase tracking-[0.2em] pb-6">
            {d}
          </div>
        ))}

        {/* Time rows */}
        {hours.map((hour) => (
          <React.Fragment key={hour}>
            <div className="text-[10px] text-muted-foreground pr-4 flex items-center justify-end font-mono">
              {hour}:00
            </div>
            {days.map((d, di) => {
              const hourInt = parseInt(hour, 10);
              
              // Demo block at 14:00 on Friday (index 4)
              const isDemoBlock = demoBlock && hourInt === 14 && di === 4;
              
              const hasTask = mounted && tasks.length > 0
                ? tasks.some((_, i) => i % days.length === di && (9 + (i % 7)) === hourInt)
                : (hourInt === 10 && di === 0) || (hourInt === 12 && di === 2) || isDemoBlock;
              
              return (
                <div
                  key={d + hour}
                  className={cn(
                    "border-t border-l border-border h-14 relative group transition-colors",
                    "even:bg-muted/20"
                  )}
                >
                  {hasTask && (
                    <div className={cn(
                      "absolute inset-1 rounded-md border flex flex-col p-2 overflow-hidden transition-all cursor-pointer",
                      isDemoBlock 
                        ? "bg-purple-600/30 border-purple-500/50 hover:bg-purple-600/40 animate-pulse" 
                        : "bg-blue-600/20 border-blue-500/30 hover:bg-blue-600/30"
                    )}>
                      <div className={cn(
                        "w-1 h-full absolute left-0 top-0",
                        isDemoBlock ? "bg-purple-500" : "bg-blue-500"
                      )} />
                      <span className={cn(
                        "text-[9px] font-bold uppercase tracking-wider mb-0.5 mt-[-2px]",
                        isDemoBlock ? "text-purple-300" : "text-blue-300"
                      )}>
                        {isDemoBlock ? "🛡️ Deep Work" : "Work Block"}
                      </span>
                      <span className="text-[10px] text-foreground/80 font-medium leading-tight truncate">
                        {isDemoBlock ? "Q3 Review (Protected)" : "Refocus session"}
                      </span>
                    </div>
                  )}
                </div>
              );
            })}
          </React.Fragment>
        ))}
      </div>
      <div className="mt-8 flex items-center gap-4 text-[10px]">
        <div className="flex items-center gap-1.5">
          <div className="w-2.5 h-2.5 rounded bg-blue-600/40 border border-blue-500/50" />
          <span className="text-muted-foreground uppercase tracking-widest">Focus Session</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2.5 h-2.5 rounded bg-purple-600/40 border border-purple-500/50" />
          <span className="text-muted-foreground uppercase tracking-widest">Protected Block</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2.5 h-2.5 rounded bg-emerald-600/20 border border-emerald-500/30" />
          <span className="text-muted-foreground uppercase tracking-widest">Buffer Block</span>
        </div>
      </div>
    </div>
  );
}

// ─── Profile Section ──────────────────────────────────────────────────────────
function ProfileSectionSimple({
  profile,
  onUpdate,
  loading,
}: {
  profile: Profile | null;
  onUpdate: (u: Partial<Profile>) => void;
  loading: boolean;
}) {
  const p = profile || { focus_mode: "pomodoro", tone_preference: "neutral", auto_send: false, adhd_mode: false, timezone: "UTC", calendar_provider: "google" };

  const SettingRow = ({ label, desc, active, onClick, icon: Icon }: any) => (
    <div className="flex items-center justify-between bg-card border border-border rounded-xl px-8 py-6 hover:border-primary/10 transition-all group">
      <div className="flex items-center gap-5">
        <div className={cn(
          "w-10 h-10 rounded-lg flex items-center justify-center transition-colors",
          active ? "bg-primary/20 text-primary" : "bg-muted text-muted-foreground group-hover:bg-muted/80"
        )}>
          {Icon && <Icon size={20} />}
        </div>
        <div>
          <p className="text-foreground font-semibold text-sm">{label}</p>
          <p className="text-muted-foreground text-[11px] mt-0.5">{desc}</p>
        </div>
      </div>
      <button
        onClick={onClick}
        disabled={loading}
        className={cn(
          "relative w-11 h-6 rounded-full transition-all duration-200 outline-none",
          active ? "bg-primary" : "bg-muted"
        )}
      >
        <div className={cn(
          "absolute top-1 left-1 bg-background w-4 h-4 rounded-full transition-all duration-200 shadow-lg",
          active ? "translate-x-5" : "translate-x-0"
        )} />
      </button>
    </div>
  );

  return (
    <div className="flex flex-col gap-4 max-w-2xl px-2">
      <div className="grid gap-4 sm:grid-cols-2 mb-4">
        <div 
          onClick={() => onUpdate({ focus_mode: p.focus_mode === "pomodoro" ? "deep_work" : "pomodoro" })}
          className={cn(
            "p-6 rounded-xl border cursor-pointer transition-all",
            p.focus_mode === "pomodoro" ? "bg-rose-900/10 border-rose-500/30" : "bg-card border-border grayscale hover:grayscale-0"
          )}
        >
          <div className="text-2xl mb-3">🍅</div>
          <p className="text-foreground font-bold text-sm">Pomodoro</p>
          <p className="text-muted-foreground text-[10px] mt-1 uppercase tracking-widest font-bold">25m cycles</p>
        </div>
        <div 
          onClick={() => onUpdate({ focus_mode: p.focus_mode === "deep_work" ? "pomodoro" : "deep_work" })}
          className={cn(
            "p-6 rounded-xl border cursor-pointer transition-all",
            p.focus_mode === "deep_work" ? "bg-blue-900/10 border-blue-500/30" : "bg-card border-border grayscale hover:grayscale-0"
          )}
        >
          <div className="text-2xl mb-3">🧠</div>
          <p className="text-foreground font-bold text-sm">Deep Work</p>
          <p className="text-muted-foreground text-[10px] mt-1 uppercase tracking-widest font-bold">No-break sessions</p>
        </div>
      </div>

      <SettingRow 
        label="ADHD Cognitive Shield"
        desc="Intercepts 'ASAP' triggers and adds buffer blocks before deadlines."
        active={p.adhd_mode}
        onClick={() => onUpdate({ adhd_mode: !p.adhd_mode })}
        icon={Activity}
      />
      <SettingRow 
        label="Auto-Send Clarifications"
        desc="Automatically send diplomat drafts for highly predictable messages."
        active={p.auto_send}
        onClick={() => onUpdate({ auto_send: !p.auto_send })}
        icon={CheckSquare}
      />
    </div>
  );
}

// ─── Main Page ────────────────────────────────────────────────────────────────
const SECTION_TITLES: Record<NavSection, string> = {
  inbox: "Decoded Inbox",
  drafts: "Pending Drafts",
  tasks: "Active Tasks",
  calendar: "Work Blocks",
  profile: "Cognitive Profile",
};

export default function Home() {
  const [activeSection, setActiveSection] = useState<NavSection>("inbox");
  const [drafts, setDrafts] = useState<Draft[]>([]);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [loading, setLoading] = useState(true);
  const [mounted, setMounted] = useState(false);
  const [isDarkMode, setIsDarkMode] = useState(true);
  const [isUpdatingProfile, setIsUpdatingProfile] = useState(false);

  // Initialize theme from localStorage
  useEffect(() => {
    const savedTheme = localStorage.getItem('momentum-theme');
    if (savedTheme) {
      setIsDarkMode(savedTheme === 'dark');
    }
  }, []);

  // Save theme to localStorage and update document class
  useEffect(() => {
    if (mounted) {
      localStorage.setItem('momentum-theme', isDarkMode ? 'dark' : 'light');
      document.documentElement.classList.toggle('dark', isDarkMode);
    }
  }, [isDarkMode, mounted]);
  
  // Demo mode state
  const [isDemoRunning, setIsDemoRunning] = useState(false);
  const [demoType, setDemoType] = useState<"crisis" | "task" | null>(null);
  const [demoPhase, setDemoPhase] = useState<"input" | "processing" | "result" | null>(null);
  const [demoProcessingStep, setDemoProcessingStep] = useState<"decoder" | "architect" | "diplomat" | null>(null);
  const [demoInboxItem, setDemoInboxItem] = useState<any>(null);
  const [demoCalendarBlock, setDemoCalendarBlock] = useState(false);
  const [demoDraft, setDemoDraft] = useState<Draft | null>(null);
  const [demoTask, setDemoTask] = useState<Task | null>(null);

  useEffect(() => {
    setMounted(true);
    fetchData();
    const interval = setInterval(fetchData, 10000);
    return () => clearInterval(interval);
  }, [isUpdatingProfile]);

  // Demo simulation effect
  useEffect(() => {
    if (!isDemoRunning || !mounted || !demoType) return;

    const runDemo = async () => {
      if (demoType === "crisis") {
        // CRISIS DEMO: Ambiguous/Hostile → Diplomat Draft
        
        // Phase 1: The Input (0s)
        setDemoPhase("input");
        setDemoInboxItem({
          id: "demo-crisis",
          rawInput: "WHERE IS THE Q3 REVIEW?? I needed it an hour ago!! Stop wasting time and get it to me NOW...",
          decodedTask: "Processing...",
          badge: "pending" as const,
          sender: "Aggressive Manager",
        });
        setActiveSection("inbox");

        // Phase 2: Agent Processing (1.5s - 4s)
        await new Promise(resolve => setTimeout(resolve, 1500));
        setDemoPhase("processing");
        
        // Decoder step
        setDemoProcessingStep("decoder");
        await new Promise(resolve => setTimeout(resolve, 800));
        
        // Diplomat step (skip architect for ambiguous)
        setDemoProcessingStep("diplomat");
        await new Promise(resolve => setTimeout(resolve, 1600));

        // Phase 3: The Result (4s)
        setDemoPhase("result");
        setDemoProcessingStep(null);
        setDemoInboxItem({
          id: "demo-crisis",
          rawInput: "WHERE IS THE Q3 REVIEW?? I needed it an hour ago!! Stop wasting time and get it to me NOW...",
          decodedTask: "Ambiguous request → Professional response drafted",
          badge: "shielded" as const,
          sender: "Aggressive Manager",
        });
        
        // Create demo draft
        setDemoDraft({
          draft_id: "demo-crisis-draft",
          target_sender: "Aggressive Manager",
          body: "I understand you need the Q3 review urgently. I'm prioritizing this and will have it completed by end of day. I've blocked focused time to ensure quality delivery.",
          tone_mode: "FIRM",
          status: "pending",
          created_at: new Date().toISOString(),
          raw_message: "WHERE IS THE Q3 REVIEW?? I needed it an hour ago!! Stop wasting time and get it to me NOW..."
        });
        
        // Switch to drafts section to show the result
        setActiveSection("drafts");
        
        // Show success toast
        toast.success("🛡️ Crisis neutralized! Draft response ready for approval.", {
          description: "Hostile tone filtered. Professional boundary maintained.",
        });

      } else if (demoType === "task") {
        // TASK DEMO: Clear Request → Architect Task + Calendar
        
        // Phase 1: The Input (0s)
        setDemoPhase("input");
        setDemoInboxItem({
          id: "demo-task",
          rawInput: "Please prepare the quarterly board presentation for next Friday's meeting at 2 PM.",
          decodedTask: "Processing...",
          badge: "pending" as const,
          sender: "Board Secretary",
        });
        setActiveSection("inbox");

        // Phase 2: Agent Processing (1.5s - 4s)
        await new Promise(resolve => setTimeout(resolve, 1500));
        setDemoPhase("processing");
        
        // Decoder step
        setDemoProcessingStep("decoder");
        await new Promise(resolve => setTimeout(resolve, 800));
        
        // Architect step (skip diplomat for clear task)
        setDemoProcessingStep("architect");
        await new Promise(resolve => setTimeout(resolve, 1600));

        // Phase 3: The Result (4s)
        setDemoPhase("result");
        setDemoProcessingStep(null);
        setDemoInboxItem({
          id: "demo-task",
          rawInput: "Please prepare the quarterly board presentation for next Friday's meeting at 2 PM.",
          decodedTask: "Prepare quarterly board presentation — Due: Next Friday 2 PM",
          badge: "decoded" as const,
          sender: "Board Secretary",
        });
        
        // Create demo task
        setDemoTask({
          task_id: "demo-task-id",
          action: "Prepare quarterly board presentation",
          context: "Board meeting presentation covering Q4 metrics, goals, and strategic initiatives",
          hard_deadline: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString(), // Next week
          status: "active",
          ambiguity_flag: false,
          created_at: new Date().toISOString(),
          raw_message: "Please prepare the quarterly board presentation for next Friday's meeting at 2 PM."
        });
        
        // Add calendar block
        setDemoCalendarBlock(true);
        
        // Switch to tasks section to show the result
        setActiveSection("tasks");
        
        // Show success toast
        toast.success("📋 Task decoded and scheduled!", {
          description: "Work blocks created. Calendar updated with focus time.",
        });
      }

      // Reset after 5 seconds
      await new Promise(resolve => setTimeout(resolve, 5000));
      setIsDemoRunning(false);
      setDemoType(null);
      setDemoPhase(null);
      setDemoInboxItem(null);
      setDemoCalendarBlock(false);
      setDemoDraft(null);
      setDemoTask(null);
    };

    runDemo();
  }, [isDemoRunning, mounted, demoType]);

  const startDemo = () => {
    if (!mounted) return;
    setDemoType("crisis");
    setIsDemoRunning(true);
  };

  const startTaskDemo = () => {
    if (!mounted) return;
    setDemoType("task");
    setIsDemoRunning(true);
  };

  const fetchData = async () => {
    try {
      const [draftsRes, tasksRes, profileRes] = await Promise.all([
        fetch(`${API_BASE_URL}/drafts?user_id=${USER_ID}`),
        fetch(`${API_BASE_URL}/tasks?user_id=${USER_ID}`),
        // Only fetch profile if not currently updating
        isUpdatingProfile ? Promise.resolve({ ok: false }) : fetch(`${API_BASE_URL}/profile?user_id=${USER_ID}`),
      ]);

      if (draftsRes.ok) {
        const data = await draftsRes.json();
        setDrafts(data.drafts || []);
      }
      if (tasksRes.ok) {
        const data = await tasksRes.json();
        setTasks(data.tasks || []);
      }
      if (profileRes.ok && !isUpdatingProfile && 'json' in profileRes) {
        const data = await profileRes.json();
        setProfile(data.profile || {
          focus_mode: "pomodoro",
          tone_preference: "neutral", 
          auto_send: false,
          adhd_mode: false,
          timezone: "UTC",
          calendar_provider: "google"
        });
      } else if (!profile && !isUpdatingProfile) {
        // Set default profile if API fails and no profile exists
        setProfile({
          focus_mode: "pomodoro",
          tone_preference: "neutral", 
          auto_send: false,
          adhd_mode: false,
          timezone: "UTC",
          calendar_provider: "google"
        });
      }
      setLoading(false);
    } catch (error) {
      console.error("Failed to fetch data:", error);
      // Set default profile on error only if no profile exists and not updating
      if (!profile && !isUpdatingProfile) {
        setProfile({
          focus_mode: "pomodoro",
          tone_preference: "neutral", 
          auto_send: false,
          adhd_mode: false,
          timezone: "UTC",
          calendar_provider: "google"
        });
      }
      setLoading(false);
    }
  };

  const updateProfile = async (updates: Partial<Profile>) => {
    setIsUpdatingProfile(true);
    
    // Immediately update local state for responsive UI
    const newProfile = profile ? { ...profile, ...updates } : { 
      focus_mode: "pomodoro", 
      tone_preference: "neutral", 
      auto_send: false, 
      adhd_mode: false, 
      timezone: "UTC", 
      calendar_provider: "google",
      ...updates
    };
    
    setProfile(newProfile as Profile);

    try {
      const response = await fetch(`${API_BASE_URL}/profile`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user_id: USER_ID, ...newProfile }),
      });
      
      if (response.ok) {
        const data = await response.json();
        setProfile(data.profile);
        toast.success("Profile updated");
      } else {
        toast.success("Profile updated (offline mode)");
      }
    } catch (error) {
      console.log("Profile API unavailable, using local state");
      toast.success("Profile updated (offline mode)");
    }
    
    // Allow profile fetching again after 2 seconds
    setTimeout(() => setIsUpdatingProfile(false), 2000);
  };

  return (
    <div className={cn("min-h-screen", "bg-background")}>
      {/* Fixed sidebar layout */}
      <Sidebar 
        active={activeSection} 
        onNavigate={setActiveSection} 
        onStartDemo={startDemo}
        onStartTaskDemo={startTaskDemo}
        isDemoRunning={isDemoRunning}
      />

      {/* Main content */}
      <main className={cn(
        "flex-1 ml-52 p-10 overflow-y-auto transition-all duration-1000 bg-background",
        profile?.adhd_mode && "focus-aura"
      )}>
        {/* ADHD Focus Shielding Overlay */}
        {mounted && profile?.adhd_mode && (
          <div className="fixed inset-0 bg-black/20 backdrop-blur-sm pointer-events-none z-0" />
        )}

        {/* Page header */}
        <div className="relative z-10 flex items-center justify-between mb-8">
          <h1 className="text-3xl font-bold text-foreground tracking-tight">
            {SECTION_TITLES[activeSection]}
          </h1>
          <div className="flex items-center gap-4">
            {/* Theme Toggle */}
            <button
              onClick={() => setIsDarkMode(!isDarkMode)}
              className={cn(
                "flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-200",
                "border border-border hover:bg-accent"
              )}
            >
              {isDarkMode ? (
                <>
                  <span className="text-lg">☀️</span>
                  <span className="text-muted-foreground">Light</span>
                </>
              ) : (
                <>
                  <span className="text-lg">🌙</span>
                  <span className="text-muted-foreground">Dark</span>
                </>
              )}
            </button>
            
            {/* Agent Status */}
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span>3 Agents Active</span>
            </div>
          </div>
        </div>

        {/* Section content */}
        <div className="relative z-10">
          {activeSection === "inbox" && (
            <DecodedInboxSection 
              drafts={drafts} 
              tasks={tasks} 
              loading={loading}
              demoItem={demoInboxItem}
              isProcessing={demoPhase === "processing"}
              processingStep={demoProcessingStep}
            />
          )}
          {activeSection === "drafts" && (
            <DraftsSection 
              drafts={drafts} 
              loading={loading} 
              mounted={mounted}
              demoDraft={demoDraft}
            />
          )}
          {activeSection === "tasks" && (
            <TasksSection 
              tasks={tasks} 
              loading={loading} 
              mounted={mounted} 
              demoTask={demoTask}
            />
          )}
          {activeSection === "calendar" && (
            <CalendarSectionSimple tasks={tasks} mounted={mounted} demoBlock={demoCalendarBlock} />
          )}
          {activeSection === "profile" && (
            <ProfileSectionSimple profile={profile} onUpdate={updateProfile} loading={loading} />
          )}
        </div>
      </main>
    </div>
  );
}
