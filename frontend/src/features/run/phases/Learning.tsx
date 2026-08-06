import { Button } from "@/design/primitives/Button";
import { Card } from "@/design/primitives/Card";
import { useRespondToOffer } from "@/features/memory/useMemory";

export function Learning({ runId, statement }: { runId: string; statement: string }) {
  const respond = useRespondToOffer();

  if (respond.isSuccess) return null;

  return (
    <Card className="border-accent-highlight/25 bg-accent-gradient-soft">
      <p className="mb-4 flex items-start gap-2 text-sm leading-relaxed text-text-primary">
        <span className="mt-0.5 shrink-0 text-accent-highlight" aria-hidden="true">✦</span>
        {statement}
      </p>
      <div className="flex gap-2">
        <Button variant="primary" onClick={() => respond.mutate({ offerId: runId, accept: true })}>
          Make it a rule
        </Button>
        <Button variant="ghost" onClick={() => respond.mutate({ offerId: runId, accept: false })}>
          Just this once
        </Button>
      </div>
    </Card>
  );
}
