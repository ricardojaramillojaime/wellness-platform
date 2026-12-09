import React, { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";
import { Card, PageHeader, RISK, Spinner, Stat } from "../components/ui";

export default function TeamHome() {
  const { user } = useAuth();
  const [metrics, setMetrics] = useState(null);
  const [data, setData] = useState(null);

  useEffect(() => {
    Promise.all([api.get("/api/analytics/dashboard"), api.get("/api/analytics/trend?days=14")]).then(
      ([m, t]) => {
        setMetrics(m.data);
        setData(t.data);
      },
    );
  }, []);

  if (!metrics || !data) return <Spinner />;

  const trend = data.trend.map((r) => ({
    day: new Date(r.date + "T00:00:00").toLocaleDateString("es", { day: "2-digit", month: "short" }),
    Estrés: r.stress,
    Fatiga: r.fatigue,
    "Estado emocional": r.emotional,
  }));
  const pie = Object.entries(data.risk_distribution)
    .map(([k, v]) => ({ key: k, name: RISK[k].label, value: v }))
    .filter((x) => x.value > 0);
  const participation = metrics.total_users
    ? Math.round((metrics.active_today / metrics.total_users) * 100)
    : 0;

  return (
    <>
      <PageHeader
        title={user.role === "gerente" ? "Panel gerencial" : "Panel del equipo"}
        subtitle="Datos agregados de grupos de 5 o más personas. Nunca se muestran respuestas individuales."
      />

      {(metrics.insufficient_data || data.insufficient_data) && (
        <p className="mb-4 rounded-xl bg-amber-50 px-4 py-3 text-sm text-amber-800">
          Hay menos de {metrics.min_group} personas con respuestas en el periodo: por privacidad (k-anonimato) se ocultan los
          promedios y distribuciones.
        </p>
      )}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-5">
        <Stat label="Empleados activos" value={metrics.total_users} />
        <Stat
          label="Respondieron hoy"
          value={metrics.active_today}
          hint={`${participation}% de participación`}
          tone="teal"
        />
        <Stat label="Con riesgo alto hoy" value={metrics.high_risk_users ?? "—"} tone="rose" />
        <Stat
          label="Estrés promedio"
          value={metrics.average_stress ?? "—"}
          hint={`Fatiga ${metrics.average_fatigue ?? "—"} / 5`}
          tone="amber"
        />
        <Stat label="Bienestar WHO-5" value={data.wellbeing_pct ?? "—"} hint="Índice semanal, 0–100" tone="teal" />
      </div>

      <Card title="Tendencia del equipo" subtitle="Promedio diario, últimos 14 días" className="mt-4">
        <div className="h-72">
          <ResponsiveContainer>
            <LineChart data={trend}>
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
      </Card>

      <div className="mt-4 grid gap-4 md:grid-cols-2">
        <Card title="Distribución de riesgo" subtitle="Registros de los últimos 14 días">
          <div className="h-64">
            <ResponsiveContainer>
              <PieChart>
                <Pie data={pie} dataKey="value" nameKey="name" innerRadius={55} outerRadius={85} paddingAngle={3}>
                  {pie.map((e) => (
                    <Cell key={e.key} fill={RISK[e.key].color} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card title="Estrés y fatiga por área" subtitle="Promedio, últimos 14 días">
          <div className="h-64">
            <ResponsiveContainer>
              <BarChart data={data.departments}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="department" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 5]} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="stress" name="Estrés" fill="#f43f5e" radius={[6, 6, 0, 0]} />
                <Bar dataKey="fatigue" name="Fatiga" fill="#f59e0b" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>
    </>
  );
}
