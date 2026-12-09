import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";

export default function Questionnaire() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [submitted, setSubmitted] = useState(false);

  const [formData, setFormData] = useState({
    stress_level: 3,
    fatigue_level: 3,
    emotional_state: 3,
    workload_level: 3,
  });

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);

    try {
      await api.post("/api/wellness/questionnaire", null, { params: formData });
      setSubmitted(true);
      setTimeout(() => navigate("/dashboard"), 2000);
    } catch (error) {
      alert(error.response?.data?.detail || "Error al enviar");
    } finally {
      setLoading(false);
    }
  }

  if (submitted) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-green-100">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-green-800">
            ¡Cuestionario Completado!
          </h2>
          <p className="text-green-600 mt-2">Redirigiendo...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="max-w-2xl mx-auto bg-white rounded-lg shadow p-8">
        <h1 className="text-2xl font-bold text-gray-900 mb-6">
          Cuestionario Diario
        </h1>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700">
              Nivel de Estrés (1-5)
            </label>
            <input
              type="range"
              min="1"
              max="5"
              value={formData.stress_level}
              onChange={(e) =>
                setFormData({
                  ...formData,
                  stress_level: parseInt(e.target.value),
                })
              }
              className="w-full"
            />
            <p className="text-center text-sm text-gray-600">
              {formData.stress_level}
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">
              Nivel de Fatiga (1-5)
            </label>
            <input
              type="range"
              min="1"
              max="5"
              value={formData.fatigue_level}
              onChange={(e) =>
                setFormData({
                  ...formData,
                  fatigue_level: parseInt(e.target.value),
                })
              }
              className="w-full"
            />
            <p className="text-center text-sm text-gray-600">
              {formData.fatigue_level}
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">
              Estado Emocional (1-5)
            </label>
            <input
              type="range"
              min="1"
              max="5"
              value={formData.emotional_state}
              onChange={(e) =>
                setFormData({
                  ...formData,
                  emotional_state: parseInt(e.target.value),
                })
              }
              className="w-full"
            />
            <p className="text-center text-sm text-gray-600">
              {formData.emotional_state}
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">
              Carga Laboral (1-5)
            </label>
            <input
              type="range"
              min="1"
              max="5"
              value={formData.workload_level}
              onChange={(e) =>
                setFormData({
                  ...formData,
                  workload_level: parseInt(e.target.value),
                })
              }
              className="w-full"
            />
            <p className="text-center text-sm text-gray-600">
              {formData.workload_level}
            </p>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 px-4 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? "Enviando..." : "Enviar Cuestionario"}
          </button>
        </form>

        <button
          onClick={() => navigate("/dashboard")}
          className="mt-4 w-full py-2 text-gray-600 hover:text-gray-800"
        >
          Volver al Dashboard
        </button>
      </div>
    </div>
  );
}
