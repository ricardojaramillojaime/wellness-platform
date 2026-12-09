import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";
import { Card, PageHeader, ROLE_LABEL, Spinner, Stat, btnPrimary } from "../components/ui";

export default function AdminHome() {
  const [users, setUsers] = useState(null);

  useEffect(() => {
    api.get("/api/users").then((r) => setUsers(r.data));
  }, []);

  if (!users) return <Spinner />;

  const count = (role) => users.filter((u) => u.role === role).length;
  const inactive = users.filter((u) => !u.is_active).length;

  return (
    <>
      <PageHeader
        title="Resumen de la plataforma"
        subtitle="Administras cuentas y roles. Por privacidad, no tienes acceso a datos de salud."
      />
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Stat label="Usuarios" value={users.length} />
        <Stat label="Empleados" value={count("colaborador")} tone="teal" />
        <Stat label="Coordinadores y gerentes" value={count("coordinador") + count("gerente")} />
        <Stat label="Cuentas inactivas" value={inactive} tone={inactive ? "rose" : "slate"} />
      </div>

      <Card title="Usuarios por rol" className="mt-4" action={<Link to="/usuarios" className={btnPrimary}>Gestionar usuarios</Link>}>
        <ul className="divide-y divide-slate-100">
          {Object.keys(ROLE_LABEL).map((r) => (
            <li key={r} className="flex items-center justify-between py-2 text-sm">
              <span className="text-slate-600">{ROLE_LABEL[r]}</span>
              <span className="font-semibold text-slate-900">{count(r)}</span>
            </li>
          ))}
        </ul>
      </Card>
    </>
  );
}
