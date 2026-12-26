# agent-llm

The homelab's LLM gateway: one OpenAI-compatible endpoint in front of NVIDIA, Groq, Google and the local models. It owns the model list, their names, the default and the fallbacks, lets every caller turn thinking on or off with the standard `reasoning_effort`, and gives each client its own key. It is [LiteLLM](https://docs.litellm.ai/) configured from one catalog, with a hook that speaks each provider's thinking dialect.

- [Using agent-llm](#using-agent-llm): run it, call it, pick a model and a thinking level, configure it.
- [Working on agent-llm](#working-on-agent-llm): how it is built, where things live, how to add a model or a provider, test and release it.

## Using agent-llm

### What it does

```text
  agents (agent-runtime) ── key "agents" ─────┐
  Open WebUI (speech, model menu) ── key ─────┤
                                              ▼
                                   agent-llm  /v1  (LiteLLM proxy)
                                   │  ThinkingHook: reasoning_effort ─► the chosen provider's dialect
                                   │  AnsweredByHook: x-agent-llm-model ─► the model that answered
                                   │  router: the model first, then the fallbacks, 60 s cooldown
                                   ├──► NVIDIA NIM      nvidia/<model>
                                   ├──► Groq            groq/<model>, whisper
                                   ├──► Google Gemini   google/<model>, voice
                                   └──► local models    local/<model>  (llama-swap)
                                   │
                                   └── PostgreSQL: keys, spend, request logs (no prompts)
  you (browser) ── console llm-gateway (Keycloak) ──► admin UI /ui
```

### Run it

Requirements: Python 3.14 and [uv](https://docs.astral.sh/uv/).

1. Install:

   ```bash
   make install_dev
   ```

2. Configure: copy `.env.example` to `.env` and set `LITELLM_MASTER_KEY` and the provider keys you have. A provider without a key fails over to the next model.
3. Start it on port 4000:

   ```bash
   make run
   ```

4. See the LiteLLM configuration it renders from the catalog:

   ```bash
   make render
   ```

The PyPI package has no admin UI, so `.env.example` turns it off locally; the image has it. Without `DATABASE_URL` the gateway serves models with the master key only: client keys, spend and logs need the database.

| What | Where |
|---|---|
| OpenAI API | `http://<host>:4000/v1`: `/models`, `/chat/completions`, `/audio/transcriptions`, `/audio/speech` |
| Health | `/health/liveliness`, `/health/readiness` |
| Metrics | `/metrics/` (Prometheus) |
| Admin UI | `/ui` |

In the homelab it runs at `http://agent-llm.apps.svc/v1` inside the cluster, and its admin UI at `https://llm-gateway.<tailnet>` behind the consoles' Keycloak sign-in (group `homelab-admins`), linked from the Platform page.

### Call it

Every call carries a key in `Authorization: Bearer <key>`: a client key, or the master key for the admin API.

```bash
curl -s http://<host>:4000/v1/chat/completions \
  -H "Authorization: Bearer <password>" -H "Content-Type: application/json" \
  -d '{"model": "groq/gpt-oss-20b", "reasoning_effort": "high", "messages": [{"role": "user", "content": "hi"}]}'
```

- `model` is a name from `GET /v1/models`, or `default` for the catalog's first model. `default` works but is not listed.
- The response header `x-agent-llm-model` names the model that answered, with its catalog name: `groq/gpt-oss-20b`, or `nvidia/nemotron-3.5-lightning-30b-a3b` when a fallback answered for it. A streamed answer carries it too. The body's `model` stays the name you asked for.
- A model that fails (an error or a timeout) is skipped for 60 s after one failure, and the call goes to the next model of its chain.

### Models and fallbacks

`config/catalog.yml` is the source of truth. A model's name is `<provider>/<model>`: the provider (`nvidia`, `groq`, `google`, `local`) and the last part of its id, such as `nvidia/nemotron-3.5-lightning-30b-a3b` or `groq/gpt-oss-20b`.

| Part of the catalog | Means |
|---|---|
| `providers` | how to reach each provider: LiteLLM's route (`nvidia_nim`, `groq`, `gemini`, `openai`), the variable holding its key, its base URL, its timeout and how its models think |
| `models` | the chat models, in the order the model menus show them; the first is `default` |
| `fallbacks` | the models tried, in order, after a chosen model fails; a model never falls back to itself |
| `speech` | the speech groups: `whisper` (speech to text) and `voice` (text to speech), each a chain of models |
| `routing` | the cooldown after a failure and how many failures start it |

Each chat model is a LiteLLM model group whose deployments are the model and then the fallbacks, with `order` 1, 2, 3…, so the router tries them in that order and needs no retries.

### Thinking on demand

A caller asks for thinking with the standard `reasoning_effort`: `none`, `low`, `medium` or `high`. No `reasoning_effort` means `none`. Any other value gets `400`.

The hook runs once per provider attempt, after the router has picked the deployment, so a fallback gets the thinking its own provider understands:

| Provider style | Thinking off (`none`) | Thinking on (`low`, `medium`, `high`) | Providers |
|---|---|---|---|
| `switch` | `chat_template_kwargs.enable_thinking: false`, no `reasoning_effort` | `enable_thinking: true` | NVIDIA, local |
| `effort` | `reasoning_effort: none`, or the model's `when_off` level | `reasoning_effort` as asked | Groq, Google |

- NVIDIA's models think by default; with thinking off they answer in a fraction of the time.
- Groq's gpt-oss models cannot stop reasoning, so their `when_off` is `low`, the least they accept.
- Google's Gemini 3 models map `none` to their lowest thinking level.
- Speech calls are left alone.

### Client keys

Clients never hold the master key. Each has its own LiteLLM key, named by its alias, which the admin UI shows with its spend:

| Alias | Variable | Used by |
|---|---|---|
| `agents` | `LLM_KEY_AGENTS` | agent-runtime |
| `open-webui` | `LLM_KEY_OPEN_WEBUI` | Open WebUI's speech and its model menu |

The `clients` job (`make clients`, a cron job every 5 minutes in the homelab) keeps them: a key the gateway knows is kept; an unknown one replaces the alias's old key. Rotating a key is changing its secret: the job registers the new value at its next run. The keys start with `sk-`, which LiteLLM requires.

### Admin UI

The admin UI shows the models, keys, spend and request logs. Sign in with `UI_USERNAME` and `UI_PASSWORD`. Request logs keep no prompt or answer (`store_prompts_in_spend_logs: false`) and are deleted after `spend_logs_retention`.

### Configure

| Variable | Means |
|---|---|
| `APP_ENV` | the file of `config/` to read: `debug` locally, `deploy` in the image |
| `CONFIGURATION_DIR` | where `config/` is (`./config` by default) |
| `LITELLM_MASTER_KEY` | the admin key; it must start with `sk-` |
| `UI_USERNAME`, `UI_PASSWORD` | the admin UI's sign-in |
| `DATABASE_URL` | PostgreSQL for keys, spend and logs |
| `NVIDIA_API_KEY`, `GROQ_API_KEY`, `GEMINI_API_KEY` | the providers' keys, as each provider's `key_env` names them |
| `LOCAL_LLM_URL` | the local models' OpenAI-compatible URL |
| `LLM_KEY_AGENTS`, `LLM_KEY_OPEN_WEBUI` | the client keys, as `clients.keys` names them |
| `DISABLE_SCHEMA_UPDATE` | `true` in the homelab, where the schema is migrated by the migrations job before each deploy |

`config/<APP_ENV>.yml` sets where the rendered LiteLLM file goes, how LiteLLM is started, the port and workers, the logs' retention, the gateway URL the `clients` job calls and the client aliases.

### Logs and metrics

LiteLLM logs each call. Its Prometheus metrics, at `/metrics/`, include `litellm_deployment_failure_responses` and `litellm_deployment_success_responses` per deployment, which show when a provider fails and its fallback answers. In the homelab: `make logs APP=agent-llm`, and the metrics in Grafana.

## Working on agent-llm

### How it is built

The image is LiteLLM's official image with this package on its `PYTHONPATH`. At start-up the package renders LiteLLM's configuration from the catalog, then becomes the LiteLLM proxy; LiteLLM loads the two hooks from the rendered file.

```text
  bootstrap/application/                 agent_llm/
  ──────────────────────                 ──────────
  gateway_application ── render ──────►  RenderGatewayConfig ──► CatalogSource (YamlCatalogSource) ──► Catalog
     then exec LiteLLM                                       └──► GatewayConfigSink (LiteLlmConfigFile)
  litellm_hooks.thinking ─────────────►  ThinkingHook (CustomLogger) ──► ShapeRequest ──► Model.thinking.shape(level)
  litellm_hooks.answered_by ──────────►  AnsweredByHook (CustomLogger) ──► NameAnsweringModel ──► Catalog.chat_model_at(route)
  clients_application ────────────────►  ReconcileClients ──► ClientKeys (LiteLlmClientKeys, the admin API)
```

The domain is plain Python: `Catalog`, `Provider`, `Model`, `SpeechGroup`, `RoutingPolicy`, `Client`, `ThinkingLevel` and the thinking styles `TemplateSwitch` and `ReasoningEffort`, each returning a `RequestShape`. The import-linter contracts in `.importlinter` enforce the layers: no framework (LiteLLM, FastAPI, httpx, pydantic, YAML) in the domain or the use cases, outbound adapters never import inbound ones, only the inbound hook imports LiteLLM, and `agent_llm/` never imports `bootstrap/`.

The project targets Python 3.13, LiteLLM's image's Python, and is tested on 3.14. It uses PyYAML, pydantic, httpx and python-dotenv, which LiteLLM already brings, instead of pycraftcore, which needs 3.14.

### Layout

| Path | Holds |
|---|---|
| `src/agent_llm/domain/` | the models above, `InvalidCatalog` and `UnknownThinking` |
| `src/agent_llm/application/use_case/` | `RenderGatewayConfig`, `ShapeRequest`, `NameAnsweringModel`, `ReconcileClients` |
| `src/agent_llm/application/port/` | inbound: the four use cases; outbound: `CatalogSource`, `GatewayConfigSink`, `ClientKeys` |
| `src/agent_llm/adapter/inbound/litellm/` | `ThinkingHook`: validates `reasoning_effort` before routing and shapes each provider attempt; `AnsweredByHook`: adds `x-agent-llm-model` to every chat answer |
| `src/agent_llm/adapter/outbound/catalog/` | the catalog's schema, `CatalogMapper` and `YamlCatalogSource` |
| `src/agent_llm/adapter/outbound/litellm/` | `LiteLlmConfigFile` (the catalog as LiteLLM's YAML) and `LiteLlmClientKeys` |
| `src/bootstrap/` | `ProcessSettings`, `GatewayConfiguration`, `GatewayContainer` and the three entry points |
| `config/` | `catalog.yml`, `debug.yml`, `deploy.yml` |
| `devops/docker/Dockerfile`, `devops/helm/values.yml` | the image, and the values for the app chart: secrets, probes, migrations, the `clients` cron job |
| `tests/` | mirrors `src/`; `test_thinking_routing.py` sends real calls through LiteLLM's router to a fake provider, `test_answered_by_proxy.py` runs the LiteLLM proxy with a failing first model and checks the fallback is named, `tests/devops/` keeps the release files in step |

### Add a model, a provider or a client

- **A model:** one line under `models` in `config/catalog.yml`, with its provider and id, and its own `thinking` if it differs from its provider's. Add it to `fallbacks` to make it a fallback. The model menus show it once the gateway restarts.
- **A provider:** an entry under `providers` with LiteLLM's route for it, its `key_env`, `api_base` when it has one, its timeout and its thinking style; then its key in `.env.example`, `devops/helm/values.yml` and the homelab's `agent-llm-keys` secret. A provider whose thinking fits neither style gets a new `ThinkingStyle` in `domain/model/thinking_style.py` and a value in the catalog's schema.
- **A client:** an alias and a variable under `clients.keys` in `config/<APP_ENV>.yml`, the variable in `.env.example` and `devops/helm/values.yml`, and its secret in the homelab.

### Test

```bash
make check
```

```bash
make lint && make imports && make typecheck && make test
```

Pre-commit hooks:

```bash
uv run pre-commit install --hook-type pre-commit --hook-type pre-push
```

### Release

1. Bump `version` in `pyproject.toml`, then `uv lock`.
2. Merge develop into main, then tag main:

   ```bash
   git fetch origin && git tag vX.Y.Z origin/main && git push origin vX.Y.Z
   ```

3. CI builds, scans and signs the image and the chart on GHCR, then starts homelab-infra's promote workflow, which deploys the version.

A LiteLLM upgrade changes the image's tag and digest in the Dockerfile and the `litellm[proxy]` pin in `pyproject.toml` together; `tests/devops/test_release_files.py` fails when they differ. `rich` is overridden in the dev environment only, for import-linter.
