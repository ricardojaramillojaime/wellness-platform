import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";
import "../index.css";

export default function Login({ onLogin }) {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("username", email);
      formData.append("password", password);

      const response = await api.post("/api/auth/login", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      localStorage.setItem("token", response.data.access_token);
      onLogin();
      navigate("/dashboard");
    } catch (err) {
      setError(err.response?.data?.detail || "Error al iniciar sesión");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 via-white to-purple-50">
      <div className="login-card fade-in">
        {/* Logo o Ícono */}
        <div className="text-center mb-8">
          <div className="w-20 h-20 mx-auto bg-gradient-to-br from-blue-500 to-purple-600 rounded-2xl flex items-center justify-center shadow-lg">
            <span className="text-4xl">🏥</span>
          </div>
        </div>

        {/* Título */}
        <div className="text-center mb-8">
          <h1 className="custom-title">Wellness Platform</h1>
          <p className="custom-subtitle">Call Centers</p>
        </div>

        {/* Formulario */}
        <form className="space-y-6" onSubmit={handleSubmit}>
          {/* Mensaje de Error */}
          {error && <div className="error-message fade-in">⚠️ {error}</div>}

          {/* Email */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              📧 Correo Corporativo
            </label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="custom-input"
              placeholder="tu@empresa.com"
            />
          </div>

          {/* Contraseña */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              🔒 Contraseña
            </label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="custom-input"
              placeholder="••••••••"
            />
          </div>

          {/* Botón */}
          <button
            type="submit"
            disabled={loading}
            className="custom-button disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? "⏳ Iniciando..." : "🚀 Iniciar Sesión"}
          </button>

          {/* Enlace Recuperar */}
          <div className="text-center mt-4">
            <a
              href="#"
              className="text-sm text-blue-600 hover:text-blue-800 transition"
            >
              ¿Olvidaste tu contraseña?
            </a>
          </div>
        </form>

        {/* Footer */}
        <div className="mt-8 pt-6 border-t border-gray-200 text-center">
          <p className="text-xs text-gray-500">
            © 2025 Wellness Platform - Politécnico Internacional
          </p>
        </div>
      </div>
    </div>
  );
}
