import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";
import ConsentGate from "../components/ConsentGate";
import { Card, PageHeader, RiskBadge, btnPrimary } from "../components/ui";

const QUESTIONS = [
  { key: "stress_level", label: "Nivel de estrés", low: "Tranquilo", high: "Muy estresado" },
  { key: "fatigue_level", label: "Nivel de fatiga", low: "Descansado", high: "Agotado" },
  { key: "emotional_state", label: "Estado emocional", low: "Muy bajo", high: "Muy bien" },
  { key: "workload_level", label: "Carga laboral", low: "Ligera", high: "Excesiva" },
];

function QuestionnaireForm() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [values, setValues] = useState({
    stress_level: 3,
    fatigue_level: 3,
    emotional_state: 3,
    workload_level: 3,
  });

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const { data } = await api.post("/api/wellness/questionnaire", values);
      setResult(data);
    } catch (err) {
      setError(err.response?.data?.detail || "No se pudo enviar el cuestionario");
    } finally {
      setLoading(false);
    }
  }

  if (result) {
    return (
      <>
        <PageHeader title="¡Gracias por responder!" />
        <Card className="text-center">
          <p className="mb-3 text-sm text-slate-500">Tu resultado de hoy</p>
          <RiskBadge category={result.risk_category} />
          <p className="mt-4 text-sm text-slate-500">
            {result.risk_category === "alto"
              ? "Hoy te sientes cargado. Considera hacer una pausa activa y hablar con tu coordinador si lo necesitas."
              : "Sigue cuidándote: una pausa activa al día marca la diferencia."}
          </p>
          <div className="mt-6">
            <button className={btnPrimary} onClick={() => navigate("/inicio")}>
              Volver al inicio
            </button>
          </div>
        </Card>
      </>
    );
  }

  return (
    <>
      <PageHeader title="Cuestionario diario" subtitle="¿Cómo te sientes hoy? Solo tú ves tus respuestas individuales." />
      <Card>
        <form onSubmit={handleSubmit} className="space-y-7">
          {QUESTIONS.map((q) => (
            <div key={q.key}>
              <div className="flex items-baseline justify-between">
                <label className="font-medium text-slate-800">{q.label}</label>
                <span className="text-lg font-bold text-teal-600">{values[q.key]}</span>
              </div>
              <input
                type="range"
                min="1"
                max="5"
                value={values[q.key]}
                onChange={(e) => setValues({ ...values, [q.key]: Number(e.target.value) })}
                className="mt-2 w-full accent-teal-600"
              />
              <div className="flex justify-between text-xs text-slate-400">
                <span>{q.low}</span>
                <span>{q.high}</span>
              </div>
            </div>
          ))}
          {error && <p className="rounded-xl bg-rose-50 px-4 py-2 text-sm text-rose-700">{error}</p>}
          <button type="submit" disabled={loading} className={`${btnPrimary} w-full py-3`}>
            {loading ? "Enviando…" : "Enviar cuestionario"}
          </button>
        </form>
      </Card>
    </>
  );
}

export default function Questionnaire() {
  return (
    <ConsentGate>
      <QuestionnaireForm />
    </ConsentGate>
  );
}
