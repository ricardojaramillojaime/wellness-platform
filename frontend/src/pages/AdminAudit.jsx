import React, { useEffect, useState } from "react";
import api from "../services/api";
import { Card, PageHeader, ROLE_LABEL, Spinner } from "../components/ui";

const LABEL = {
  "consent.granted": "Autorizó el tratamiento de datos",
  "consent.revoked": "Revocó su consentimiento",
  "data.export": "Descargó sus datos",
  "data.delete": "Borró sus datos de salud",
  "sst.cases.list": "Consultó la lista de casos",
  "sst.case.update": "Actualizó un caso",
  "shifts.update": "Modificó un turno",
  "report.pdf": "Generó el informe PDF",
  "seed.demo": "Carga de datos de demostración",
};

export default function AdminAudit() {
  const [rows, setRows] = useState(null);

  useEffect(() => {
    api.get("/api/audit?limit=200").then((r) => setRows(r.data));
  }, []);

  if (!rows) return <Spinner />;

  return (
    <>
      <PageHeader
        title="Registro de auditoría"
        subtitle="Quién accedió o cambió qué. Nunca incluye valores de salud."
      />
      <Card className="overflow-x-auto !p-0">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
            <tr>
              <th className="px-4 py-3">Fecha</th>
              <th className="px-4 py-3">Quién</th>
              <th className="px-4 py-3">Acción</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {rows.map((r, i) => (
              <tr key={i}>
                <td className="whitespace-nowrap px-4 py-2 text-slate-500">
                  {new Date(r.at + "Z").toLocaleString("es", { dateStyle: "short", timeStyle: "short" })}
                </td>
                <td className="px-4 py-2">
                  <p className="font-medium text-slate-800">{r.actor}</p>
                  <p className="text-xs text-slate-400">{ROLE_LABEL[r.actor_role] || ""}</p>
                </td>
                <td className="px-4 py-2 text-slate-700">
                  {LABEL[r.action] || r.action}
                  {r.detail && <span className="text-slate-400"> · {r.detail.replace(/(\d+) cases/, "$1 casos").replace("synthetic demo data created", "datos sintéticos creados")}</span>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </>
  );
}
