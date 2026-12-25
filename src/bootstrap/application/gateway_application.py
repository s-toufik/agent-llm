import logging
import os

from bootstrap.container import GatewayContainer

logger: logging.Logger = logging.getLogger("agent_llm.gateway")


def main(container: GatewayContainer | None = None) -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
    gateway = container or GatewayContainer.from_environment()
    config = gateway.render_gateway_config()
    catalog = gateway.catalog
    logger.info(f"Rendered {config}: {len(catalog.models)} models, default {catalog.default.name}")
    command = gateway.launch_command()
    os.execvp(command[0], command)


if __name__ == "__main__":
    main()
