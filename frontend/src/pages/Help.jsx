import React from "react";
import { Card, PageHeader } from "../components/ui";

// TODO before publishing: verify these lines are still active and add your company's own contacts.
const LINES = [
  { name: "Emergencias", value: "123", note: "Si hay un riesgo inmediato para tu vida o la de alguien más." },
  { name: "Línea 192, opción 4", value: "192", note: "Orientación en salud mental del Ministerio de Salud." },
  { name: "Línea 106", value: "106", note: "Escucha y apoyo emocional (Bogotá)." },
];

export default function Help() {
  return (
    <>
      <PageHeader title="Recursos de ayuda" subtitle="No tienes que pasar por esto solo(a)." />
      <div className="grid gap-4 sm:grid-cols-3">
        {LINES.map((l) => (
          <Card key={l.name}>
            <p className="text-sm font-semibold text-slate-900">{l.name}</p>
            <p className="my-1 text-3xl font-bold text-teal-600">{l.value}</p>
            <p className="text-xs text-slate-500">{l.note}</p>
          </Card>
        ))}
      </div>

      <Card title="Primeros auxilios emocionales (en una pausa)" className="mt-4">
        <ol className="list-decimal space-y-1 pl-5 text-sm text-slate-600">
          <li>Respira: inhala 4 segundos, sostén 4, exhala 6. Repite 5 veces.</li>
          <li>Nombra lo que sientes, sin juzgarlo.</li>
          <li>Aléjate un momento de la pantalla y toma agua.</li>
          <li>Cuéntale a alguien de confianza o a tu coordinador cómo te sientes.</li>
        </ol>
      </Card>

      <Card title="Dentro de tu empresa" className="mt-4">
        <p className="text-sm text-slate-600">
          Puedes pedir apoyo al <b>profesional de Seguridad y Salud en el Trabajo</b> o a tu <b>coordinador</b>. Si el
          cuestionario muestra un riesgo alto, el profesional de SST recibirá un aviso confidencial para contactarte; esa
          consulta queda registrada.
        </p>
        <p className="mt-3 text-xs text-slate-400">
          Esta plataforma es complementaria y no sustituye la atención de un profesional de la salud.
        </p>
      </Card>
    </>
  );
}
