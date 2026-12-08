import asyncio
from collections.abc import Sequence

from app.clients.base import DataSourceClient
from app.core.resilience import ResilientExecutor
from app.schemas.aggregator import AggregatedResponse, OverallStatus, SourceResult


class AggregatorService:
    """Orquestra consultas paralelas a múltiplas fontes de dados com degradação graciosa."""

    def __init__(
        self,
        clients: Sequence[DataSourceClient],
        executor: ResilientExecutor,
    ) -> None:
        self._clients = tuple(clients)
        self._executor = executor

    async def _fetch_from_client(
        self,
        client: DataSourceClient,
        cliente_id: str,
    ) -> SourceResult:
        execution = await self._executor.execute(
            operation_name=client.name,
            fn=lambda: client.fetch(cliente_id),
        )
        return SourceResult(
            source=client.name,
            status=execution.status,
            data=execution.data,
            error=execution.error,
            attempts=execution.attempts,
            elapsed_ms=execution.elapsed_ms,
        )

    @staticmethod
    def _resolve_overall_status(results: Sequence[SourceResult]) -> OverallStatus:
        if not results:
            return "failed"

        ok_count = sum(1 for item in results if item.status == "ok")
        if ok_count == len(results):
            return "complete"
        if ok_count > 0:
            return "partial"
        return "failed"

    async def aggregate(self, cliente_id: str) -> AggregatedResponse:
        """Executa todas as fontes em paralelo e consolida o resultado."""
        source_results = await asyncio.gather(
            *(self._fetch_from_client(client, cliente_id) for client in self._clients)
        )
        overall_status = self._resolve_overall_status(source_results)
        results_map = {result.source: result for result in source_results}

        return AggregatedResponse(
            cliente_id=cliente_id,
            overall_status=overall_status,
            results=results_map,
        )
