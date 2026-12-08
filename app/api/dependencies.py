from collections.abc import Sequence
from typing import Annotated

from fastapi import Depends

from app.clients.base import DataSourceClient
from app.clients.cliente import ClienteServiceClient
from app.clients.estoque import EstoqueServiceClient
from app.clients.financeiro import FinanceiroServiceClient
from app.core.resilience import ResilienceConfig, ResilientExecutor
from app.services.aggregator import AggregatorService


def get_resilience_config() -> ResilienceConfig:
    return ResilienceConfig(
        max_attempts=3,
        timeout_seconds=1.0,
        base_delay_seconds=0.2,
    )


def get_resilient_executor(
    config: Annotated[ResilienceConfig, Depends(get_resilience_config)],
) -> ResilientExecutor:
    return ResilientExecutor(config=config)


def get_data_source_clients() -> Sequence[DataSourceClient]:
    return (
        ClienteServiceClient(),
        FinanceiroServiceClient(),
        EstoqueServiceClient(),
    )


def get_aggregator_service(
    clients: Annotated[Sequence[DataSourceClient], Depends(get_data_source_clients)],
    executor: Annotated[ResilientExecutor, Depends(get_resilient_executor)],
) -> AggregatorService:
    return AggregatorService(clients=clients, executor=executor)
