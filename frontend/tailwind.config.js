/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "media",
  theme: {
    extend: {
      colors: {
        canvas: "var(--px-color-canvas)",
        surface: "var(--px-color-surface)",
        "surface-raised": "var(--px-color-surface-raised)",
        "surface-glass": "var(--px-color-surface-glass)",
        hairline: "var(--px-color-hairline)",
        "hairline-strong": "var(--px-color-hairline-strong)",
        "text-primary": "var(--px-color-text-primary)",
        "text-secondary": "var(--px-color-text-secondary)",
        "text-tertiary": "var(--px-color-text-tertiary)",
        accent: "var(--px-color-accent)",
        "accent-secondary": "var(--px-color-accent-secondary)",
        "accent-highlight": "var(--px-color-accent-highlight)",
        "accent-glow": "var(--px-color-accent-glow)",
        positive: "var(--px-color-positive)",
        caution: "var(--px-color-caution)",
        destructive: "var(--px-color-destructive)",
      },
      fontFamily: {
        brief: ["var(--px-font-brief)"],
        ui: ["var(--px-font-ui)"],
      },
      borderRadius: {
        surface: "16px",
        control: "10px",
        hero: "22px",
      },
      boxShadow: {
        elevated: "var(--px-shadow-elevated)",
        glow: "var(--px-shadow-glow)",
        "glow-strong": "var(--px-shadow-glow-strong)",
      },
      backgroundImage: {
        "accent-gradient": "linear-gradient(135deg, var(--px-color-accent), var(--px-color-accent-secondary))",
        "accent-gradient-soft":
          "linear-gradient(135deg, rgba(124,58,237,0.16), rgba(167,139,250,0.06))",
      },
      keyframes: {
        "px-fade-in": { from: { opacity: 0 }, to: { opacity: 1 } },
        "px-slide-up": { from: { opacity: 0, transform: "translateY(8px)" }, to: { opacity: 1, transform: "translateY(0)" } },
        "px-scale-in": { from: { opacity: 0, transform: "scale(0.97)" }, to: { opacity: 1, transform: "scale(1)" } },
        "px-slide-in-right": { from: { opacity: 0, transform: "translateX(24px)" }, to: { opacity: 1, transform: "translateX(0)" } },
        "px-glow-pulse": {
          "0%, 100%": { boxShadow: "0 0 0 0 rgba(167,139,250,0.35)" },
          "50%": { boxShadow: "0 0 0 6px rgba(167,139,250,0)" },
        },
        "px-shimmer": {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
      },
      animation: {
        "px-fade-in": "px-fade-in 200ms ease-out both",
        "px-slide-up": "px-slide-up 250ms cubic-bezier(0.16, 1, 0.3, 1) both",
        "px-scale-in": "px-scale-in 180ms cubic-bezier(0.16, 1, 0.3, 1) both",
        "px-slide-in-right": "px-slide-in-right 250ms cubic-bezier(0.16, 1, 0.3, 1) both",
        "px-glow-pulse": "px-glow-pulse 2s ease-in-out infinite",
        "px-shimmer": "px-shimmer 1.6s linear infinite",
      },
    },
  },
  plugins: [],
};
