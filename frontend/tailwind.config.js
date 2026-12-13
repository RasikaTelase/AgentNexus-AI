/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["DM Sans", "sans-serif"],
        display: ["Manrope", "sans-serif"],
      },
      colors: {
        ink: "#172027",
        muted: "#77818a",
        paper: "#f7f8fa",
        accent: "#4b68f5",
        mint: "#dcf8ed",
      },
      boxShadow: {
        card: "0 2px 10px rgba(27, 38, 49, 0.045), 0 1px 2px rgba(27, 38, 49, 0.03)",
      },
    },
  },
  plugins: [],
};
