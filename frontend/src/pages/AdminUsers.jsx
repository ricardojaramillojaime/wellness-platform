import React, { useEffect, useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";
import { Card, PageHeader, ROLE_LABEL, Spinner } from "../components/ui";

export default function AdminUsers() {
  const { user: me } = useAuth();
  const [users, setUsers] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/api/users").then((r) => setUsers(r.data));
  }, []);

  async function change(id, path, body) {
    setError("");
    try {
      const { data } = await api.patch(`/api/users/${id}/${path}`, body);
      setUsers((list) => list.map((u) => (u.id === id ? data : u)));
    } catch (e) {
      setError(e.response?.data?.detail || "No se pudo guardar el cambio");
    }
  }

  if (!users) return <Spinner />;

  return (
    <>
      <PageHeader title="Usuarios y roles" subtitle="Asigna roles y activa o desactiva cuentas." />
      {error && (
        <p className="mb-4 rounded-xl bg-rose-50 px-4 py-2 text-sm text-rose-700">{error}</p>
      )}
      <Card className="overflow-x-auto !p-0">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
            <tr>
              <th className="px-4 py-3">Usuario</th>
              <th className="px-4 py-3">Área</th>
              <th className="px-4 py-3">Rol</th>
              <th className="px-4 py-3">Estado</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {users.map((u) => {
              const self = u.id === me.id;
              return (
                <tr key={u.id}>
                  <td className="px-4 py-3">
                    <p className="font-medium text-slate-900">
                      {u.full_name} {self && <span className="text-xs text-slate-400">(tú)</span>}
                    </p>
                    <p className="text-xs text-slate-400">{u.email}</p>
                  </td>
                  <td className="px-4 py-3 text-slate-600">{u.department || "—"}</td>
                  <td className="px-4 py-3">
                    <select
                      value={u.role}
                      disabled={self}
                      onChange={(e) => change(u.id, "role", { role: e.target.value })}
                      className="rounded-lg border border-slate-200 bg-white px-2 py-1 text-sm disabled:bg-slate-50"
                    >
                      {Object.entries(ROLE_LABEL).map(([k, v]) => (
                        <option key={k} value={k}>
                          {v}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="px-4 py-3">
                    <button
                      disabled={self}
                      onClick={() => change(u.id, "status", { is_active: !u.is_active })}
                      className={`rounded-full px-3 py-1 text-xs font-semibold disabled:opacity-40 ${
                        u.is_active ? "bg-emerald-100 text-emerald-700" : "bg-slate-200 text-slate-600"
                      }`}
                    >
                      {u.is_active ? "Activo" : "Inactivo"}
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </Card>
    </>
  );
}
