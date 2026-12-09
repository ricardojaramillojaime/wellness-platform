import React, { useEffect, useState } from "react";
import api from "../services/api";
import { Card, PageHeader, Spinner, btnGhost, btnPrimary } from "../components/ui";

export default function Privacy() {
  const [granted, setGranted] = useState(null);
  const [msg, setMsg] = useState("");

  useEffect(() => {
    api.get("/api/privacy/consent").then((r) => setGranted(r.data.granted));
  }, []);

  async function toggle() {
    const next = !granted;
    await api.post("/api/privacy/consent", { granted: next });
    setGranted(next);
    setMsg(next ? "Consentimiento activado." : "Consentimiento revocado. No se recogerán nuevos datos de salud.");
  }

  async function download() {
    const { data } = await api.get("/api/privacy/export");
    const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
    const a = Object.assign(document.createElement("a"), { href: url, download: "mis-datos-wellness.json" });
    a.click();
    URL.revokeObjectURL(url);
  }

  async function erase() {
    if (!window.confirm("Se borrarán tus cuestionarios, pulsos, pausas y alertas. Esta acción no se puede deshacer. ¿Continuar?")) return;
    const { data } = await api.delete("/api/privacy/data");
    setGranted(false);
    setMsg(`Datos borrados (${data.deleted.questionnaires} cuestionarios, ${data.deleted.weekly_pulses} pulsos). Tu consentimiento quedó revocado.`);
  }

  if (granted === null) return <Spinner />;

  return (
    <>
      <PageHeader title="Privacidad y mis datos" subtitle="Tus derechos bajo la Ley 1581 de 2012 (habeas data)." />
      {msg && <p className="mb-4 rounded-xl bg-teal-50 px-4 py-2 text-sm text-teal-800">{msg}</p>}

      <Card title="Consentimiento" subtitle="Autorización para tratar tus datos de bienestar (política v1.0)">
        <div className="flex items-center justify-between gap-4">
          <p className="text-sm text-slate-600">
            Estado: <b className={granted ? "text-emerald-600" : "text-slate-500"}>{granted ? "Autorizado" : "No autorizado"}</b>
          </p>
          <button className={granted ? btnGhost : btnPrimary} onClick={toggle}>
            {granted ? "Revocar consentimiento" : "Autorizar"}
          </button>
        </div>
      </Card>

      <div className="mt-4 grid gap-4 md:grid-cols-2">
        <Card title="Descargar mis datos" subtitle="Derecho de acceso">
          <p className="mb-4 text-sm text-slate-500">Un archivo JSON con todo lo que guardamos sobre ti.</p>
          <button className={btnPrimary} onClick={download}>
            Descargar
          </button>
        </Card>
        <Card title="Borrar mis datos de salud" subtitle="Derecho de supresión">
          <p className="mb-4 text-sm text-slate-500">Elimina tus respuestas y alertas. Tu cuenta se conserva.</p>
          <button className="rounded-xl bg-rose-600 px-4 py-2 text-sm font-semibold text-white hover:bg-rose-700" onClick={erase}>
            Borrar datos
          </button>
        </Card>
      </div>

      <Card title="Cómo protegemos tu información" className="mt-4">
        <ul className="list-disc space-y-1 pl-5 text-sm text-slate-600">
          <li>Tu coordinador solo ve promedios de grupos de 5 o más personas.</li>
          <li>El administrador gestiona cuentas, pero no ve datos de salud.</li>
          <li>Si un profesional de SST consulta un caso, el acceso queda en un registro de auditoría.</li>
          <li>Tus datos no se usan para decisiones laborales.</li>
        </ul>
      </Card>
    </>
  );
}
