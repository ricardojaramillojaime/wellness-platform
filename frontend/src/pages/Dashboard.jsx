import React from "react";
import { Link, useNavigate } from "react-router-dom";

export default function Dashboard() {
  const navigate = useNavigate();

  function handleLogout() {
    localStorage.removeItem("token");
    navigate("/login");
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <h1 className="text-xl font-bold text-gray-900">
                Wellness Platform
              </h1>
            </div>
            <div className="flex items-center">
              <button
                onClick={handleLogout}
                className="ml-4 px-4 py-2 text-sm text-white bg-red-600 rounded hover:bg-red-700"
              >
                Cerrar Sesión
              </button>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">
            Dashboard de Bienestar
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
            <div className="bg-white overflow-hidden shadow rounded-lg p-6">
              <h3 className="text-lg font-medium text-gray-900">
                Cuestionario Diario
              </h3>
              <p className="mt-1 text-sm text-gray-500">
                Registra tu estado emocional
              </p>
              <Link
                to="/questionnaire"
                className="mt-4 inline-block px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
              >
                Completar
              </Link>
            </div>

            <div className="bg-white overflow-hidden shadow rounded-lg p-6">
              <h3 className="text-lg font-medium text-gray-900">
                Pausas Activas
              </h3>
              <p className="mt-1 text-sm text-gray-500">
                Programa tus descansos
              </p>
              <button className="mt-4 inline-block px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700">
                Ver Pausas
              </button>
            </div>

            <div className="bg-white overflow-hidden shadow rounded-lg p-6">
              <h3 className="text-lg font-medium text-gray-900">Mi Perfil</h3>
              <p className="mt-1 text-sm text-gray-500">Gestiona tu cuenta</p>
              <button className="mt-4 inline-block px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700">
                Ver Perfil
              </button>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
