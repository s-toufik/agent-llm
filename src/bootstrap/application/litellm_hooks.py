from bootstrap.container import GatewayContainer

container = GatewayContainer.from_environment()
thinking = container.thinking_hook
answered_by = container.answered_by_hook
