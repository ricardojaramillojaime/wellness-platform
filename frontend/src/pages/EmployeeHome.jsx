import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";
import { Card, PageHeader, RiskBadge, Spinner, Stat, btnPrimary } from "../components/ui";

const DAILY_BREAK_GOAL = 2;

export default function EmployeeHome() {
  const { user } = useAuth();
  const [summary, setSummary] = useState(null);
  const [history, setHistory] = useState([]);
  const [points, setPoints] = useState(null);
  const [shift, setShift] = useState(null);
  const [pulse, setPulse] = useState(null);

  useEffect(() => {
    Promise.all([
      api.get("/api/wellness/summary"),
      api.get("/api/wellness/questionnaire/history"),
      api.get("/api/gamification/profile"),
      api.get("/api/shifts/me"),
      api.get("/api/wellness/pulse/latest"),
    ]).then(([s, h, g, sh, p]) => {
      setShift(sh.data);
      setPulse(p.data);
      setSummary(s.data);
      setHistory(
        [...h.data].reverse().slice(-14).map((q) => ({
          day: new Date(q.completed_at).toLocaleDateString("es", { day: "2-digit", month: "short" }),
          Estrés: q.stress_level,
          Fatiga: q.fatigue_level,
          "Estado emocional": q.emotional_state,
        })),
      );
      setPoints(g.data);
    });
  }, []);

  if (!summary || !points || !shift || !pulse) return <Spinner />;
  const needsBreak = summary.breaks_completed_today < DAILY_BREAK_GOAL;

  return (
    <>
      <PageHeader
        title={`Hola, ${user.full_name.split(" ")[0]} 👋`}
        subtitle="Así va tu bienestar hoy. Tus respuestas son personales y confidenciales."
      />

      {shift.days.length > 0 && (
        <p
          className={`mb-4 rounded-xl px-4 py-3 text-sm ${
            shift.on_shift && needsBreak ? "bg-teal-50 text-teal-800" : "bg-slate-100 text-slate-500"
          }`}
        >
          {shift.on_shift
            ? needsBreak
              ? "⏰ Estás en turno: es un buen momento para tu pausa activa."
              : "✅ Ya cumpliste tus pausas de hoy. ¡Bien hecho!"
            : "🌙 Estás fuera de turno: no recibirás recordatorios (Ley 2191/2022)."}
        </p>
      )}

      <div className="grid gap-4 md:grid-cols-3">
        <Card title="Cuestionario de hoy">
          {summary.answered_today ? (
            <div className="space-y-2">
              <p className="text-sm text-slate-500">Ya lo completaste. ¡Gracias!</p>
              <RiskBadge category={summary.today_risk} />
            </div>
          ) : (
            <div className="space-y-3">
              <p className="text-sm text-slate-500">Tarda menos de un minuto.</p>
              <Link to="/cuestionario" className={btnPrimary}>
                Completar ahora
              </Link>
            </div>
          )}
        </Card>

        <Card title="Pausas activas">
          <p className="text-3xl font-bold text-slate-900">
            {summary.breaks_completed_today}
            <span className="text-lg font-medium text-slate-400"> / {DAILY_BREAK_GOAL}</span>
          </p>
          <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-100">
            <div
              className="h-full rounded-full bg-teal-500 transition-all"
              style={{
                width: `${Math.min(100, (summary.breaks_completed_today / DAILY_BREAK_GOAL) * 100)}%`,
              }}
            />
          </div>
          <Link to="/pausas" className="mt-4 inline-block text-sm font-semibold text-teal-700">
            Hacer una pausa →
          </Link>
        </Card>

        <Card title={`Nivel ${points.level}`} subtitle={`${points.total_points} puntos`}>
          <div className="h-2 overflow-hidden rounded-full bg-slate-100">
            <div
              className="h-full rounded-full bg-amber-400"
              style={{ width: `${100 - points.points_to_next_level}%` }}
            />
          </div>
          <p className="mt-2 text-xs text-slate-400">
            {points.points_to_next_level} puntos para el siguiente nivel
          </p>
        </Card>
      </div>

      <Card title="Pulso semanal WHO-5" subtitle="Cómo te has sentido estas últimas semanas" className="mt-4"
        action={<Link to="/pulso" className="text-sm font-semibold text-teal-700">{pulse.answered_this_week ? "Ver resultado →" : "Responder →"}</Link>}>
        {pulse.latest ? (
          <p className="text-sm text-slate-600">Último índice: <b className="text-slate-900">{pulse.latest.score_pct}/100</b></p>
        ) : (
          <p className="text-sm text-slate-400">Aún no has respondido el pulso. Son 5 preguntas.</p>
        )}
      </Card>

      <Card title="Tu evolución" subtitle="Últimos 14 registros (1 = bajo, 5 = alto)" className="mt-4">
        {history.length < 2 ? (
          <p className="py-10 text-center text-sm text-slate-400">
            Completa el cuestionario unos días para ver tu tendencia.
          </p>
        ) : (
          <div className="h-72">
            <ResponsiveContainer>
              <LineChart data={history}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="day" tick={{ fontSize: 12 }} />
                <YAxis domain={[1, 5]} ticks={[1, 2, 3, 4, 5]} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="Estrés" stroke="#f43f5e" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="Fatiga" stroke="#f59e0b" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="Estado emocional" stroke="#0d9488" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </Card>

      <p className="mt-6 text-xs text-slate-400">
        Esta plataforma es complementaria y no sustituye la batería de riesgo psicosocial (Res. 2764/2022).
      </p>
    </>
  );
}
