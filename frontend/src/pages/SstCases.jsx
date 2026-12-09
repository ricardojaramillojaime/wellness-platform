import React, { useEffect, useState } from "react";
import api from "../services/api";
import { Card, PageHeader, Spinner, btnPrimary } from "../components/ui";

const STATUS = {
  abierta: "bg-rose-100 text-rose-700",
  seguimiento: "bg-amber-100 text-amber-700",
  cerrada: "bg-slate-200 text-slate-600",
};
const TYPE = { riesgo_alto: "Riesgo alto", tendencia_riesgo: "Tendencia de riesgo" };

function CaseCard({ item, onChange }) {
  const [status, setStatus] = useState(item.status);
  const [note, setNote] = useState(item.note || "");
  const [saved, setSaved] = useState(false);

  async function save() {
    const { data } = await api.patch(`/api/sst/cases/${item.id}`, { status, note });
    onChange(data);
    setSaved(true);
    setTimeout(() => setSaved(false), 1500);
  }

  return (
    <Card>
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <p className="font-semibold text-slate-900">{item.employee}</p>
          <p className="text-xs text-slate-400">
            {item.department || "Sin área"} · {new Date(item.created_at).toLocaleDateString("es", { day: "2-digit", month: "short" })}
          </p>
        </div>
        <div className="flex gap-2">
          <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-600">{TYPE[item.alert_type] || item.alert_type}</span>
          <span className={`rounded-full px-3 py-1 text-xs font-semibold ${STATUS[item.status]}`}>{item.status}</span>
        </div>
      </div>
      <p className="mt-2 text-sm text-slate-600">{item.message}</p>
      <textarea
        value={note}
        onChange={(e) => setNote(e.target.value)}
        placeholder="Nota confidencial de seguimiento…"
        rows={2}
        className="mt-3 w-full rounded-xl border border-slate-200 p-3 text-sm"
      />
      <div className="mt-3 flex items-center gap-3">
        <select value={status} onChange={(e) => setStatus(e.target.value)} className="rounded-lg border border-slate-200 bg-white px-2 py-2 text-sm">
          <option value="abierta">Abierta</option>
          <option value="seguimiento">En seguimiento</option>
          <option value="cerrada">Cerrada</option>
        </select>
        <button className={btnPrimary} onClick={save}>Guardar</button>
        {saved && <span className="text-sm text-emerald-600">Guardado ✓</span>}
      </div>
    </Card>
  );
}

export default function SstCases() {
  const [cases, setCases] = useState(null);
  const [filter, setFilter] = useState("");

  useEffect(() => {
    setCases(null);
    api.get("/api/sst/cases", { params: filter ? { status: filter } : {} }).then((r) => setCases(r.data));
  }, [filter]);

  return (
    <>
      <PageHeader
        title="Casos y alertas"
        subtitle="Información confidencial. Cada consulta y cambio queda en el registro de auditoría."
      />
      <div className="mb-4 flex gap-2">
        {[["", "Todos"], ["abierta", "Abiertos"], ["seguimiento", "En seguimiento"], ["cerrada", "Cerrados"]].map(([v, l]) => (
          <button
            key={v}
            onClick={() => setFilter(v)}
            className={`rounded-full px-4 py-1.5 text-sm ring-1 ${filter === v ? "bg-teal-600 text-white ring-teal-600" : "bg-white text-slate-600 ring-slate-200"}`}
          >
            {l}
          </button>
        ))}
      </div>
      {!cases ? (
        <Spinner />
      ) : cases.length === 0 ? (
        <Card><p className="text-center text-sm text-slate-400">No hay casos en esta vista.</p></Card>
      ) : (
        <div className="space-y-4">
          {cases.map((c) => (
            <CaseCard key={c.id} item={c} onChange={(d) => setCases((l) => l.map((x) => (x.id === d.id ? d : x)))} />
          ))}
        </div>
      )}
    </>
  );
}
