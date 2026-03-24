import type { Config } from "tailwindcss";
import tailwindcssAnimate from "tailwindcss-animate";
import tailwindcssRadix from "tailwindcss-radix";

export default {
  darkMode: "class",
  content: [
    "./src/**/*.{js,ts,jsx,tsx,mdx}",
    "../../packages/ui/src/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    // Scientific color palette — calm, professional, deep
    colors: {
      transparent: "transparent",
      current: "currentColor",
      // Primary: Deep indigo/navy
      primary: {
        50: "#eef2ff",
        100: "#e0e7ff",
        200: "#c7d2fe",
        300: "#a5b4fc",
        400: "#818cf8",
        500: "#6366f1",
        600: "#4f46e5",
        700: "#4338ca",
        800: "#3730a3",
        900: "#312e81",
        950: "#1e1b4b",
      },
      // Secondary: Teal/cyan
      secondary: {
        50: "#f0fdfa",
        100: "#ccfbf1",
        200: "#99f6e4",
        300: "#5eead4",
        400: "#2dd4bf",
        500: "#14b8a6",
        600: "#0d9488",
        700: "#0f766e",
        800: "#115e59",
        900: "#134e4a",
        950: "#042f2e",
      },
      // Accent: Amber/gold for highlights
      accent: {
        50: "#fffbeb",
        100: "#fef3c7",
        200: "#fde68a",
        300: "#fcd34d",
        400: "#fbbf24",
        500: "#f59e0b",
        600: "#d97706",
        700: "#b45309",
        800: "#92400e",
        900: "#78350f",
        950: "#451a03",
      },
      // Semantic colors
      success: {
        DEFAULT: "#10b981",
        foreground: "#ffffff",
      },
      warning: {
        DEFAULT: "#f59e0b",
        foreground: "#ffffff",
      },
      error: {
        DEFAULT: "#ef4444",
        foreground: "#ffffff",
      },
      // Neutrals
      muted: {
        DEFAULT: "hsl(var(--muted))",
        foreground: "hsl(var(--muted-foreground))",
      },
      card: {
        DEFAULT: "hsl(var(--card))",
        foreground: "hsl(var(--card-foreground))",
      },
      border: "hsl(var(--border))",
      input: "hsl(var(--input))",
      ring: "hsl(var(--ring))",
      background: "hsl(var(--background))",
      foreground: "hsl(var(--foreground))",
      // Chart colors for scientific visualization
      chart: {
        1: "#6366f1",  // primary
        2: "#14b8a6",  // secondary
        3: "#f59e0b",  // accent
        4: "#10b981",  // success
        5: "#ef4444",  // error
      },
    },
    borderRadius: {
      sm: "calc(var(--radius) - 4px)",
      DEFAULT: "calc(var(--radius) - 2px)",
      md: "var(--radius)",
      lg: "calc(var(--radius) + 2px)",
      xl: "calc(var(--radius) + 4px)",
      "2xl": "calc(var(--radius) + 8px)",
      full: "9999px",
    },
    fontFamily: {
      sans: [
        "Inter",
        "-apple-system",
        "BlinkMacSystemFont",
        "Segoe UI",
        "Roboto",
        "Helvetica Neue",
        "Arial",
        "sans-serif",
      ],
      mono: [
        "JetBrains Mono",
        "Fira Code",
        "Consolas",
        "Monaco",
        "monospace",
      ],
      serif: [
        "Georgia",
        "Cambria",
        "Times New Roman",
        "Times",
        "serif",
      ],
    },
    keyframes: {
      "accordion-down": {
        from: { height: "0" },
        to: { height: "var(--radix-accordion-content-height)" },
      },
      "accordion-up": {
        from: { height: "var(--radix-accordion-content-height)" },
        to: { height: "0" },
      },
      "fade-in": {
        from: { opacity: "0" },
        to: { opacity: "1" },
      },
      "fade-out": {
        from: { opacity: "1" },
        to: { opacity: "0" },
      },
      "slide-in-from-top": {
        from: { transform: "translateY(-100%)" },
        to: { transform: "translateY(0)" },
      },
      "slide-in-from-bottom": {
        from: { transform: "translateY(100%)" },
        to: { transform: "translateY(0)" },
      },
      shimmer: {
        "100%": { transform: "translateX(100%)" },
      },
    },
    animation: {
      "accordion-down": "accordion-down 0.2s ease-out",
      "accordion-up": "accordion-up 0.2s ease-out",
      "fade-in": "fade-in 0.2s ease-out",
      "fade-out": "fade-out 0.2s ease-out",
      "slide-in-from-top": "slide-in-from-top 0.3s ease-out",
      "slide-in-from-bottom": "slide-in-from-bottom 0.3s ease-out",
      shimmer: "shimmer 2s infinite",
    },
    extend: {
      // CSS variables for theming
      variables: {
        radius: "0.5rem",
      },
      boxShadow: {
        "glow-primary": "0 0 20px rgba(99, 102, 241, 0.3)",
        "glow-secondary": "0 0 20px rgba(20, 184, 166, 0.3)",
        "glow-accent": "0 0 20px rgba(245, 158, 11, 0.3)",
        "card-hover": "0 8px 30px rgba(0, 0, 0, 0.12)",
      },
      backgroundImage: {
        "gradient-radial": "radial-gradient(var(--tw-gradient-stops))",
        "gradient-conic": "conic-gradient(from 180deg at 50% 50%, var(--tw-gradient-stops))",
        "noise": "url(\"data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.04'/%3E%3C/svg%3E\")",
      },
    },
  },
  plugins: [tailwindcssAnimate, tailwindcssRadix],
} satisfies Config;
