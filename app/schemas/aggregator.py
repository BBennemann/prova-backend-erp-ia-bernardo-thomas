from typing import Any, Literal

from pydantic import BaseModel, Field


SourceStatus = Literal["ok", "timeout", "error"]
OverallStatus = Literal["complete", "partial", "failed"]


class SourceResult(BaseModel):
    """Resultado individual da consulta a uma fonte de dados."""

    source: str = Field(..., description="Nome identificador da fonte de dados")
    status: SourceStatus = Field(..., description="Status final da consulta")
    data: dict[str, Any] | None = Field(
        default=None, description="Payload retornado pela fonte em caso de sucesso"
    )
    error: str | None = Field(
        default=None, description="Mensagem de erro ou timeout em caso de falha"
    )
    attempts: int = Field(..., ge=1, description="Número de tentativas realizadas")
    elapsed_ms: float = Field(
        ..., ge=0.0, description="Tempo total decorrido em milissegundos"
    )


class AggregatedResponse(BaseModel):
    """Resposta agregada consolidando múltiplas fontes de dados."""

    cliente_id: str = Field(..., description="Identificador do cliente consultado")
    overall_status: OverallStatus = Field(
        ..., description="Status consolidado da agregação"
    )
    results: dict[str, SourceResult] = Field(
        ..., description="Resultados indexados pelo nome de cada fonte"
    )
