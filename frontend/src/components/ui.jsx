import React from "react";

export const RISK = {
  bajo: { label: "Riesgo bajo", color: "#10b981", chip: "bg-emerald-100 text-emerald-700" },
  medio: { label: "Riesgo medio", color: "#f59e0b", chip: "bg-amber-100 text-amber-700" },
  alto: { label: "Riesgo alto", color: "#f43f5e", chip: "bg-rose-100 text-rose-700" },
};

export const ROLE_LABEL = {
  colaborador: "Empleado",
  coordinador: "Coordinador",
  gerente: "Gerente",
  profesional_sst: "Profesional SST",
  admin: "Administrador",
};

export function Card({ title, subtitle, action, children, className = "" }) {
  return (
    <section className={`rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200 ${className}`}>
      {(title || action) && (
        <header className="mb-4 flex items-start justify-between gap-3">
          <div>
            {title && <h3 className="font-semibold text-slate-900">{title}</h3>}
            {subtitle && <p className="text-sm text-slate-500">{subtitle}</p>}
          </div>
          {action}
        </header>
      )}
      {children}
    </section>
  );
}

export function Stat({ label, value, hint, tone = "slate" }) {
  const tones = {
    slate: "text-slate-900",
    teal: "text-teal-600",
    rose: "text-rose-600",
    amber: "text-amber-600",
  };
  return (
    <div className="rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200">
      <p className="text-sm text-slate-500">{label}</p>
      <p className={`mt-1 text-3xl font-bold ${tones[tone]}`}>{value}</p>
      {hint && <p className="mt-1 text-xs text-slate-400">{hint}</p>}
    </div>
  );
}

export function RiskBadge({ category }) {
  const r = RISK[category];
  if (!r) return null;
  return (
    <span className={`rounded-full px-3 py-1 text-xs font-semibold ${r.chip}`}>{r.label}</span>
  );
}

export function PageHeader({ title, subtitle }) {
  return (
    <div className="mb-6">
      <h1 className="text-2xl font-bold text-slate-900">{title}</h1>
      {subtitle && <p className="mt-1 text-slate-500">{subtitle}</p>}
    </div>
  );
}

export function Spinner() {
  return (
    <div className="flex h-40 items-center justify-center text-slate-400">Cargando…</div>
  );
}

export const btnPrimary =
  "inline-flex items-center justify-center rounded-xl bg-teal-600 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-teal-700 disabled:opacity-50";
export const btnGhost =
  "inline-flex items-center justify-center rounded-xl px-4 py-2 text-sm font-semibold text-slate-600 ring-1 ring-slate-200 transition hover:bg-slate-50";
