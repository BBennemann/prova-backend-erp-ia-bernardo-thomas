import asyncio
from typing import Any


class EstoqueServiceClient:
    """Cliente mockado para o serviço de estoque com simulação opcional de lentidão."""

    def __init__(self) -> None:
        self.name: str = "estoque-service"

    async def fetch(self, cliente_id: str) -> dict[str, Any]:
        delay = 3.0 if cliente_id == "timeout-estoque" else 0.4
        await asyncio.sleep(delay)
        return {
            "cliente_id": cliente_id,
            "reservas_ativas": 3,
            "itens_pendentes_expedicao": 14,
            "centro_distribuicao": "CD-SP-01",
        }
