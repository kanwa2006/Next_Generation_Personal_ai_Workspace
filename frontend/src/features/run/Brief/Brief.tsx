import { useState } from "react";

import type { BriefView, RelatedItemView } from "@/types/api";

import { EvidenceDrawer } from "./EvidenceDrawer";

const KIND_LABEL: Record<string, string> = {
  email: "Related Emails",
  note: "Related Notes",
  event: "Calendar Events",
  task: "Pending Tasks",
  document: "Related Documents",
};

const KIND_ORDER = ["event", "email", "document", "task", "note"];

interface BriefProps {
  brief: BriefView;
  relatedItems: Record<string, RelatedItemView[]>;
}

export function Brief({ brief, relatedItems }: BriefProps) {
  const [openItemId, setOpenItemId] = useState<string | null>(null);
  const hasUnverified = brief.claims.some((c) => c.status === "unverified");
  const orderedKinds = [
    ...KIND_ORDER.filter((k) => relatedItems[k]?.length),
    ...Object.keys(relatedItems).filter((k) => !KIND_ORDER.includes(k) && relatedItems[k]?.length),
  ];

  return (
    <div className="flex flex-col gap-7">
      {/* Executive Summary — the hero. The main value the user receives. */}
      {brief.executive_summary && (
        <div className="animate-px-slide-up rounded-hero border border-hairline-strong/50 bg-accent-gradient-soft p-6 sm:p-8">
          <p className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.14em] text-accent-highlight">
            <span className="h-1.5 w-1.5 rounded-full bg-accent-highlight" />
            Workspace Brief
          </p>
          <p className="font-brief text-[1.35rem] leading-[1.6] text-text-primary" style={{ maxWidth: "62ch" }}>
            {brief.executive_summary}
          </p>
        </div>
      )}

      {brief.key_insights.length > 0 && (
        <Section title="Key Insights" icon="◆" tone="accent">
          <ul className="flex flex-col gap-2">
            {brief.key_insights.map((insight, i) => (
              <li key={i} className="flex gap-2.5 text-sm leading-relaxed text-text-primary">
                <span className="mt-1 h-1 w-1 shrink-0 rounded-full bg-accent-highlight" aria-hidden="true" />
                {insight}
              </li>
            ))}
          </ul>
        </Section>
      )}

      {brief.suggested_priorities.length > 0 && (
        <Section title="Suggested Priorities" icon="1" tone="accent">
          <ol className="flex flex-col gap-2.5">
            {brief.suggested_priorities.map((p, i) => (
              <li key={i} className="flex gap-3 text-sm leading-relaxed text-text-primary">
                <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-white/[0.06] text-[11px] font-medium text-text-secondary">
                  {i + 1}
                </span>
                {p}
              </li>
            ))}
          </ol>
        </Section>
      )}

      {brief.risks.length > 0 && (
        <Section title="Risks" icon="▲" tone="caution">
          <ul className="flex flex-col gap-2">
            {brief.risks.map((r, i) => (
              <li key={i} className="flex gap-2.5 text-sm leading-relaxed text-caution">
                <span className="mt-0.5 shrink-0" aria-hidden="true">⚠</span>
                {r}
              </li>
            ))}
          </ul>
        </Section>
      )}

      {brief.recommendations.length > 0 && (
        <Section title="Recommendations" icon="→" tone="positive">
          <ul className="flex flex-col gap-2">
            {brief.recommendations.map((r, i) => (
              <li key={i} className="flex gap-2.5 text-sm leading-relaxed text-text-primary">
                <span className="mt-0.5 shrink-0 text-positive" aria-hidden="true">→</span>
                {r}
              </li>
            ))}
          </ul>
        </Section>
      )}

      {brief.open_questions.length > 0 && (
        <Section title="Open Questions" icon="?" tone="neutral">
          <ul className="flex flex-col gap-2">
            {brief.open_questions.map((q, i) => (
              <li key={i} className="text-sm leading-relaxed text-text-tertiary">{q}</li>
            ))}
          </ul>
        </Section>
      )}

      {orderedKinds.length > 0 && (
        <Section title="What Praxis Found" icon="⊙" tone="neutral">
          <div className="flex flex-col gap-3.5">
            {orderedKinds.map((kind) => (
              <div key={kind}>
                <p className="mb-1.5 text-xs font-medium text-text-tertiary">
                  {KIND_LABEL[kind] ?? kind}
                </p>
                <div className="flex flex-wrap gap-2">
                  {relatedItems[kind].map((item) => (
                    <button
                      key={item.source_item_id}
                      onClick={() => setOpenItemId(item.source_item_id)}
                      className="rounded-full border border-hairline bg-white/[0.02] px-3 py-1.5 text-xs text-text-secondary
                        transition-all duration-150 hover:-translate-y-px hover:border-accent-highlight/50 hover:text-text-primary hover:shadow-glow"
                    >
                      {item.title}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </Section>
      )}

      {/* Supporting evidence — the citable claims, now secondary to the summary above */}
      {brief.claims.length > 0 && (
        <Section title="Supporting Evidence" icon="❝" tone="neutral">
          <div className="flex flex-col gap-2.5 font-brief text-[15px] leading-relaxed text-text-secondary" style={{ maxWidth: "68ch" }}>
            {brief.claims.map((claim) => (
              <p key={claim.id} className={claim.status === "unverified" ? "text-text-tertiary line-through decoration-1" : ""}>
                {claim.text}{" "}
                {claim.citations.map((c, i) => (
                  <sup key={c.source_item_id}>
                    <button
                      className="ml-0.5 text-accent-highlight no-underline transition-colors hover:text-accent-glow hover:underline"
                      onClick={() => setOpenItemId(c.source_item_id)}
                      aria-label={`Open evidence: ${c.title}`}
                    >
                      {claim.seq}.{i + 1}
                    </button>
                  </sup>
                ))}
              </p>
            ))}
          </div>
          {hasUnverified && (
            <p className="mt-3 text-sm text-caution">
              ⚠ One or more claims could not be verified and are marked above.
            </p>
          )}
        </Section>
      )}

      {brief.assumptions.length > 0 && (
        <div className="border-t border-hairline pt-4">
          {brief.assumptions.map((a, i) => (
            <p key={i} className="text-sm text-text-tertiary">{a}</p>
          ))}
        </div>
      )}

      <p className="text-xs text-text-tertiary">Reading time ≈ {brief.reading_seconds}s</p>

      <EvidenceDrawer itemId={openItemId} onClose={() => setOpenItemId(null)} />
    </div>
  );
}

const ICON_TONE: Record<"accent" | "positive" | "caution" | "neutral", string> = {
  accent: "border-accent-highlight/30 bg-accent/10 text-accent-highlight",
  positive: "border-positive/30 bg-positive/10 text-positive",
  caution: "border-caution/30 bg-caution/10 text-caution",
  neutral: "border-hairline bg-white/[0.03] text-text-tertiary",
};

function Section({
  title, icon, tone = "neutral", children,
}: { title: string; icon: string; tone?: "accent" | "positive" | "caution" | "neutral"; children: React.ReactNode }) {
  return (
    <div className="animate-px-fade-in border-t border-hairline pt-6 first:border-t-0 first:pt-0">
      <div className="mb-3 flex items-center gap-2.5">
        <span
          className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-control border text-[11px] font-medium ${ICON_TONE[tone]}`}
          aria-hidden="true"
        >
          {icon}
        </span>
        <p className="text-xs font-semibold uppercase tracking-wide text-text-secondary">{title}</p>
      </div>
      {children}
    </div>
  );
}
