import React, { useCallback, useEffect, useRef, useState } from "react";
import api from "../services/api";
import { Card, PageHeader, btnGhost, btnPrimary } from "../components/ui";

const CATALOG = [
  { type: "voz", icon: "🗣️", title: "Descanso de voz", minutes: 5, text: "Silencio vocal, toma agua tibia y haz un bostezo suave para relajar la garganta." },
  { type: "auditiva", icon: "🎧", title: "Descanso de diadema", minutes: 5, text: "Quítate la diadema, masajea suavemente las orejas y descansa en silencio." },
  { type: "visual", icon: "👀", title: "Descanso visual (20-20-20)", minutes: 5, text: "Cada 20 minutos mira algo a 6 metros durante 20 segundos; parpadea con calma." },
  { type: "munecas", icon: "✋", title: "Manos y muñecas", minutes: 5, text: "Rota las muñecas, abre y cierra los dedos y estira antebrazos. Previene el túnel del carpo." },
  { type: "estiramiento", icon: "🤸", title: "Cuello, hombros y espalda", minutes: 10, text: "Levántate y estira cuello, hombros y espalda. Sin forzar ni rebotar." },
  { type: "respiracion", icon: "🌬️", title: "Respiración guiada", minutes: 5, text: "Inhala 4 s, sostén 4 s, exhala 6 s. Repite con los ojos cerrados." },
  { type: "mental", icon: "🧠", title: "Pausa mental", minutes: 10, text: "Desconecta: camina, toma agua o escucha una canción. Sin pantallas." },
];

const fmt = (s) => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;

export default function Breaks() {
  const [today, setToday] = useState([]);
  const [active, setActive] = useState(null); // { id, item, left }
  const [error, setError] = useState("");
  const timer = useRef(null);

  const load = useCallback(() => api.get("/api/wellness/breaks/today").then((r) => setToday(r.data)), []);
  useEffect(() => {
    load();
    return () => clearInterval(timer.current);
  }, [load]);

  const finish = useCallback(
    async (id) => {
      clearInterval(timer.current);
      await api.post(`/api/wellness/breaks/${id}/complete`);
      setActive(null);
      load();
    },
    [load],
  );

  async function start(item) {
    setError("");
    try {
      const { data } = await api.post("/api/wellness/breaks", {
        break_type: item.type,
        duration_minutes: item.minutes,
      });
      setActive({ id: data.id, item, left: item.minutes * 60 });
      timer.current = setInterval(() => {
        setActive((a) => (a ? { ...a, left: Math.max(0, a.left - 1) } : a));
      }, 1000);
    } catch (e) {
      setError(e.response?.data?.detail || "No se pudo iniciar la pausa");
    }
  }

  // Auto-complete when the countdown reaches zero.
  useEffect(() => {
    if (active && active.left === 0) finish(active.id);
  }, [active, finish]);

  function cancel() {
    clearInterval(timer.current);
    setActive(null);
  }

  const done = today.filter((b) => b.completed).length;

  return (
    <>
      <PageHeader
        title="Pausas activas"
        subtitle="Pausas pensadas para el trabajo en call center. Meta: 2 al día (Res. 1843/2025)."
      />
      {error && <p className="mb-4 rounded-xl bg-rose-50 px-4 py-2 text-sm text-rose-700">{error}</p>}

      {active ? (
        <Card className="text-center">
          <p className="text-5xl">{active.item.icon}</p>
          <h2 className="mt-2 text-xl font-bold text-slate-900">{active.item.title}</h2>
          <p className="mx-auto mt-1 max-w-md text-sm text-slate-500">{active.item.text}</p>
          <p className="my-6 font-mono text-6xl font-bold text-teal-600">{fmt(active.left)}</p>
          <div className="flex justify-center gap-3">
            <button className={btnPrimary} onClick={() => finish(active.id)}>
              Terminé
            </button>
            <button className={btnGhost} onClick={cancel}>
              Cancelar
            </button>
          </div>
        </Card>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2">
          {CATALOG.map((c) => (
            <Card key={c.type}>
              <div className="flex items-start gap-3">
                <span className="text-3xl">{c.icon}</span>
                <div className="flex-1">
                  <h3 className="font-semibold text-slate-900">{c.title}</h3>
                  <p className="mt-1 text-sm text-slate-500">{c.text}</p>
                  <div className="mt-3 flex items-center justify-between">
                    <span className="text-xs font-medium text-slate-400">{c.minutes} min</span>
                    <button className={btnPrimary} onClick={() => start(c)}>
                      Iniciar
                    </button>
                  </div>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Card title="Pausas de hoy" subtitle={`${done} completadas`} className="mt-6">
        {today.length === 0 ? (
          <p className="text-sm text-slate-400">Todavía no has hecho ninguna pausa hoy.</p>
        ) : (
          <ul className="divide-y divide-slate-100">
            {today.map((b) => (
              <li key={b.id} className="flex items-center justify-between py-2 text-sm">
                <span className="capitalize text-slate-700">{b.break_type}</span>
                <span className={b.completed ? "font-medium text-emerald-600" : "text-slate-400"}>
                  {b.completed ? "✓ Completada" : "Sin terminar"}
                </span>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </>
  );
}
