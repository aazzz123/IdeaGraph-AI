import { ProjectOverviewClient } from "@/components/project/project-overview-client";

export default async function ProjectPage({
  params,
  searchParams,
}: {
  params: Promise<{ projectId: string }>;
  searchParams: Promise<{ run?: string }>;
}) {
  const { projectId } = await params;
  const { run } = await searchParams;
  return <ProjectOverviewClient projectId={projectId} initialRunId={run ?? null} />;
}
