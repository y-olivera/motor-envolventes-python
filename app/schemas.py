import math
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, model_validator


class PesosCriterio(BaseModel):
    costo: float = Field(default=0.40, ge=0.0, le=1.0)
    termico: float = Field(default=0.35, ge=0.0, le=1.0)
    acustico: float = Field(default=0.15, ge=0.0, le=1.0)
    carbono: float = Field(default=0.10, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def validar_suma_pesos(self) -> "PesosCriterio":
        total = self.costo + self.termico + self.acustico + self.carbono
        if not math.isclose(total, 1.0, rel_tol=1e-4):
            raise ValueError(f"Los pesos deben sumar 1.0 (suma actual: {total:.4f})")
        return self


class EvaluacionRequest(BaseModel):
    codigo_zona: str = Field(..., examples=["CO_CALIDO_HUMEDO"])
    region_mercado: str = Field(..., examples=["Cali / Valle del Cauca"])
    tipo_elemento: Literal["muro", "cubierta", "piso", "fachada_ligera"] = "muro"
    area_m2: float = Field(..., gt=0, examples=[120.0])
    solo_cumplen_norma: bool = Field(
        default=False,
        description="Si es True, descarta sistemas que excedan U_max de la zona climática",
    )
    pesos: PesosCriterio = Field(default_factory=PesosCriterio)


class ItemCompraOut(BaseModel):
    sku_interno: str
    material: str
    unidad_base: str
    cantidad_neta: float
    cantidad_compra: float
    precio_unitario: float
    subtotal_material: float
    subtotal_mano_obra: float
    subtotal_total: float
    fecha_verificacion_precio: Optional[str] = None


class SistemaEvaluadoOut(BaseModel):
    id_sistema: int
    codigo_sistema: str
    nombre: str
    cumple_u_norma: bool
    u_max_norma: Optional[float]
    r_total_m2k_w: float
    u_value_w_m2k: float
    masa_superficial_kg_m2: float
    capacidad_calorica_kj_m2k: float
    rw_estimado_db: float
    co2_total_kg: float
    moneda: str
    costo_m2: float
    costo_total: float
    puntaje_final: float
    advertencias: List[str]
    lista_compras: List[ItemCompraOut]


class EvaluacionResponse(BaseModel):
    zona_climatica: str
    region_mercado: str
    tipo_elemento: str
    area_m2: float
    total_sistemas_evaluados: int
    ranking: List[SistemaEvaluadoOut]


class ErrorFilaImportacion(BaseModel):
    fila: int
    sku_interno: Optional[str] = None
    motivo: str


class ImportacionPreciosResponse(BaseModel):
    archivo: str
    total_filas_procesadas: int
    precios_insertados: int
    precios_anteriores_cerrados: int
    filas_con_error: int
    errores: List[ErrorFilaImportacion]
