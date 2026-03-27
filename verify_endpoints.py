from __future__ import annotations

import argparse
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


DEFAULT_BASE_URL = "http://127.0.0.1:8000"
SAMPLE_ENDPOINTS = [
    ("Libros totales", "/api/books?limit=2"),
    ("Por autor", "/api/books/author?author=Michael%20Pollan&limit=2"),
    ("Por categoria", "/api/books/category?list=hardcover-advice&limit=2"),
    ("Por fecha", "/api/books/release-date?date=2024-01-01&list=hardcover-advice&limit=2"),
    ("Por titulo", "/api/books/title?title=The%20Omnivore%27s%20Dilemma&limit=2"),
    ("Por ISBN", "/api/books/isbn?isbn=9781594206273&limit=2"),
]


def run_request(base_url: str, path: str):
    request = Request(f"{base_url}{path}", headers={"Accept": "application/json"})
    try:
        with urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
            return response.status, payload
    except HTTPError as error:
        payload = {}
        try:
            payload = json.loads(error.read().decode("utf-8"))
        except Exception:
            payload = {"status": "ERROR", "message": f"HTTP {error.code}"}
        return error.code, payload
    except URLError as error:
        return 0, {"status": "ERROR", "message": f"No se pudo conectar: {error.reason}"}


def main():
    parser = argparse.ArgumentParser(description="Smoke test para endpoints locales.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    status, health_payload = run_request(base_url, "/api/health")
    if status != 200:
        print(f"[FAIL] /api/health -> HTTP {status}: {health_payload.get('message')}")
        return 1

    if not health_payload.get("has_nyt_api_key"):
        print("[FAIL] El servidor no tiene NYT_API_KEY. No se puede validar contra NYT API.")
        print("Define la variable y vuelve a ejecutar este script.")
        return 1

    failures = 0
    for label, path in SAMPLE_ENDPOINTS:
        code, payload = run_request(base_url, path)
        if code != 200 or payload.get("status") != "OK":
            failures += 1
            print(f"[FAIL] {label} ({path}) -> HTTP {code}: {payload.get('message')}")
            continue

        count = payload.get("count", 0)
        print(f"[OK]   {label} ({path}) -> count={count}")

    if failures:
        print(f"\nResultado: {failures} endpoint(s) fallaron.")
        return 1

    print("\nResultado: los 6 endpoints respondieron correctamente.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
