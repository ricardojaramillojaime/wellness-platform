# Plan de trabajo — Wellness Platform

> Estado: **pendiente de validación** · Creado: 2026-11-25
> Marca cada tarea con `[x]` al completarla. Usa los IDs para referirte a cada punto.

---

## Contexto normativo (Colombia 2025–2026)

| Norma | Exige | Implicación en la plataforma |
|---|---|---|
| Ley 1581 de 2012 | Datos de salud = datos sensibles; autorización previa, expresa e informada; no condicionar actividades a su entrega | Consentimiento opcional, exportar/eliminar datos, cifrado, auditoría |
| Circular 002 de 2024 SIC | IA con datos personales: evaluar riesgos, minimizar datos, demostrar cumplimiento | ML explicable, humano en el circuito, evaluación de impacto |
| Res. 2764 de 2022 | Batería de riesgo psicosocial obligatoria; resultados individuales confidenciales; plan de intervención | La app es complementaria (no sustituye la batería); módulo de plan de intervención |
| Ley 2460 de 2025 (modifica Ley 1616) | Empleadores deben implementar medidas de salud mental y prevención psicosocial | Ruta de atención ante riesgo alto; recursos de ayuda ⚠️ verificar texto consolidado (Ley 2564 de 2026) |
| Res. 1843 de 2025 (MinTrabajo) | Programa de pausas activas obligatorio (salud física y mental), respetando creencias | Módulo de pausas con registro de cumplimiento |
| Ley 1355 de 2009 + fallo Corte 2025 | Pausas activas sin vulnerar libertad de conciencia | Alternativas de pausa; gamificación sin castigo |
| Protocolo MinSalud | Pausas de 10–15 min, ~2 veces al día | Valores por defecto |
| Ley 2191 de 2022 | Desconexión laboral; no requerimientos fuera de jornada | Notificaciones solo dentro del turno |
| Ley 2101 de 2021 | Jornada máx. 42 h/semana, en vigor desde julio de 2026 (la fecha exacta, por verificar) | Control de 42 h en turnos |
| Ley de IA | No aprobada a nov. 2026; proyectos en trámite con clasificación por riesgo | Diseñar ML como "alto riesgo" |

⚠️ Fuentes mayormente secundarias; verificar textos oficiales antes de citarlos formalmente.

---

## Fase 0 — Base del proyecto
**Objetivo:** repo versionado, limpio y con BD reproducible.

- [x] **0.1** Inicializar git — `git init` + commit del estado actual como respaldo
- [x] **0.2** `.gitignore` — venv, `.env`, node_modules, `__pycache__`, dist
- [x] **0.3** `.env.example` — variables de backend y frontend sin valores reales (uno por servicio)
- [x] **0.4** Limpieza — borrar `backend/app/requirements.txt`, `package-lock.json` raíz, `ml/predict.py` y `services/reports.py` vacíos
- [x] **0.5** Scripts de arranque — `scripts/start-dev.ps1` (backend + frontend local); quitar `.bat`/`.sh` vacíos
- [x] **0.6** VS Code — ruta del intérprete para Windows (`backend/venv/Scripts/python.exe`)
- [x] **0.7** Dependencias — fijar `bcrypt`, añadir `alembic`, `pytest`, `httpx`; quitar no usadas (redis, sklearn, pandas, reportlab)
- [x] **0.8** Python — unificar en 3.11 (venv + Dockerfile)
- [x] **0.9** Alembic — migración inicial con las 5 tablas, CHECKs y unicidad diaria correcta
- [x] **0.10** Eliminar `init.sql` y `create_all` — BD gestionada solo por migraciones
- [x] **0.11** Seed — `scripts/seed.py` crea admin con contraseña desde `.env`

Commits: `chore: init repo`, `chore: cleanup and pin deps`, `feat(db): add alembic migrations`, `chore: add seed script`

---

## Fase 1 — Corregir lo construido
**Objetivo:** cerrar bugs y huecos de seguridad; primeros tests.

- [x] **1.1** Esquemas Pydantic — `UserRegister`, `UserOut`, `QuestionnaireIn` (1–5), `QuestionnaireOut`, `BreakIn`, `BreakOut`
- [x] **1.2** Registro seguro — body JSON, sin `role` (siempre `colaborador`), contraseña ≥ 8 caracteres
- [x] **1.3** Gestión de roles — `PATCH /api/users/{id}/role` solo admin
- [x] **1.4** RBAC centralizado — dependencia `require_roles(...)`
- [x] **1.5** Cuestionario — body JSON validado, "hoy" en UTC
- [x] **1.6** Historial — serializado con `QuestionnaireOut`
- [x] **1.7** Analítica — conteos de usuarios distintos corregidos
- [x] **1.8** Health real — `/api/health` hace `SELECT 1`
- [x] **1.9** Configuración — `config.py` con pydantic-settings; `SECRET_KEY` obligatoria sin default inseguro
- [x] **1.10** AuthContext — sesión en contexto React (arregla logout)
- [x] **1.11** Interceptor 401 — cierra sesión y redirige a login
- [x] **1.12** API URL — `baseURL` relativo; proxy en Vite (dev) y nginx (Docker)
- [x] **1.13** Cuestionario (frontend) — envía JSON en body
- [ ] **1.14** Docker Compose — migraciones + seed al arrancar; secretos desde `.env`; quitar `VITE_API_URL`
- [x] **1.15** Tests — registro, login, registro sin rol, cuestionario válido/fuera de rango, doble envío diario, 403 en analítica

