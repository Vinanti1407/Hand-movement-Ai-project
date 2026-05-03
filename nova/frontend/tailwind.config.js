/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./public/**/*.{html,js}", "./src/**/*.{html,js}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        nova: {
          bg: "#0a0e1a",
          card: "#131929",
          accent: "#6366f1",
          glow: "#818cf8",
          text: "#e2e8f0",
          muted: "#64748b",
          success: "#10b981",
          warning: "#f59e0b",
          danger: "#ef4444",
        },
      },
    },
  },
  plugins: [],
};
