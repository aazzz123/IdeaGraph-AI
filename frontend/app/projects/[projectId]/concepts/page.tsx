import { ConceptsClient } from "@/components/concept/concepts-client";

export default async function ConceptsPage({
  params,
}: {
  params: Promise<{ projectId: string }>;
}) {
  const { projectId } = await params;
  return <ConceptsClient projectId={projectId} />;
}

