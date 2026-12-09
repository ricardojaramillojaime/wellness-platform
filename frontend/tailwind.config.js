/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      // COLORES PERSONALIZADOS DE TU MARCA
      colors: {
        wellness: {
          50: "#EFF6FF",
          100: "#DBEAFE",
          200: "#BFDBFE",
          300: "#93C5FD",
          400: "#60A5FA",
          500: "#3B82F6", // Color principal
          600: "#2563EB", // Hover
          700: "#1D4ED8",
          800: "#1E40AF",
          900: "#1E3A8A",
        },
        accent: {
          500: "#10B981", // Verde éxito
          600: "#059669",
        },
        danger: {
          500: "#EF4444", // Rojo error
          600: "#DC2626",
        },
      },

      // FUENTES PERSONALIZADAS
      fontFamily: {
        sans: ["Inter", "Segoe UI", "Arial", "sans-serif"],
        heading: ["Poppins", "Segoe UI", "sans-serif"],
      },

      // SOMBRAS PERSONALIZADAS
      boxShadow: {
        soft: "0 4px 20px rgba(0, 0, 0, 0.08)",
        medium: "0 8px 30px rgba(0, 0, 0, 0.12)",
        large: "0 16px 50px rgba(0, 0, 0, 0.16)",
      },

      // BORDER RADIUS PERSONALIZADO
      borderRadius: {
        xl: "16px",
        "2xl": "24px",
        "3xl": "32px",
      },
    },
  },
  plugins: [],
};
