import React from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import Layout from "./components/Layout";
import { Spinner } from "./components/ui";
import Login from "./pages/Login";
import Home from "./pages/Home";
import Questionnaire from "./pages/Questionnaire";
import Breaks from "./pages/Breaks";
import Profile from "./pages/Profile";
import AdminUsers from "./pages/AdminUsers";

function Protected() {
  const { isAuthenticated, user, loading } = useAuth();
  if (!isAuthenticated) return <Navigate to="/login" />;
  if (loading || !user) return <Spinner />;
  return <Layout />;
}

// Only the listed roles may open the page; everyone else goes back to /inicio.
function RoleOnly({ roles, children }) {
  const { user } = useAuth();
  return roles.includes(user.role) ? children : <Navigate to="/inicio" />;
}

function AppRoutes() {
  const { isAuthenticated } = useAuth();
  return (
    <Routes>
      <Route path="/login" element={isAuthenticated ? <Navigate to="/inicio" /> : <Login />} />
      <Route element={<Protected />}>
        <Route path="/inicio" element={<Home />} />
        <Route
          path="/cuestionario"
          element={
            <RoleOnly roles={["colaborador"]}>
              <Questionnaire />
            </RoleOnly>
          }
        />
        <Route
          path="/pausas"
          element={
            <RoleOnly roles={["colaborador"]}>
              <Breaks />
            </RoleOnly>
          }
        />
        <Route
          path="/usuarios"
          element={
            <RoleOnly roles={["admin"]}>
              <AdminUsers />
            </RoleOnly>
          }
        />
        <Route path="/perfil" element={<Profile />} />
      </Route>
      <Route path="*" element={<Navigate to="/inicio" />} />
    </Routes>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
}
