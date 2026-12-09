import React from "react";
import { useAuth } from "../context/AuthContext";
import EmployeeHome from "./EmployeeHome";
import TeamHome from "./TeamHome";
import AdminHome from "./AdminHome";

export default function Home() {
  const { user } = useAuth();
  if (user.role === "colaborador") return <EmployeeHome />;
  if (user.role === "admin") return <AdminHome />;
  return <TeamHome />; // coordinador and gerente
}
