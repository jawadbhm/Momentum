"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Switch } from "@/components/ui/switch";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import { toast } from "sonner";

interface ProfileToggleProps {
  focusMode: "pomodoro" | "deep_work";
  autoSend: boolean;
  adhdMode?: boolean;
  tonePreference?: string;
  onUpdate: (updates: { focus_mode?: string; auto_send?: boolean; adhd_mode?: boolean; tone_preference?: string }) => Promise<void>;
}

export function ProfileToggle({ focusMode, autoSend, adhdMode = false, tonePreference = "balanced", onUpdate }: ProfileToggleProps) {
  const handleFocusModeToggle = async (checked: boolean) => {
    try {
      await onUpdate({ focus_mode: checked ? "deep_work" : "pomodoro" });
      toast.success(`Focus mode: ${checked ? "Deep Work" : "Pomodoro"}`);
    } catch {
      toast.error("Failed to update focus mode");
    }
  };

  const handleAutoSendToggle = async (checked: boolean) => {
    try {
      await onUpdate({ auto_send: checked });
      toast.success(`Auto-send: ${checked ? "Enabled" : "Disabled"}`);
    } catch {
      toast.error("Failed to update auto-send");
    }
  };

  const handleAdhdModeToggle = async (checked: boolean) => {
    try {
      await onUpdate({ adhd_mode: checked });
      toast.success(`ADHD Mode: ${checked ? "ON" : "OFF"}`);
    } catch {
      toast.error("Failed to update ADHD mode");
    }
  };

  const handleToneChange = async (value: string) => {
    try {
      await onUpdate({ tone_preference: value });
    } catch {
      // Silent fail for slider — to avoid spam
    }
  };

  const toneLabels: Record<string, string> = {
    firm: "FIRM",
    balanced: "BALANCED",
    gentle: "GENTLE",
  };

  const toneColors: Record<string, string> = {
    firm: "text-red-400 border-red-400",
    balanced: "text-yellow-400 border-yellow-400",
    gentle: "text-teal-400 border-teal-400",
  };

  return (
    <Card className={cn("glass border-primary/20 bg-background/60")}>
      <CardHeader>
        <CardTitle className="text-lg flex items-center gap-3">
          Cognitive Profile
          {adhdMode && (
            <Badge className="bg-primary/20 text-primary border border-primary/40 text-xs font-bold animate-pulse">
              ADHD MODE ON
            </Badge>
          )}
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* ADHD Mode */}
        <div className="flex items-center justify-between p-3 rounded-lg bg-primary/5 border border-primary/20">
          <div className="space-y-0.5">
            <label className="text-sm font-semibold text-primary">ADHD Mode</label>
            <p className="text-xs text-muted-foreground">
              Enables bullet-point summaries, imperative checklists, and social buffer responses
            </p>
          </div>
          <Switch
            checked={adhdMode}
            onCheckedChange={handleAdhdModeToggle}
            className="data-[state=checked]:bg-primary"
          />
        </div>

        {/* Focus Mode */}
        <div className="flex items-center justify-between">
          <div className="space-y-0.5">
            <label className="text-sm font-medium">Focus Mode</label>
            <p className="text-xs text-muted-foreground">
              {focusMode === "pomodoro" ? "25-min blocks with breaks" : "Extended deep work sessions"}
            </p>
          </div>
          <Switch
            checked={focusMode === "deep_work"}
            onCheckedChange={handleFocusModeToggle}
          />
        </div>

        {/* Tone Preference Slider */}
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <label className="text-sm font-medium">Tone Preference</label>
            <Badge variant="outline" className={cn("text-xs font-bold", toneColors[tonePreference] || toneColors.balanced)}>
              {toneLabels[tonePreference] || "BALANCED"}
            </Badge>
          </div>
          <div className="relative">
            <div className="h-2 rounded-full bg-gradient-to-r from-red-500 via-yellow-400 to-teal-400 mb-2" />
            <input
              type="range"
              min={0}
              max={2}
              step={1}
              value={tonePreference === "firm" ? 0 : tonePreference === "gentle" ? 2 : 1}
              onChange={(e) => {
                const map = ["firm", "balanced", "gentle"];
                handleToneChange(map[Number(e.target.value)]);
              }}
              className="w-full accent-primary cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-muted-foreground mt-1">
              <span>Firm</span>
              <span>Balanced</span>
              <span>Gentle</span>
            </div>
          </div>
        </div>

        {/* Auto-Send */}
        <div className="flex items-center justify-between">
          <div className="space-y-0.5">
            <label className="text-sm font-medium">Auto-Send Responses</label>
            <p className="text-xs text-muted-foreground">
              Send approved drafts automatically without manual review
            </p>
          </div>
          <Switch
            checked={autoSend}
            onCheckedChange={handleAutoSendToggle}
          />
        </div>
      </CardContent>
    </Card>
  );
}
