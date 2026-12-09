import React from "react";
import { useAuth } from "../context/AuthContext";
import EmployeeHome from "./EmployeeHome";
import TeamHome from "./TeamHome";
import AdminHome from "./AdminHome";
import SstCases from "./SstCases";

export default function Home() {
  const { user } = useAuth();
  if (user.role === "colaborador") return <EmployeeHome />;
  if (user.role === "admin") return <AdminHome />;
  if (user.role === "profesional_sst") return <SstCases />;
  return <TeamHome />; // coordinador and gerente
}
