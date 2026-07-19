import { InsightsClient } from "@/components/insight/insights-client";

export default async function InsightsPage({
  params,
}: {
  params: Promise<{ projectId: string }>;
}) {
  const { projectId } = await params;
  return <InsightsClient projectId={projectId} />;
}

