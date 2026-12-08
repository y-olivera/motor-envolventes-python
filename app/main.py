from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.engine import calcular_metricas_sistema, ranquear_sistemas
from app.repository import obtener_sistemas_con_precios, obtener_zona_climatica
from app.schemas import EvaluacionRequest, EvaluacionResponse, SistemaEvaluadoOut

app = FastAPI(
    title="Motor de Envolventes Bioclimáticas y Presupuesto",
    version="1.0.0",
)


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@app.post("/api/v1/evaluar-envolvente", response_model=EvaluacionResponse)
def evaluar_envolvente(
    payload: EvaluacionRequest,
    db: Session = Depends(get_db),
):
    zona = obtener_zona_climatica(db, payload.codigo_zona)
    if not zona:
        raise HTTPException(
            status_code=404,
            detail=f"Zona climática '{payload.codigo_zona}' no encontrada o inactiva.",
        )

    sistemas = obtener_sistemas_con_precios(
        db=db,
        tipo_elemento=payload.tipo_elemento,
        region_mercado=payload.region_mercado,
    )
    if not sistemas:
        raise HTTPException(
            status_code=404,
            detail=f"No hay sistemas constructivos activos para '{payload.tipo_elemento}'.",
        )

    mapa_u_max = {
        "muro": zona.get("u_max_muro_w_m2k"),
        "fachada_ligera": zona.get("u_max_muro_w_m2k"),
        "cubierta": zona.get("u_max_cubierta_w_m2k"),
        "piso": zona.get("u_max_cubierta_w_m2k"),
    }
    u_max_raw = mapa_u_max.get(payload.tipo_elemento)
    u_max_norma = float(u_max_raw) if u_max_raw is not None else None

    evaluaciones = [
        calcular_metricas_sistema(
            sistema=sis,
            area_m2=payload.area_m2,
            r_si=float(zona["r_si_m2k_w"]),
            r_se=float(zona["r_se_m2k_w"]),
            u_max_norma=u_max_norma,
            region_mercado=payload.region_mercado,
        )
        for sis in sistemas
    ]

    pesos_dict = {
        "costo": payload.pesos.costo,
        "termico": payload.pesos.termico,
        "acustico": payload.pesos.acustico,
        "carbono": payload.pesos.carbono,
    }

    ranking_raw = ranquear_sistemas(
        evaluaciones=evaluaciones,
        pesos=pesos_dict,
        solo_cumplen_norma=payload.solo_cumplen_norma,
    )
    ranking = [SistemaEvaluadoOut(**item) for item in ranking_raw]

    return EvaluacionResponse(
        zona_climatica=zona["nombre"],
        region_mercado=payload.region_mercado,
        tipo_elemento=payload.tipo_elemento,
        area_m2=payload.area_m2,
        total_sistemas_evaluados=len(ranking),
        ranking=ranking,
    )
