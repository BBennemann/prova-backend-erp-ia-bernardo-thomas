import asyncio
from typing import Any


class ClienteServiceClient:
    """Cliente mockado para o serviço de dados cadastrais."""

    def __init__(self) -> None:
        self.name: str = "cliente-service"

    async def fetch(self, cliente_id: str) -> dict[str, Any]:
        await asyncio.sleep(0.2)
        return {
            "cliente_id": cliente_id,
            "nome": f"Empresa Cliente {cliente_id} Ltda",
            "documento": "12.345.678/0001-90",
            "segmento": "Corporativo",
            "ativo": True,
        }
