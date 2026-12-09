# Wellness Platform — Bienestar laboral para call centers en Colombia

Plataforma web para cuidar la salud física y mental de los agentes de un call center, **diseñada alrededor de la normativa colombiana**: pausas activas, jornada de 42 horas, desconexión laboral, riesgo psicosocial y protección de datos de salud.

> Proyecto de portafolio. Los datos de la demostración son **sintéticos**. La plataforma es complementaria y **no sustituye** la batería de riesgo psicosocial (Res. 2764/2022) ni la atención de un profesional de la salud.

## Capturas

| Empleado | Pulso semanal | Cumplimiento normativo |
|---|---|---|
| ![Empleado](docs/screenshots/employee.jpg) | ![Pulso](docs/screenshots/pulse.jpg) | ![Cumplimiento](docs/screenshots/compliance.jpg) |

| Privacidad | Recursos de ayuda | Usuarios y roles |
|---|---|---|
| ![Privacidad](docs/screenshots/privacy.jpg) | ![Ayuda](docs/screenshots/help.jpg) | ![Usuarios](docs/screenshots/users.jpg) |

| Auditoría | Inicio de sesión | Panel del administrador |
|---|---|---|
| ![Auditoría](docs/screenshots/audit.jpg) | ![Login](docs/screenshots/login.jpg) | ![Admin](docs/screenshots/admin.jpg) |

Datos de demostración sintéticos.

## Qué hace cada rol

| Rol | Pantallas |
|---|---|
| **Empleado** | Inicio con su evolución · cuestionario diario · pulso semanal WHO-5 · 7 pausas activas con temporizador · mi turno · recursos de ayuda · privacidad (consentir, descargar y borrar mis datos) |
| **Coordinador / Gerente** | Panel del equipo (tendencias, riesgo, áreas) · turnos del equipo con control de 42 h · cumplimiento · informe PDF |
| **Profesional SST** | Casos y alertas confidenciales con seguimiento y notas · cumplimiento · informe PDF |
| **Administrador** | Usuarios y roles · registro de auditoría · cumplimiento. **No ve datos de salud.** |

## Normativa y cómo se cubre

| Norma | Qué pide | En la plataforma |
|---|---|---|
| Res. 1843/2025 | Programa de pausas activas | Catálogo de pausas para call center y registro de cumplimiento |
| Ley 2101/2021 | Jornada máxima de 42 h/semana | Turnos por persona con alerta al superar 42 h (incluye turnos nocturnos) |
| Ley 2191/2022 | Desconexión laboral | Recordatorios solo dentro del turno |
| Ley 1581/2012 | Datos sensibles de salud | Consentimiento opcional y revocable, exportar y borrar datos, auditoría, grupos mínimos de 5 |
| Res. 2764/2022 | Riesgo psicosocial | Complementaria: pulso WHO-5 y casos a SST; la batería la aplica un profesional |
| Ley 2460/2025 · Ley 1616 | Salud mental en el trabajo | Ruta de atención: alerta confidencial al profesional SST + recursos de ayuda |
| Circular SIC 002/2024 | IA y datos personales | Sin modelos predictivos: las alertas son reglas explicables |

Detalle, fuentes y lo que **falta verificar**: [`docs/compliance.md`](docs/compliance.md).

## Decisiones de diseño

- **Privacidad por diseño:** ningún promedio se muestra con menos de 5 personas (k-anonimato); el admin gestiona cuentas pero no ve salud; cada consulta del profesional SST queda en la auditoría (sin guardar valores de salud).
- **Alertas explicables:** riesgo alto en el día, o tres días seguidos en riesgo medio/alto. Sin "caja negra".
- **Gamificación sin castigo:** puntos, niveles e insignias; no hay ranking.
- **El esquema lo gestiona Alembic** (no `create_all`) y los tests corren sobre PostgreSQL real con las migraciones.

## Stack

FastAPI · SQLAlchemy 2 · Alembic · PostgreSQL · JWT + bcrypt · ReportLab (PDF) · React 18 · Vite · Tailwind CSS · Recharts · pytest

## Cómo correrlo

Requisitos: Python 3.11, Node 20+ y PostgreSQL.

```powershell
# 1. Configuración
copy backend\.env.example backend\.env      # completa SECRET_KEY (>= 32 caracteres) y ADMIN_PASSWORD

# 2. Backend
cd backend
py -3.11 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\venv\Scripts\python.exe -m alembic upgrade head
.\venv\Scripts\python.exe ..\scripts\seed.py            # crea el admin
.\venv\Scripts\python.exe ..\scripts\seed_demo.py       # datos sintéticos de demostración
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload

# 3. Frontend (otra terminal)
cd frontend
npm install
npm run dev                                              # http://localhost:5173
```

Con Docker: `cd docker`, copia `.env.example` a `.env`, complétalo y ejecuta `docker compose up --build`.

**Usuarios de demostración** (la contraseña está en `scripts/seed_demo.py`): `demo.colaborador@example.com`, `demo.coordinador@example.com`, `demo.sst@example.com`, `demo.admin@example.com`.

## Pruebas

```powershell
cd backend
.\venv\Scripts\python.exe -m pytest
```

Cubren registro seguro, roles, consentimiento, exportar y borrar datos, k-anonimato, alertas, turnos y límite de 42 h, pulso semanal, auditoría y PDF.

## Hoja de ruta

Ver [`docs/PLAN.md`](docs/PLAN.md). Pendiente: equipos como entidad, plan de intervención, CI, despliegue y evaluación de impacto si se añade IA.
