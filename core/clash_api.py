import asyncio
import os
import urllib.parse

import aiohttp


def find_clash_verge_pipe(pipe_names=None):
    """Return Clash Verge Rev's active Mihomo production named pipe, if any."""
    if os.name != "nt" and pipe_names is None:
        return None

    try:
        names = pipe_names if pipe_names is not None else os.listdir("\\\\.\\pipe\\")
    except OSError:
        return None

    prefix = "verge-mihomo-production-"
    for name in names:
        if name.startswith(prefix):
            return rf"\\.\pipe\{name}"
    return None


class ClashController:
    def __init__(self, api_url, secret=""):
        self.api_url = api_url.rstrip('/')
        self.headers = {
            "Authorization": f"Bearer {secret}",
            "Content-Type": "application/json"
        }

    async def _request(self, method, path, json=None):
        """Call the HTTP controller, falling back to Clash Verge's Windows pipe."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.request(
                    method,
                    f"{self.api_url}{path}",
                    json=json,
                    headers=self.headers,
                    timeout=5,
                ) as response:
                    data = await response.json() if response.status == 200 else None
                    return response.status, data
        except (aiohttp.ClientConnectorError, asyncio.TimeoutError) as http_error:
            pipe = find_clash_verge_pipe()
            if not pipe:
                raise ConnectionError(f"无法连接 Clash 控制器 {self.api_url}") from http_error

            connector = aiohttp.NamedPipeConnector(pipe)
            async with aiohttp.ClientSession(connector=connector) as session:
                async with session.request(
                    method,
                    f"http://localhost{path}",
                    json=json,
                    headers=self.headers,
                    timeout=5,
                ) as response:
                    data = await response.json() if response.status == 200 else None
                    return response.status, data

    async def switch_proxy(self, selector, proxy_name):
        """Switches the selector to the specified proxy."""
        path = f"/proxies/{urllib.parse.quote(selector)}"
        status, _ = await self._request("PUT", path, json={"name": proxy_name})
        if status == 204:
            return True
        print(f"Failed to switch to {proxy_name}. Status: {status}")
        return False

    async def set_mode(self, mode):
        """Sets the Clash mode (global, rule, direct)."""
        status, _ = await self._request("PATCH", "/configs", json={"mode": mode})
        if status == 204:
            print(f"Successfully set mode to: {mode}")
            return True
        print(f"Failed to set mode logic. Status: {status}")
        return False

    async def get_running_port(self):
        """Fetches the mixed-port or http-port from running instance."""
        status, conf = await self._request("GET", "/configs")
        if status != 200:
            raise ConnectionError(f"Clash 控制器返回 HTTP {status}")

        for key in ("mixed-port", "port", "socks-port"):
            if conf.get(key, 0) != 0:
                return conf[key]
        raise RuntimeError("Clash 未启用 mixed-port、port 或 socks-port")

    async def get_proxies(self):
        """Fetches all proxies."""
        status, data = await self._request("GET", "/proxies")
        if status == 200:
            return data.get('proxies', {})
        return None
