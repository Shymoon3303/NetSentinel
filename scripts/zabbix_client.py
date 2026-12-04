
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError


BASE_DIR = Path(__file__).resolve().parent.parent

API_URL = "http://192.168.56.40:8080/api_jsonrpc.php"
TOKEN_FILE = BASE_DIR / "config" / "api_token"


class ZabbixClient:

    def __init__(self):
        self.token = TOKEN_FILE.read_text().strip()
        self.request_id = 0

        if not self.token:
            raise ValueError("API token is missing")

    def call(self, method, params=None):

        self.request_id += 1

        payload = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params if params is not None else {},
            "id": self.request_id
        }

        headers = {
            "Content-Type": "application/json-rpc"
        }

        if method != "apiinfo.version":
            headers["Authorization"] = f"Bearer {self.token}"

        request = Request(
            API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST"
        )

        with urlopen(request, timeout=15) as response:
            result = json.loads(response.read())

        if "error" in result:
            error = result["error"]
            raise RuntimeError(
                f"{error['message']} {error.get('data', '')}"
            )

        return result["result"]

    def get_version(self):
        return self.call("apiinfo.version")

    def get_hosts(self):
        return self.call(
            "host.get",
            {
                "output": ["hostid", "host", "name", "status"]
            }
        )


if __name__ == "__main__":

    print("=" * 50)
    print("NETSENTINEL INCIDENT AUTOMATION ENGINE")
    print("=" * 50)

    try:
        client = ZabbixClient()

        version = client.get_version()
        print(f"[SUCCESS] Zabbix API version: {version}")

        hosts = client.get_hosts()

        print("[SUCCESS] Authenticated API request")
        print(f"[INFO] Total accessible hosts: {len(hosts)}")

        for host in hosts:
            status = (
                "Enabled" if host["status"] == "0"
                else "Disabled"
            )

            print(
                f"Host: {host['host']} | "
                f"ID: {host['hostid']} | "
                f"Status: {status}"
            )

    except (URLError, OSError, RuntimeError, ValueError) as error:
        print(f"[ERROR] {error}")
        raise SystemExit(1)
