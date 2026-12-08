from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class DataSourceClient(Protocol):
    """Contrato para clientes de fontes de dados externas."""

    name: str

    async def fetch(self, cliente_id: str) -> dict[str, Any]:
        """Consulta os dados associados ao `cliente_id` na fonte externa."""
        ...
