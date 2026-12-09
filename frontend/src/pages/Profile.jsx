import React, { useEffect, useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";
import { Card, PageHeader, ROLE_LABEL } from "../components/ui";

export default function Profile() {
  const { user } = useAuth();
  const [points, setPoints] = useState(null);

  useEffect(() => {
    if (user.role === "colaborador") api.get("/api/gamification/profile").then((r) => setPoints(r.data));
  }, [user.role]);

  return (
    <>
      <PageHeader title="Mi perfil" />
      <Card>
        <div className="flex items-center gap-4">
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-teal-100 text-2xl font-bold text-teal-700">
            {user.full_name[0]}
          </div>
          <div>
            <p className="text-lg font-semibold text-slate-900">{user.full_name}</p>
            <p className="text-sm text-slate-500">{user.email}</p>
            <p className="mt-1 text-xs font-semibold uppercase tracking-wide text-teal-700">
              {ROLE_LABEL[user.role]}
              {user.department ? ` · ${user.department}` : ""}
            </p>
          </div>
        </div>
      </Card>

      {points && (
        <Card title="Tu progreso" subtitle={`Nivel ${points.level} · ${points.total_points} puntos`} className="mt-4">
          {points.badges.length === 0 ? (
            <p className="text-sm text-slate-400">Aún no tienes insignias. ¡Completa tu primer registro!</p>
          ) : (
            <div className="flex flex-wrap gap-2">
              {points.badges.map((b) => (
                <span key={b.id} className="rounded-full bg-amber-100 px-3 py-1 text-sm font-medium text-amber-800">
                  🏅 {b.name}
                </span>
              ))}
            </div>
          )}
          <p className="mt-4 text-xs text-slate-400">Los puntos son solo para motivarte: no hay ranking ni penalizaciones.</p>
        </Card>
      )}
    </>
  );
}
