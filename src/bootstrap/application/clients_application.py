import asyncio
import logging

import httpx

from agent_llm.application.port.outbound import KeyChange
from bootstrap.constant import HTTP_TIMEOUT_SECONDS
from bootstrap.container import GatewayContainer

logger: logging.Logger = logging.getLogger("agent_llm.clients")


async def reconcile_clients(
    container: GatewayContainer, transport: httpx.AsyncBaseTransport | None = None
) -> dict[str, KeyChange]:
    async with httpx.AsyncClient(
        base_url=container.configuration.clients.gateway_url,
        timeout=HTTP_TIMEOUT_SECONDS,
        transport=transport,
    ) as http:
        changes = await container.reconcile_clients(http)()
    logger.info(
        "Client keys: " + ", ".join(f"{alias} {change}" for alias, change in changes.items())
    )
    return changes


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
    asyncio.run(reconcile_clients(GatewayContainer.from_environment()))


if __name__ == "__main__":
    main()
