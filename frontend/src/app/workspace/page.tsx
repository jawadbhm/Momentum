import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { Workspace } from "./workspace";

export const metadata: Metadata = {
  title: "Momentum | Request workspace",
  description: "Turn an ambiguous workplace request into a structured execution plan and stakeholder reply.",
};

export default async function WorkspacePage({ searchParams }: { searchParams: Promise<{ view?: string }> }) {
  if ((await searchParams).view === "evaluation") {
    redirect("/archive/requirements?view=evaluation");
  }

  return <Workspace />;
}
