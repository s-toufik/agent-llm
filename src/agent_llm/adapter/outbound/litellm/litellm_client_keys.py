import httpx

from agent_llm.application.port.outbound import KeyChange
from agent_llm.domain.model import Client

MANAGED_BY = {"managed_by": "agent-llm"}


class LiteLlmClientKeys:
    def __init__(self, http: httpx.AsyncClient, master_key: str) -> None:
        self._http = http
        self._headers = {"Authorization": f"Bearer {master_key}"}

    async def ensure(self, client: Client) -> KeyChange:
        known = await self._http.get("/key/info", params={"key": client.key}, headers=self._headers)
        if known.status_code == httpx.codes.OK:
            return KeyChange.KEPT
        if known.status_code not in (httpx.codes.NOT_FOUND, httpx.codes.BAD_REQUEST):
            known.raise_for_status()
        await self._http.post(
            "/key/delete", json={"key_aliases": [client.alias]}, headers=self._headers
        )
        created = await self._http.post(
            "/key/generate",
            json={"key": client.key, "key_alias": client.alias, "metadata": MANAGED_BY},
            headers=self._headers,
        )
        created.raise_for_status()
        return KeyChange.CREATED
