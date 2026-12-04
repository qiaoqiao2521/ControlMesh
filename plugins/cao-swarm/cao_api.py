"""Loopback CAO client and foreground launcher for T3 project actions."""

import http.client
import json
import os
import shutil
import sys
from urllib.parse import urlencode

HOST = "127.0.0.1"
DEFAULT_PORT = 9889


class CaoError(RuntimeError):
    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


class CaoOffline(CaoError):
    pass


class Cao:
    def __init__(self):
        port = os.environ.get("CAO_API_PORT", str(DEFAULT_PORT))
        if len(port) > 5 or not port.isascii() or not port.isdecimal():
            raise CaoError("CAO_API_PORT must be a port between 1 and 65535.")
        self.port = int(port)
        if not 1 <= self.port <= 65535:
            raise CaoError("CAO_API_PORT must be a port between 1 and 65535.")
        self.url = f"http://{HOST}:{self.port}/"

    def request(self, method, path, params=None, *, timeout=5):
        if params:
            path += "?" + urlencode(params)
        headers = {"Accept": "application/json"}
        token = os.environ.get("CAO_AUTH_LOCAL_TOKEN", "").strip()
        if token and path != "/health":
            headers["Authorization"] = f"Bearer {token}"

        connection = http.client.HTTPConnection(HOST, self.port, timeout=timeout)
        try:
            connection.request(method, path, headers=headers)
            response = connection.getresponse()
            body = response.read(8 * 1024 * 1024 + 1)
        except ConnectionRefusedError as exc:
            raise CaoOffline(f"CAO is offline at {self.url}") from exc
        except (OSError, http.client.HTTPException) as exc:
            raise CaoError(f"CAO connection at {self.url} failed: {exc}") from exc
        finally:
            connection.close()

        if len(body) > 8 * 1024 * 1024:
            raise CaoError("CAO returned more than 8 MiB.")
        try:
            payload = json.loads(body) if body else None
        except ValueError:
            payload = None
        if not 200 <= response.status < 300:
            detail = payload.get("detail") if isinstance(payload, dict) else None
            raise CaoError(
                f"CAO HTTP {response.status}: {detail or response.reason}", response.status
            )
        if payload is None and response.status != 204:
            raise CaoError("CAO returned an invalid API response.")
        return payload

    def health(self):
        data = self.request("GET", "/health", timeout=2)
        if not isinstance(data, dict) or data.get("service") != "cli-agent-orchestrator":
            raise CaoError(f"The service at {self.url} is not CAO.")
        if data.get("status") != "ok":
            raise CaoError(f"CAO is unhealthy at {self.url}")
        return data


def main():
    """Reuse a healthy CAO server or run the official one in this terminal."""
    try:
        cao = Cao()
        try:
            cao.health()
        except CaoOffline:
            binary = shutil.which("cao-server")
            if binary is None:
                raise CaoError("Install CLI Agent Orchestrator and put cao-server on PATH.") from None
            print(f"CAO dashboard: {cao.url}", flush=True)
            os.execv(binary, [binary, "--host", HOST, "--port", str(cao.port)])
        print(f"CAO dashboard: {cao.url}")
        return 0
    except (CaoError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
