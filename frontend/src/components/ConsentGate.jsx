import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";
import { Card, PageHeader, Spinner, btnGhost, btnPrimary } from "./ui";

// Health data is only collected after prior, express and optional consent (Ley 1581 de 2012).
export default function ConsentGate({ children }) {
  const navigate = useNavigate();
  const [granted, setGranted] = useState(null);

  useEffect(() => {
    api.get("/api/privacy/consent").then((r) => setGranted(r.data.granted));
  }, []);

  async function accept() {
    await api.post("/api/privacy/consent", { granted: true });
    setGranted(true);
  }

  if (granted === null) return <Spinner />;
  if (granted) return children;

  return (
    <>
      <PageHeader title="Antes de empezar" subtitle="Necesitamos tu autorización para tratar datos de bienestar." />
      <Card>
        <ul className="list-disc space-y-2 pl-5 text-sm text-slate-600">
          <li>
            <b>Qué datos:</b> tus respuestas del cuestionario diario y del pulso semanal (datos de salud, considerados
            sensibles por la Ley 1581 de 2012).
          </li>
          <li>
            <b>Para qué:</b> darte seguimiento y activar apoyo si lo necesitas. <b>Nunca</b> para decisiones laborales
            (contratación, sanciones o despidos).
          </li>
          <li>
            <b>Quién los ve:</b> tú ves el detalle. Tu coordinador solo ve datos agregados de grupos de 5 o más
            personas. Un profesional de SST puede ver un caso si el riesgo es alto, y cada acceso queda registrado.
          </li>
          <li>
            <b>Es opcional:</b> puedes no aceptar y seguir usando las pausas. Puedes revocarlo, descargar o borrar tus
            datos cuando quieras desde <i>Privacidad</i>.
          </li>
        </ul>
        <div className="mt-6 flex gap-3">
          <button className={btnPrimary} onClick={accept}>
            Acepto
          </button>
          <button className={btnGhost} onClick={() => navigate("/inicio")}>
            No acepto
          </button>
        </div>
      </Card>
    </>
  );
}
