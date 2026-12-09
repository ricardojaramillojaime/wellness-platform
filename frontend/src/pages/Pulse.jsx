import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";
import ConsentGate from "../components/ConsentGate";
import { Card, PageHeader, Spinner, btnPrimary } from "../components/ui";

const SCALE = [
  [5, "Todo el tiempo"],
  [4, "La mayor parte"],
  [3, "Más de la mitad"],
  [2, "Menos de la mitad"],
  [1, "De vez en cuando"],
  [0, "Nunca"],
];

function level(pct) {
  if (pct < 50) return { text: "Bienestar bajo", tone: "text-rose-600", tip: "Considera hablar con tu coordinador o con el profesional de SST. Estás a tiempo." };
  if (pct < 72) return { text: "Bienestar moderado", tone: "text-amber-600", tip: "Aprovecha tus pausas activas esta semana." };
  return { text: "Buen bienestar", tone: "text-emerald-600", tip: "¡Sigue así!" };
}

function PulseForm() {
  const navigate = useNavigate();
  const [info, setInfo] = useState(null);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/api/wellness/pulse/latest").then((r) => setInfo(r.data));
  }, []);

  if (!info) return <Spinner />;

  async function submit(e) {
    e.preventDefault();
    setError("");
    try {
      const { data } = await api.post("/api/wellness/pulse", answers);
      setResult(data.score_pct);
    } catch (err) {
      setError(err.response?.data?.detail || "No se pudo enviar");
    }
  }

  const shown = result ?? (info.answered_this_week ? info.latest?.score_pct : null);
  if (shown !== null && shown !== undefined) {
    const l = level(shown);
    return (
      <>
        <PageHeader title="Pulso semanal de bienestar" />
        <Card className="text-center">
          <p className="text-sm text-slate-500">Tu índice de bienestar esta semana</p>
          <p className={`my-2 text-6xl font-bold ${l.tone}`}>{shown}</p>
          <p className={`font-semibold ${l.tone}`}>{l.text}</p>
          <p className="mx-auto mt-2 max-w-md text-sm text-slate-500">{l.tip}</p>
          <button className={`${btnPrimary} mt-6`} onClick={() => navigate("/inicio")}>
            Volver al inicio
          </button>
        </Card>
      </>
    );
  }

  const complete = info.items.every((_, i) => answers[`q${i + 1}`] !== undefined);
  return (
    <>
      <PageHeader
        title="Pulso semanal de bienestar"
        subtitle="Cinco preguntas sobre cómo te has sentido durante las últimas 2 semanas (índice WHO-5)."
      />
      <form onSubmit={submit} className="space-y-4">
        {info.items.map((text, i) => (
          <Card key={i}>
            <p className="mb-3 font-medium text-slate-800">{text}</p>
            <div className="flex flex-wrap gap-2">
              {SCALE.map(([value, label]) => (
                <button
                  type="button"
                  key={value}
                  onClick={() => setAnswers({ ...answers, [`q${i + 1}`]: value })}
                  className={`rounded-full px-3 py-1.5 text-sm ring-1 transition ${
                    answers[`q${i + 1}`] === value
                      ? "bg-teal-600 text-white ring-teal-600"
                      : "bg-white text-slate-600 ring-slate-200 hover:bg-slate-50"
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </Card>
        ))}
        {error && <p className="rounded-xl bg-rose-50 px-4 py-2 text-sm text-rose-700">{error}</p>}
        <button disabled={!complete} className={`${btnPrimary} w-full py-3`}>
          Enviar pulso
        </button>
      </form>
    </>
  );
}

export default function Pulse() {
  return (
    <ConsentGate>
      <PulseForm />
    </ConsentGate>
  );
}
