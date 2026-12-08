from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.api.dependencies import get_aggregator_service
from app.schemas.aggregator import AggregatedResponse
from app.services.aggregator import AggregatorService

router = APIRouter(prefix="/api/v1", tags=["clientes"])


@router.get(
    "/clientes/{cliente_id}/resumo",
    response_model=AggregatedResponse,
    summary="Obtém resumo agregado do cliente em múltiplas fontes",
    responses={
        status.HTTP_200_OK: {
            "model": AggregatedResponse,
            "description": "Dados agregados com sucesso total ou parcial",
        },
        status.HTTP_503_SERVICE_UNAVAILABLE: {
            "model": AggregatedResponse,
            "description": "Falha em todas as fontes de dados consultadas",
        },
    },
)
async def get_cliente_resumo(
    cliente_id: str,
    response: Response,
    service: Annotated[AggregatorService, Depends(get_aggregator_service)],
) -> AggregatedResponse:
    aggregated = await service.aggregate(cliente_id)
    if aggregated.overall_status == "failed":
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    else:
        response.status_code = status.HTTP_200_OK
    return aggregated
