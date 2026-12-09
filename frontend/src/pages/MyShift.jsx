import React, { useEffect, useState } from "react";
import api from "../services/api";
import { Card, PageHeader, Spinner } from "../components/ui";

export const WEEKDAYS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"];

export default function MyShift() {
  const [shift, setShift] = useState(null);

  useEffect(() => {
    api.get("/api/shifts/me").then((r) => setShift(r.data));
  }, []);

  if (!shift) return <Spinner />;
  const byDay = Object.fromEntries(shift.days.map((d) => [d.weekday, d]));

  return (
    <>
      <PageHeader title="Mi turno" subtitle="Solo recibes recordatorios dentro de tu turno (derecho a la desconexión, Ley 2191/2022)." />
      <Card
        title={shift.on_shift ? "Estás en turno" : "Estás fuera de turno"}
        subtitle={shift.on_shift ? "Te recordaremos tus pausas activas." : "No se envían recordatorios ni requerimientos."}
      >
        <div className="grid grid-cols-7 gap-2 text-center">
          {WEEKDAYS.map((name, i) => (
            <div key={name} className={`rounded-xl p-2 text-xs ${byDay[i] ? "bg-teal-50 text-teal-800" : "bg-slate-50 text-slate-400"}`}>
              <p className="font-semibold">{name}</p>
              <p className="mt-1">{byDay[i] ? `${byDay[i].start}–${byDay[i].end}` : "Libre"}</p>
            </div>
          ))}
        </div>
        <p className="mt-4 text-sm text-slate-600">
          Horas por semana: <b className={shift.over_limit ? "text-rose-600" : "text-slate-900"}>{shift.weekly_hours} h</b>{" "}
          <span className="text-slate-400">(máximo legal {shift.limit} h, Ley 2101/2021)</span>
        </p>
        {shift.over_limit && (
          <p className="mt-2 rounded-xl bg-rose-50 px-4 py-2 text-sm text-rose-700">
            Tu turno supera el máximo legal. Habla con tu coordinador.
          </p>
        )}
        {shift.days.length === 0 && <p className="mt-2 text-sm text-slate-400">Tu coordinador aún no ha cargado tu turno.</p>}
      </Card>
    </>
  );
}
