import React from "react";
import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { ROLE_LABEL } from "./ui";

const PROFILE = { to: "/perfil", label: "Mi perfil", icon: "👤" };
const COMPLIANCE = { to: "/cumplimiento", label: "Cumplimiento", icon: "✅" };

const NAV = {
  colaborador: [
    { to: "/inicio", label: "Inicio", icon: "🏠" },
    { to: "/cuestionario", label: "Cuestionario diario", icon: "📝" },
    { to: "/pulso", label: "Pulso semanal", icon: "💓" },
    { to: "/pausas", label: "Pausas activas", icon: "🧘" },
    { to: "/turno", label: "Mi turno", icon: "🕒" },
    { to: "/ayuda", label: "Ayuda", icon: "🆘" },
    { to: "/privacidad", label: "Privacidad", icon: "🔒" },
    PROFILE,
  ],
  coordinador: [
    { to: "/inicio", label: "Panel del equipo", icon: "📊" },
    { to: "/turnos", label: "Turnos del equipo", icon: "🕒" },
    COMPLIANCE,
    PROFILE,
  ],
  gerente: [
    { to: "/inicio", label: "Panel gerencial", icon: "📊" },
    { to: "/turnos", label: "Turnos del equipo", icon: "🕒" },
    COMPLIANCE,
    PROFILE,
  ],
  profesional_sst: [{ to: "/inicio", label: "Casos y alertas", icon: "🩺" }, COMPLIANCE, PROFILE],
  admin: [
    { to: "/inicio", label: "Resumen", icon: "🏠" },
    { to: "/usuarios", label: "Usuarios y roles", icon: "👥" },
    { to: "/auditoria", label: "Auditoría", icon: "📜" },
    COMPLIANCE,
    PROFILE,
  ],
};
export default function Layout() {
  const { user, logout } = useAuth();
  const items = NAV[user.role] || NAV.colaborador;

  const link = ({ isActive }) =>
    `flex items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium transition ${
      isActive ? "bg-teal-50 text-teal-700" : "text-slate-600 hover:bg-slate-100"
    }`;

  return (
    <div className="min-h-screen bg-slate-50 md:flex">
      <aside className="border-b border-slate-200 bg-white md:fixed md:inset-y-0 md:w-64 md:overflow-y-auto md:border-b-0 md:border-r">
        <div className="flex items-center gap-2 px-5 py-4">
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-teal-600 text-lg text-white">
            ♥
          </span>
          <div>
            <p className="font-bold leading-tight text-slate-900">Wellness</p>
            <p className="text-xs text-slate-400">Call Centers</p>
          </div>
        </div>
        <nav className="flex gap-1 overflow-x-auto px-3 pb-3 md:flex-col md:pb-0">
          {items.map((i) => (
            <NavLink key={i.to} to={i.to} className={link}>
              <span>{i.icon}</span>
              <span className="whitespace-nowrap">{i.label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="hidden border-t border-slate-100 p-4 md:absolute md:bottom-0 md:block md:w-full">
          <p className="truncate text-sm font-semibold text-slate-800">{user.full_name}</p>
          <p className="mb-3 text-xs text-slate-400">{ROLE_LABEL[user.role]}</p>
          <button
            onClick={logout}
            className="w-full rounded-xl px-3 py-2 text-left text-sm font-medium text-rose-600 hover:bg-rose-50"
          >
            Cerrar sesión
          </button>
        </div>
      </aside>

      <main className="w-full p-4 md:ml-64 md:p-8">
        <div className="mx-auto max-w-5xl">
          <div className="mb-4 flex items-center justify-between md:hidden">
            <span className="text-sm text-slate-500">
              {user.full_name} · {ROLE_LABEL[user.role]}
            </span>
            <button onClick={logout} className="text-sm font-medium text-rose-600">
              Salir
            </button>
          </div>
          <Outlet />
        </div>
      </main>
    </div>
  );
}
