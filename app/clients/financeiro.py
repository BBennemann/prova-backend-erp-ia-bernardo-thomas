import asyncio
from typing import Any


class FinanceiroServiceClient:
    """Cliente mockado para o serviço financeiro com falha transitória na 1ª tentativa."""

    def __init__(self) -> None:
        self.name: str = "financeiro-service"
        self._attempts_by_cliente: dict[str, int] = {}

    async def fetch(self, cliente_id: str) -> dict[str, Any]:
        await asyncio.sleep(0.3)

        current_attempt = self._attempts_by_cliente.get(cliente_id, 0) + 1
        self._attempts_by_cliente[cliente_id] = current_attempt

        if current_attempt == 1:
            raise ConnectionError(
                f"Falha transitória de conexão com financeiro-service para cliente '{cliente_id}'"
            )

        return {
            "cliente_id": cliente_id,
            "limite_credito": 50000.00,
            "saldo_em_aberto": 12450.75,
            "status_credito": "aprovado",
            "inadimplente": False,
        }
