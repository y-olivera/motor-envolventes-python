CREATE TABLE IF NOT EXISTS zonas_climaticas (
    codigo_zona VARCHAR(40) PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    r_si_m2k_w NUMERIC(6, 3) NOT NULL DEFAULT 0.130,
    r_se_m2k_w NUMERIC(6, 3) NOT NULL DEFAULT 0.040,
    u_max_muro_w_m2k NUMERIC(6, 3),
    u_max_cubierta_w_m2k NUMERIC(6, 3),
    u_max_vidrio_w_m2k NUMERIC(6, 3),
    activo BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS materiales (
    id_material SERIAL PRIMARY KEY,
    sku_interno VARCHAR(50) UNIQUE NOT NULL,
    nombre VARCHAR(160) NOT NULL,
    unidad_base VARCHAR(20) NOT NULL DEFAULT 'm2',
    conductividad_w_mk NUMERIC(8, 4) NOT NULL,
    densidad_kg_m3 NUMERIC(8, 2) NOT NULL,
    calor_esp_j_kgk NUMERIC(8, 2) NOT NULL,
    factor_co2_kg_m2 NUMERIC(8, 4) NOT NULL DEFAULT 0,
    activo BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS precios_materiales (
    id_precio SERIAL PRIMARY KEY,
    id_material INT NOT NULL REFERENCES materiales(id_material),
    region_mercado VARCHAR(100) NOT NULL,
    moneda VARCHAR(10) NOT NULL DEFAULT 'USD',
    precio_unitario NUMERIC(12, 2) NOT NULL,
    costo_mano_obra_m2 NUMERIC(12, 2) NOT NULL DEFAULT 0,
    desperdicio_pct NUMERIC(5, 4) NOT NULL DEFAULT 0.0500,
    fecha_verificacion DATE NOT NULL DEFAULT CURRENT_DATE,
    vigente_desde DATE NOT NULL DEFAULT CURRENT_DATE,
    vigente_hasta DATE
);

CREATE TABLE IF NOT EXISTS sistemas_constructivos (
    id_sistema SERIAL PRIMARY KEY,
    codigo_sistema VARCHAR(50) UNIQUE NOT NULL,
    nombre VARCHAR(160) NOT NULL,
    tipo_elemento VARCHAR(40) NOT NULL,
    factor_acustico_ajuste NUMERIC(6, 2) NOT NULL DEFAULT 0,
    activo BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS capas_sistema (
    id_capa SERIAL PRIMARY KEY,
    id_sistema INT NOT NULL REFERENCES sistemas_constructivos(id_sistema) ON DELETE CASCADE,
    id_material INT NOT NULL REFERENCES materiales(id_material),
    orden_capa INT NOT NULL,
    espesor_m NUMERIC(8, 4) NOT NULL
);
