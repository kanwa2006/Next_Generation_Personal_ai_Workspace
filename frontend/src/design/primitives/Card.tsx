import type { HTMLAttributes } from "react";

interface CardProps extends HTMLAttributes<HTMLDivElement> {
  glass?: boolean;
}

export function Card({ className = "", glass = false, ...props }: CardProps) {
  return (
    <div
      className={`rounded-surface border border-hairline p-5 shadow-elevated transition-colors duration-200 ${
        glass ? "bg-surface-glass backdrop-blur-xl" : "bg-surface-raised"
      } ${className}`}
      {...props}
    />
  );
}
