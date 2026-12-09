import React, { useEffect, useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";
import { Card, PageHeader, Spinner, btnPrimary } from "../components/ui";

function Status({ ok, label }) {
  const tone = ok === true ? "bg-emerald-100 text-emerald-700" : ok === false ? "bg-amber-100 text-amber-700" : "bg-slate-100 text-slate-600";
  return <span className={`whitespace-nowrap rounded-full px-3 py-1 text-xs font-semibold ${tone}`}>{label}</span>;
}

export default function Compliance() {
  const { user } = useAuth();
  const [m, setM] = useState(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.get("/api/analytics/compliance").then((r) => setM(r.data));
  }, []);

  async function downloadPdf() {
    setBusy(true);
    try {
      const { data } = await api.get("/api/reports/wellness-summary.pdf?days=30", { responseType: "blob" });
      const url = URL.createObjectURL(data);
      Object.assign(document.createElement("a"), { href: url, download: "informe-bienestar.pdf" }).click();
      URL.revokeObjectURL(url);
    } finally {
      setBusy(false);
    }
  }

  if (!m) return <Spinner />;
  const canReport = ["coordinador", "gerente", "profesional_sst"].includes(user.role);

  const rows = [
    {
      norm: "Res. 1843/2025",
      topic: "Programa de pausas activas",
      how: "Catálogo de 7 pausas para call center con registro de cumplimiento.",
      status: <Status ok={m.breaks_pct >= 80} label={`${m.breaks_pct}% · ${m.breaks_done_7d}/${m.breaks_expected_7d} en 7 días`} />,
    },
    {
      norm: "Ley 2101/2021",
      topic: "Jornada máxima de 42 horas",
      how: "Turnos por persona con alerta cuando superan 42 h/semana.",
      status: <Status ok={m.shifts_over_limit === 0} label={m.shifts_over_limit === 0 ? "Sin excesos" : `${m.shifts_over_limit} sobre el límite`} />,
    },
    {
      norm: "Ley 2191/2022",
      topic: "Desconexión laboral",
      how: "Recordatorios solo dentro del turno cargado.",
      status: <Status ok={m.shifts_defined >= m.employees} label={`${m.shifts_defined}/${m.employees} turnos cargados`} />,
    },
    {
      norm: "Ley 1581/2012",
      topic: "Datos sensibles de salud",
      how: "Consentimiento opcional y revocable, exportar y borrar datos, auditoría y grupos mínimos de 5.",
      status: <Status ok={m.consent_pct >= 90} label={`${m.consent_pct}% con consentimiento`} />,
    },
    {
      norm: "Res. 2764/2022",
      topic: "Batería de riesgo psicosocial",
      how: "Complementaria: pulso semanal WHO-5 y casos a SST. La batería la aplica un profesional licenciado.",
      status: <Status ok={m.pulse_pct >= 60} label={`${m.pulse_pct}% respondió el pulso`} />,
    },
    {
      norm: "Ley 2460/2025 · Ley 1616",
      topic: "Salud mental en el trabajo",
      how: "Ruta de atención: alerta confidencial al profesional SST y recursos de ayuda.",
      status: <Status label="Diseñado" />,
    },
    {
      norm: "Circular SIC 002/2024",
      topic: "IA y datos personales",
      how: "Sin modelos predictivos: las alertas son reglas explicables. Si se añade IA, requiere evaluación de impacto.",
      status: <Status label="No aplica hoy" />,
    },
  ];

  return (
    <>
      <PageHeader
        title="Cumplimiento normativo"
        subtitle="Cómo la plataforma cubre la normativa colombiana, con indicadores en vivo."
      />
      {canReport && (
        <div className="mb-4">
          <button className={btnPrimary} onClick={downloadPdf} disabled={busy}>
            {busy ? "Generando…" : "Descargar informe PDF (30 días)"}
          </button>
        </div>
      )}
      <Card className="overflow-x-auto !p-0">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
            <tr>
              <th className="px-4 py-3">Norma</th>
              <th className="px-4 py-3">Cómo se cubre</th>
              <th className="px-4 py-3">Indicador</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {rows.map((r) => (
              <tr key={r.norm}>
                <td className="px-4 py-3 align-top">
                  <p className="font-semibold text-slate-900">{r.norm}</p>
                  <p className="text-xs text-slate-400">{r.topic}</p>
                </td>
                <td className="px-4 py-3 text-slate-600">{r.how}</td>
                <td className="px-4 py-3 align-top">{r.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
      <p className="mt-4 text-xs text-slate-400">
        Este panel es una guía de diseño y seguimiento; no constituye certificación ni asesoría legal. Verifica los
        textos vigentes con tu abogado o tu ARL.
      </p>
    </>
  );
}
