import type { ButtonHTMLAttributes } from "react";

type Variant = "primary" | "secondary" | "ghost" | "destructive";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
}

const base =
  "inline-flex items-center justify-center gap-2 rounded-control px-4 py-2 text-sm font-medium " +
  "min-h-[44px] transition-all duration-200 ease-out disabled:opacity-40 disabled:cursor-not-allowed " +
  "active:scale-[0.98]";

const variants: Record<Variant, string> = {
  primary:
    "bg-accent-gradient text-white shadow-glow hover:shadow-glow-strong hover:brightness-110",
  secondary:
    "bg-surface-raised text-text-primary border border-hairline hover:border-hairline-strong hover:bg-white/[0.03]",
  ghost: "bg-transparent text-text-secondary hover:text-text-primary hover:bg-white/[0.04]",
  destructive: "bg-destructive/90 text-white hover:bg-destructive shadow-elevated",
};

export function Button({ variant = "secondary", className = "", ...props }: ButtonProps) {
  return <button className={`${base} ${variants[variant]} ${className}`} {...props} />;
}
