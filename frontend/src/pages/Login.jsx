import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const HIGHLIGHTS = [
  ["🧘", "Pausas activas pensadas para agentes: voz, diadema, muñecas y vista"],
  ["🕒", "Control de la jornada de 42 horas y desconexión laboral"],
  ["🔒", "Tus datos de salud, con tu consentimiento y bajo tu control"],
];

export default function Login() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      await login(email, password);
      navigate("/inicio");
    } catch (err) {
      setError(err.response?.data?.detail || "No se pudo iniciar sesión");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 lg:grid lg:grid-cols-2">
      <section className="hidden bg-gradient-to-br from-teal-700 via-teal-600 to-emerald-500 p-12 text-white lg:flex lg:flex-col lg:justify-between">
        <div className="flex items-center gap-3">
          <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-white/20 text-2xl">♥</span>
          <span className="text-xl font-bold">Wellness</span>
        </div>
        <div>
          <h1 className="text-4xl font-bold leading-tight">
            Bienestar laboral para call centers en Colombia
          </h1>
          <p className="mt-3 max-w-md text-teal-50">
            Cuida a quienes atienden las llamadas, con la normativa colombiana como guía.
          </p>
          <ul className="mt-8 space-y-4">
            {HIGHLIGHTS.map(([icon, text]) => (
              <li key={text} className="flex items-start gap-3">
                <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-white/15">{icon}</span>
                <span className="pt-1 text-sm text-teal-50">{text}</span>
              </li>
            ))}
          </ul>
        </div>
        <p className="text-xs text-teal-100">Complementaria a la Res. 2764/2022; no sustituye la batería de riesgo psicosocial.</p>
      </section>

      <main className="flex items-center justify-center p-6">
        <div className="w-full max-w-sm">
          <div className="mb-8 flex items-center gap-2 lg:hidden">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-teal-600 text-lg text-white">♥</span>
            <span className="text-lg font-bold text-slate-900">Wellness</span>
          </div>
          <h2 className="text-2xl font-bold text-slate-900">Inicia sesión</h2>
          <p className="mt-1 text-sm text-slate-500">Usa tu correo corporativo.</p>

          <form onSubmit={handleSubmit} className="mt-8 space-y-5">
            {error && <p className="rounded-xl bg-rose-50 px-4 py-3 text-sm text-rose-700">{error}</p>}
            <div>
              <label htmlFor="email" className="mb-1 block text-sm font-medium text-slate-700">
                Correo
              </label>
              <input
                id="email"
                type="email"
                required
                autoComplete="username"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="tu@empresa.com"
                className="w-full rounded-xl border border-slate-300 px-4 py-2.5 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100"
              />
            </div>
            <div>
              <label htmlFor="password" className="mb-1 block text-sm font-medium text-slate-700">
                Contraseña
              </label>
              <input
                id="password"
                type="password"
                required
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full rounded-xl border border-slate-300 px-4 py-2.5 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-xl bg-teal-600 py-3 font-semibold text-white shadow-sm transition hover:bg-teal-700 disabled:opacity-50"
            >
              {loading ? "Entrando…" : "Entrar"}
            </button>
          </form>

          <p className="mt-8 text-center text-xs text-slate-400">
            Tus datos de salud se tratan según la Ley 1581 de 2012.
          </p>
        </div>
      </main>
    </div>
  );
}
