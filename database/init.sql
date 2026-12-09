-- Plataforma de Bienestar Laboral para Call Centers
-- Script de Inicialización de Base de Datos

-- Crear extensión para UUID
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Tabla de Usuarios
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL CHECK (role IN ('colaborador', 'coordinador', 'gerente', 'admin')),
    department VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Cuestionarios Diarios
CREATE TABLE IF NOT EXISTS daily_questionnaires (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    stress_level INTEGER CHECK (stress_level BETWEEN 1 AND 5),
    fatigue_level INTEGER CHECK (fatigue_level BETWEEN 1 AND 5),
    emotional_state INTEGER CHECK (emotional_state BETWEEN 1 AND 5),
    workload_level INTEGER CHECK (workload_level BETWEEN 1 AND 5),
    risk_score FLOAT,
    risk_category VARCHAR(20) CHECK (risk_category IN ('bajo', 'medio', 'alto')),
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, DATE(completed_at))
);

-- Tabla de Pausas Activas
CREATE TABLE IF NOT EXISTS active_breaks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    break_type VARCHAR(50) NOT NULL,
    duration_minutes INTEGER DEFAULT 5,
    completed BOOLEAN DEFAULT FALSE,
    points_earned INTEGER DEFAULT 10,
    scheduled_at TIMESTAMP,
    completed_at TIMESTAMP
);

-- Tabla de Alertas
CREATE TABLE IF NOT EXISTS alerts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    alert_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) CHECK (severity IN ('baja', 'media', 'alta')),
    message TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Gamificación
CREATE TABLE IF NOT EXISTS gamification (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE UNIQUE,
    total_points INTEGER DEFAULT 0,
    weekly_points INTEGER DEFAULT 0,
    level INTEGER DEFAULT 1,
    badges JSONB DEFAULT '[]',
    last_reset TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índices para optimización
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
CREATE INDEX IF NOT EXISTS idx_questionnaires_user_date ON daily_questionnaires(user_id, completed_at);
CREATE INDEX IF NOT EXISTS idx_alerts_user_read ON alerts(user_id, is_read);
CREATE INDEX IF NOT EXISTS idx_breaks_user ON active_breaks(user_id);

-- Insertar usuario admin por defecto (contraseña: admin123)
INSERT INTO users (email, password_hash, full_name, role) 
VALUES (
    'admin@callcenter.com', 
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS3MebAJu', 
    'Administrador', 
    'admin'
) ON CONFLICT (email) DO NOTHING;