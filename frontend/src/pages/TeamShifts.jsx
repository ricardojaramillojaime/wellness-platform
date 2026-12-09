import React, { useEffect, useState } from "react";
import api from "../services/api";
import { Card, PageHeader, Spinner, btnGhost, btnPrimary } from "../components/ui";
import { WEEKDAYS } from "./MyShift";

function hoursOf(start, end) {
  const [sh, sm] = start.split(":").map(Number);
  const [eh, em] = end.split(":").map(Number);
  const a = sh * 60 + sm;
  const b = eh * 60 + em;
  return (b > a ? b - a : b + 1440 - a) / 60;
}

function Editor({ person, onSaved, onCancel }) {
  const first = person.days[0];
  const [days, setDays] = useState(person.days.map((d) => d.weekday));
  const [start, setStart] = useState(first?.start || "07:00");
  const [end, setEnd] = useState(first?.end || "15:00");
  const [error, setError] = useState("");
  const total = start !== end ? days.length * hoursOf(start, end) : 0;

  const toggle = (i) => setDays((d) => (d.includes(i) ? d.filter((x) => x !== i) : [...d, i]));

  async function save() {
    setError("");
    try {
      const { data } = await api.put(`/api/shifts/${person.id}`, {
        days: days.map((weekday) => ({ weekday, start, end })),
      });
      onSaved(data);
    } catch (e) {
      const d = e.response?.data?.detail;
      setError(typeof d === "string" ? d : "Revisa los datos del turno");
    }
  }

  return (
    <div className="mt-3 rounded-xl bg-slate-50 p-4">
      <div className="flex flex-wrap gap-2">
        {WEEKDAYS.map((n, i) => (
          <button
            key={n}
            type="button"
            onClick={() => toggle(i)}
            className={`rounded-lg px-3 py-1 text-sm ring-1 ${days.includes(i) ? "bg-teal-600 text-white ring-teal-600" : "bg-white text-slate-600 ring-slate-200"}`}
          >
            {n}
          </button>
        ))}
      </div>
      <div className="mt-3 flex flex-wrap items-center gap-3 text-sm">
        <label>
          Entrada <input type="time" value={start} onChange={(e) => setStart(e.target.value)} className="ml-1 rounded-lg border border-slate-200 px-2 py-1" />
        </label>
        <label>
          Salida <input type="time" value={end} onChange={(e) => setEnd(e.target.value)} className="ml-1 rounded-lg border border-slate-200 px-2 py-1" />
        </label>
        <span className={total > 42 ? "font-semibold text-rose-600" : "text-slate-500"}>
          {total} h/semana {total > 42 && "· supera el máximo legal de 42 h"}
        </span>
      </div>
      {error && <p className="mt-2 text-sm text-rose-600">{error}</p>}
      <div className="mt-3 flex gap-2">
        <button className={btnPrimary} onClick={save}>Guardar turno</button>
        <button className={btnGhost} onClick={onCancel}>Cancelar</button>
      </div>
    </div>
  );
}

export default function TeamShifts() {
  const [team, setTeam] = useState(null);
  const [editing, setEditing] = useState(null);

  useEffect(() => {
    api.get("/api/shifts/team").then((r) => setTeam(r.data));
  }, []);

  if (!team) return <Spinner />;
  const over = team.filter((p) => p.over_limit).length;

  return (
    <>
      <PageHeader
        title="Turnos del equipo"
        subtitle="Controla que nadie supere las 42 horas semanales (Ley 2101/2021) y que los recordatorios respeten el turno."
      />
      {over > 0 && (
        <p className="mb-4 rounded-xl bg-rose-50 px-4 py-2 text-sm text-rose-700">
          {over} {over === 1 ? "persona supera" : "personas superan"} el máximo legal de 42 horas.
        </p>
      )}
      <Card className="!p-0">
        <ul className="divide-y divide-slate-100">
          {team.map((p) => (
            <li key={p.id} className="p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <p className="font-medium text-slate-900">{p.name}</p>
                  <p className="text-xs text-slate-400">
                    {p.department || "Sin área"} ·{" "}
                    {p.days.length ? `${p.days.map((d) => WEEKDAYS[d.weekday]).join(" ")} ${p.days[0].start}–${p.days[0].end}` : "Sin turno cargado"}
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  <span className={`rounded-full px-3 py-1 text-xs font-semibold ${p.over_limit ? "bg-rose-100 text-rose-700" : "bg-emerald-100 text-emerald-700"}`}>
                    {p.weekly_hours} h
                  </span>
                  <button className="text-sm font-semibold text-teal-700" onClick={() => setEditing(editing === p.id ? null : p.id)}>
                    Editar
                  </button>
                </div>
              </div>
              {editing === p.id && (
                <Editor
                  person={p}
                  onCancel={() => setEditing(null)}
                  onSaved={(data) => {
                    setTeam((t) => t.map((x) => (x.id === p.id ? { ...x, ...data } : x)));
                    setEditing(null);
                  }}
                />
              )}
            </li>
          ))}
        </ul>
      </Card>
    </>
  );
}
