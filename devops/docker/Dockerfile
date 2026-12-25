FROM ghcr.io/berriai/litellm:v1.115.0@sha256:985c86adab944dc7d8dc88ff8a1b8d325c221b196c965ab1747f29eb5a33fc07

USER root
RUN sed -i 's/=[^ ]*//g' /etc/apk/world \
    && apk upgrade --no-cache

WORKDIR /app/agent-llm
COPY src ./src
COPY config ./config

ENV PYTHONPATH="/app/agent-llm/src" \
    CONFIGURATION_DIR="/app/agent-llm/config" \
    APP_ENV=deploy

RUN python -c "import bootstrap.application.litellm_hooks" \
    && python -c "from bootstrap.container import GatewayContainer; GatewayContainer.from_environment().render_gateway_config()" \
    && rm -rf /tmp/agent-llm

USER 65532
EXPOSE 4000

CMD ["python", "-m", "bootstrap.application.gateway_application"]
