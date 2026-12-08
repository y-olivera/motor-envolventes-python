import math
from typing import Any, Dict, List, Optional


def _normalizar_menor_mejor(valores: List[float]) -> List[float]:
    min_v, max_v = min(valores), max(valores)
    if math.isclose(max_v, min_v):
        return [1.0 for _ in valores]
    return [(max_v - v) / (max_v - min_v) for v in valores]


def _normalizar_mayor_mejor(valores: List[float]) -> List[float]:
    min_v, max_v = min(valores), max(valores)
    if math.isclose(max_v, min_v):
        return [1.0 for _ in valores]
    return [(v - min_v) / (max_v - min_v) for v in valores]


def calcular_metricas_sistema(
    sistema: Dict[str, Any],
    area_m2: float,
    r_si: float = 0.13,
    r_se: float = 0.04,
    u_max_norma: Optional[float] = None,
    region_mercado: str = "General",
) -> Dict[str, Any]:
    if area_m2 <= 0:
        raise ValueError("El área debe ser mayor que cero.")

    resistencia_capas = 0.0
    masa_superficial = 0.0
    capacidad_calorica = 0.0
    co2_total = 0.0
    costo_m2_total = 0.0
    moneda = "USD"
    advertencias: List[str] = []
    lista_compras: List[Dict[str, Any]] = []

    for capa in sistema.get("capas", []):
        espesor = float(capa["espesor_m"])
        conductividad = float(capa["conductividad_w_mk"])
        densidad = float(capa["densidad_kg_m3"])
        calor_esp = float(capa["calor_esp_j_kgk"])
        factor_co2 = float(capa.get("factor_co2_kg_m2") or 0.0)

        if espesor <= 0 or conductividad <= 0:
            raise ValueError(f"Valores inválidos en la capa '{capa.get('nombre_material', 'sin nombre')}'.")

        resistencia_capas += espesor / conductividad
        masa_capa = densidad * espesor
        masa_superficial += masa_capa
        capacidad_calorica += (masa_capa * calor_esp) / 1000.0

        if capa.get("precio_unitario") is None:
            advertencias.append(
                f"Sin precio vigente en '{region_mercado}' para {capa.get('nombre_material')} ({capa.get('sku_interno')})."
            )
            precio_unit = 0.0
            costo_mo = 0.0
            desperdicio = 0.05
            fecha_verif = None
        else:
            moneda = capa.get("moneda") or moneda
            precio_unit = float(capa["precio_unitario"])
            costo_mo = float(capa.get("costo_mano_obra_m2") or 0.0)
            desperdicio = float(capa.get("desperdicio_pct") or 0.05)
            fecha_verif = str(capa["fecha_verificacion"]) if capa.get("fecha_verificacion") else None

        cant_neta = area_m2
        cant_compra = area_m2 * (1.0 + desperdicio)

        co2_total += cant_compra * factor_co2

        sub_mat = cant_compra * precio_unit
        sub_mo = cant_neta * costo_mo
        sub_total = sub_mat + sub_mo
        costo_m2_total += sub_total / area_m2

        lista_compras.append({
            "sku_interno": capa.get("sku_interno", ""),
            "material": capa.get("nombre_material", ""),
            "unidad_base": capa.get("unidad_base", "m2"),
            "cantidad_neta": round(cant_neta, 2),
            "cantidad_compra": round(cant_compra, 2),
            "precio_unitario": round(precio_unit, 2),
            "subtotal_material": round(sub_mat, 2),
            "subtotal_mano_obra": round(sub_mo, 2),
            "subtotal_total": round(sub_total, 2),
            "fecha_verificacion_precio": fecha_verif,
        })

    r_total = r_si + resistencia_capas + r_se
    u_value = 1.0 / r_total
    rw_base = (20.0 * math.log10(masa_superficial) + 12.0) if masa_superficial > 0 else 0.0
    rw_estimado = rw_base + float(sistema.get("factor_acustico_ajuste") or 0.0)
    costo_total = costo_m2_total * area_m2
    cumple_norma = True if u_max_norma is None else (u_value <= u_max_norma)

    return {
        "id_sistema": sistema["id_sistema"],
        "codigo_sistema": sistema["codigo_sistema"],
        "nombre": sistema["nombre"],
        "cumple_u_norma": cumple_norma,
        "u_max_norma": u_max_norma,
        "r_total_m2k_w": round(r_total, 3),
        "u_value_w_m2k": round(u_value, 3),
        "masa_superficial_kg_m2": round(masa_superficial, 1),
        "capacidad_calorica_kj_m2k": round(capacidad_calorica, 1),
        "rw_estimado_db": round(rw_estimado, 1),
        "co2_total_kg": round(co2_total, 2),
        "moneda": moneda,
        "costo_m2": round(costo_m2_total, 2),
        "costo_total": round(costo_total, 2),
        "advertencias": advertencias,
        "lista_compras": lista_compras,
    }


def ranquear_sistemas(
    evaluaciones: List[Dict[str, Any]],
    pesos: Dict[str, float],
    solo_cumplen_norma: bool = False,
) -> List[Dict[str, Any]]:
    filtrados = [e for e in evaluaciones if not solo_cumplen_norma or e["cumple_u_norma"]]
    if not filtrados:
        return []

    s_costo = _normalizar_menor_mejor([p["costo_total"] for p in filtrados])
    s_termico = _normalizar_menor_mejor([p["u_value_w_m2k"] for p in filtrados])
    s_acustico = _normalizar_mayor_mejor([p["rw_estimado_db"] for p in filtrados])
    s_carbono = _normalizar_menor_mejor([p["co2_total_kg"] for p in filtrados])

    for idx, item in enumerate(filtrados):
        puntaje = (
            pesos["costo"] * s_costo[idx]
            + pesos["termico"] * s_termico[idx]
            + pesos["acustico"] * s_acustico[idx]
            + pesos["carbono"] * s_carbono[idx]
        )
        if not item["cumple_u_norma"]:
            puntaje *= 0.5
        if item["advertencias"]:
            puntaje *= 0.85

        item["puntaje_final"] = round(puntaje, 4)

    return sorted(filtrados, key=lambda x: x["puntaje_final"], reverse=True)
