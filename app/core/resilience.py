import asyncio
import logging
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Generic, Literal, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")
ExecutionStatus = Literal["ok", "timeout", "error"]


@dataclass(frozen=True, slots=True)
class ResilienceConfig:
    """Configuração de resiliência para chamadas assíncronas."""

    max_attempts: int = 3
    timeout_seconds: float = 1.0
    base_delay_seconds: float = 0.2

    def __post_init__(self) -> None:
        if self.max_attempts < 1:
            raise ValueError("max_attempts deve ser maior ou igual a 1")
        if self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds deve ser maior que 0")
        if self.base_delay_seconds < 0:
            raise ValueError("base_delay_seconds não pode ser negativo")


@dataclass(frozen=True, slots=True)
class ExecutionResult(Generic[T]):
    """Resultado encapsulado de uma execução resiliente."""

    status: ExecutionStatus
    data: T | None
    error: str | None
    attempts: int
    elapsed_ms: float


class ResilientExecutor:
    """Executor assíncrono com timeout por tentativa e retry com backoff exponencial."""

    def __init__(self, config: ResilienceConfig | None = None) -> None:
        self._config = config or ResilienceConfig()

    @property
    def config(self) -> ResilienceConfig:
        return self._config

    async def execute(
        self,
        operation_name: str,
        fn: Callable[[], Awaitable[T]],
    ) -> ExecutionResult[T]:
        """Executa `fn` com timeout individual e retry com backoff exponencial.

        Nunca propaga exceções de execução; retorna sempre um `ExecutionResult`.
        """
        start_time = time.perf_counter()
        last_status: ExecutionStatus = "error"
        last_error: str | None = None

        for attempt in range(1, self._config.max_attempts + 1):
            try:
                result = await asyncio.wait_for(
                    fn(),
                    timeout=self._config.timeout_seconds,
                )
                elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
                return ExecutionResult(
                    status="ok",
                    data=result,
                    error=None,
                    attempts=attempt,
                    elapsed_ms=elapsed_ms,
                )
            except TimeoutError:
                last_status = "timeout"
                last_error = (
                    f"Timeout excedido ({self._config.timeout_seconds}s) "
                    f"em '{operation_name}'"
                )
                logger.warning(
                    "Timeout na operação '%s' (tentativa %d/%d, limite %.2fs)",
                    operation_name,
                    attempt,
                    self._config.max_attempts,
                    self._config.timeout_seconds,
                )
            except Exception as exc:  # noqa: BLE001
                last_status = "error"
                last_error = f"{type(exc).__name__}: {exc}"
                logger.warning(
                    "Falha na operação '%s' (tentativa %d/%d): %s",
                    operation_name,
                    attempt,
                    self._config.max_attempts,
                    last_error,
                )

            if attempt < self._config.max_attempts:
                delay = self._config.base_delay_seconds * (2 ** (attempt - 1))
                try:
                    await asyncio.sleep(delay)
                except Exception as exc:  # noqa: BLE001
                    last_status = "error"
                    last_error = f"{type(exc).__name__}: {exc}"
                    break

        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return ExecutionResult(
            status=last_status,
            data=None,
            error=last_error,
            attempts=self._config.max_attempts,
            elapsed_ms=elapsed_ms,
        )
