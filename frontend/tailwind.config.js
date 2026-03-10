/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: "#14b8a6", // Teal 500
        secondary: "#0ea5e9", // Sky 500
        accent: "#2dd4bf", // Teal 400
        background: "#f8fafc", // Slate 50
        card: "#ffffff", // White
        surface: "#f1f5f9", // Slate 100
      },
      backgroundImage: {
        'gradient-radial': 'radial-gradient(var(--tw-gradient-stops))',
        'mesh-gradient': 'radial-gradient(at 0% 0%, rgba(20, 184, 166, 0.05) 0, transparent 50%), radial-gradient(at 100% 100%, rgba(14, 165, 233, 0.03) 0, transparent 50%)',
      }
    },
  },
  plugins: [],
}
