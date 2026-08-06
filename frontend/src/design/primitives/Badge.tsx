type Tone = "neutral" | "positive" | "caution" | "destructive";

const tones: Record<Tone, string> = {
  neutral: "bg-white/[0.04] text-text-secondary border-hairline",
  positive: "bg-positive/10 text-positive border-positive/30",
  caution: "bg-caution/10 text-caution border-caution/30",
  destructive: "bg-destructive/10 text-destructive border-destructive/30",
};

export function Badge({ tone = "neutral", children }: { tone?: Tone; children: React.ReactNode }) {
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium tracking-wide ${tones[tone]}`}
    >
      {children}
    </span>
  );
}
