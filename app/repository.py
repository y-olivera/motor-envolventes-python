from typing import Any, Dict, List, Optional
from sqlalchemy import text
from sqlalchemy.orm import Session


def obtener_zona_climatica(db: Session, codigo_zona: str) -> Optional[Dict[str, Any]]:
    query = text("""
        SELECT
            codigo_zona,
            nombre,
            r_si_m2k_w,
            r_se_m2k_w,
            u_max_muro_w_m2k,
            u_max_cubierta_w_m2k,
            u_max_vidrio_w_m2k
        FROM zonas_climaticas
        WHERE codigo_zona = :codigo_zona
          AND activo = TRUE
        LIMIT 1
    """)
    row = db.execute(query, {"codigo_zona": codigo_zona}).mappings().first()
    return dict(row) if row else None


def obtener_sistemas_con_precios(
    db: Session,
    tipo_elemento: str,
    region_mercado: str,
) -> List[Dict[str, Any]]:
    query = text("""
        SELECT
            sc.id_sistema,
            sc.codigo_sistema,
            sc.nombre AS nombre_sistema,
            sc.tipo_elemento,
            sc.factor_acustico_ajuste,
            cs.orden_capa,
            cs.espesor_m,
            m.sku_interno,
            m.nombre AS nombre_material,
            m.unidad_base,
            m.conductividad_w_mk,
            m.densidad_kg_m3,
            m.calor_esp_j_kgk,
            m.factor_co2_kg_m2,
            p.moneda,
            p.precio_unitario,
            p.costo_mano_obra_m2,
            p.desperdicio_pct,
            p.fecha_verificacion
        FROM sistemas_constructivos sc
        JOIN capas_sistema cs
            ON cs.id_sistema = sc.id_sistema
        JOIN materiales m
            ON m.id_material = cs.id_material
        LEFT JOIN LATERAL (
            SELECT pm.*
            FROM precios_materiales pm
            WHERE pm.id_material = m.id_material
              AND pm.region_mercado = :region_mercado
              AND pm.vigente_desde <= CURRENT_DATE
              AND (pm.vigente_hasta IS NULL OR pm.vigente_hasta >= CURRENT_DATE)
            ORDER BY pm.fecha_verificacion DESC, pm.id_precio DESC
            LIMIT 1
        ) p ON TRUE
        WHERE sc.activo = TRUE
          AND m.activo = TRUE
          AND sc.tipo_elemento = :tipo_elemento
        ORDER BY sc.id_sistema, cs.orden_capa
    """)

    rows = db.execute(
        query,
        {"tipo_elemento": tipo_elemento, "region_mercado": region_mercado},
    ).mappings().all()

    sistemas_map: Dict[int, Dict[str, Any]] = {}
    for row in rows:
        sid = row["id_sistema"]
        if sid not in sistemas_map:
            sistemas_map[sid] = {
                "id_sistema": sid,
                "codigo_sistema": row["codigo_sistema"],
                "nombre": row["nombre_sistema"],
                "factor_acustico_ajuste": float(row["factor_acustico_ajuste"] or 0.0),
                "capas": [],
            }
        sistemas_map[sid]["capas"].append(dict(row))

    return list(sistemas_map.values())