Commits: uno por tarea o grupo (`fix(auth):`, `fix(wellness):`, `refactor(frontend):`, `test:`)

---

## Fase 2 — Privacidad desde el diseño (Ley 1581 · Res. 2764)

- [x] **2.1** Rol `profesional_sst` — modelo + migración
- [x] **2.2** Matriz de permisos — colaborador: lo suyo · coordinador/gerente: agregados · profesional SST: individuales · admin: usuarios y roles **sin datos de salud**
- [x] **2.3** Consentimiento — modelo `Consent` (versión, fecha, IP, estado); pantalla previa al primer cuestionario; si no acepta, se bloquea solo el cuestionario
- [x] **2.4** Revocar consentimiento — desde el perfil
- [x] **2.5** Política de datos — página `/privacidad` (finalidad, responsable, derechos)
- [x] **2.6** Exportar mis datos — `GET /api/me/data/export` (JSON)
- [x] **2.7** Eliminar mis datos — `DELETE /api/me/data` (borra/anonimiza datos de salud)
- [x] **2.8** Auditoría — `AuditLog` de accesos a datos individuales + vista admin
- [x] **2.9** k-anonimato — agregados solo con grupos ≥ 5; si no, "datos insuficientes"
- [x] **2.10** Aviso legal — banner + README: "complementaria, no sustituye la batería (Res. 2764)"
- [x] **2.11** Tests — permisos por rol, consentimiento, exportación/borrado

---

## Fase 3 — Núcleo funcional (Ley 2460 · Res. 1843 · Ley 2191 · Ley 2466)

- [ ] **3.1** Equipos — modelo `Team`; cada usuario pertenece a uno
- [x] **3.2** Turnos — modelo `Shift` (días y horas) por usuario o equipo
- [x] **3.3** Desconexión — recordatorios/alertas al trabajador solo dentro del turno
- [x] **3.4** Catálogo de pausas — estiramiento, visual, respiración, mental; 10–15 min con instrucciones
- [x] **3.5** Flujo de pausas — programar → iniciar → completar, con registro de cumplimiento
- [x] **3.6** Recordatorios — notificaciones in-app dentro del turno
- [x] **3.7** Alertas — riesgo alto (o 3 días seguidos en medio) → `Alert` al profesional SST
- [x] **3.8** Casos — modelo `Case`: abierto → seguimiento → cerrado, notas confidenciales
- [ ] **3.9** Plan de intervención — acciones por equipo con responsable, fecha y estado
- [x] **3.10** Recursos de ayuda — líneas de atención verificadas + primeros auxilios psicológicos
- [x] **3.11** Dashboard colaborador — historial 30 días, pausas del día, recursos
- [x] **3.12** Dashboard coordinador — agregados por equipo, tendencias, cumplimiento de pausas
- [x] **3.13** Panel SST — alertas, casos, planes de intervención
- [x] **3.14** Tests — alertas, desconexión, flujo de casos

---

## Fase 4 — Valor agregado

- [x] **4.1** Gamificación — puntos por cuestionario y pausa, niveles, insignias; sin ranking público ni penalizaciones
- [x] **4.2** Reportes PDF — informe agregado por equipo/periodo (evidencia SG-SST/ARL)
- [ ] **4.3** Datos sintéticos — generador: 50 usuarios, 90 días de historia
- [ ] **4.4** Modelo ML — regresión logística: riesgo de deterioro a 7 días (datos sintéticos)
- [ ] **4.5** Explicabilidad — factores que más pesan en cada predicción
- [ ] **4.6** Humano en el circuito — ML solo sugiere; decide el profesional SST; nunca decisiones laborales
- [ ] **4.7** Evaluación de impacto IA — `docs/ai-impact-assessment.md` (Circular 002 SIC)
- [ ] **4.8** Redis — solo si se justifica (caché de dashboards)

---

## Fase 5 — Presentación de portafolio

- [ ] **5.1** Lint/format — ruff (backend), eslint + prettier (frontend)
- [ ] **5.2** CI — GitHub Actions: lint, tests y build en cada push
- [ ] **5.3** README — capturas, GIF demo, arquitectura, stack, usuarios demo, cómo correrlo
- [ ] **5.4** Cumplimiento — `docs/compliance.md` (normas → funcionalidad)
- [ ] **5.5** Diagramas — arquitectura, modelo de datos, flujo de ruta de atención
- [ ] **5.6** Deploy — backend + BD en Render/Railway, frontend en Vercel, datos sintéticos
- [ ] **5.7** Licencia — MIT

---

## Decisiones pendientes de validar

1. **0.7** ¿Quitar dependencias no usadas y agregarlas cuando hagan falta?
2. **0.10** ¿Reemplazar `init.sql` por Alembic? Requiere BD limpia — ¿hay datos que conservar?
3. **2.2** ¿El admin no ve datos de salud?
4. **3.6** ¿Notificaciones solo in-app o también email?
5. **4.4** ¿ML con datos sintéticos o fuera del alcance?
6. **5.6** ¿Deploy público o solo Docker local?
