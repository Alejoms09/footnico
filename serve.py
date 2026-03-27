from __future__ import annotations

import json
import os
import re
import time
from datetime import date
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import Request, urlopen


PROJECT_ROOT = Path(__file__).resolve().parent
API_BASE = "https://api.nytimes.com/svc/books/v3"
DEFAULT_LIMIT = 40
MAX_LIMIT = 100
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class Handler(SimpleHTTPRequestHandler):
    _overview_cache = {}

    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".webmanifest": "application/manifest+json",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PROJECT_ROOT), **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/"):
            self._serve_api(parsed)
            return
        if parsed.path == "/config.js":
            self._serve_config()
            return
        super().do_GET()

    def _serve_api(self, parsed):
        query = {
            key: values[0].strip()
            for key, values in parse_qs(parsed.query, keep_blank_values=True).items()
            if values
        }

        routes = {
            "/api/books": self._handle_books,
            "/api/books/author": self._handle_books_by_author,
            "/api/books/category": self._handle_books_by_category,
            "/api/books/release-date": self._handle_books_by_release_date,
            "/api/books/title": self._handle_books_by_title,
            "/api/books/isbn": self._handle_books_by_isbn,
            "/api/health": self._handle_health,
        }

        handler = routes.get(parsed.path)
        if not handler:
            self._send_json(
                404,
                {
                    "status": "ERROR",
                    "message": "Endpoint no encontrado.",
                    "available_endpoints": sorted(
                        [path for path in routes if path != "/api/health"]
                    ),
                },
            )
            return

        handler(query)

    def _serve_config(self):
        api_key = os.environ.get("NYT_API_KEY", "")
        payload = (
            "window.APP_CONFIG = {"
            f" NYT_API_KEY: {json.dumps(api_key)},"
            f" HAS_NYT_API_KEY: {json.dumps(bool(api_key))}"
            " };"
        )
        body = payload.encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/javascript; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _handle_health(self, _query):
        self._send_json(
            200,
            {
                "status": "OK",
                "service": "nyt-food-diet-api",
                "has_nyt_api_key": bool(self._get_api_key()),
            },
        )

    def _handle_books(self, query):
        published_date = query.get("published_date", "")
        if published_date and not is_valid_iso_date(published_date):
            self._send_json(
                400,
                {"status": "ERROR", "message": "published_date debe usar formato YYYY-MM-DD."},
            )
            return

        books = self._get_overview_books(published_date)
        if books is None:
            return

        limited_books = books[: parse_limit(query.get("limit"))]
        self._send_json(
            200,
            {
                "status": "OK",
                "endpoint": "/api/books",
                "count": len(limited_books),
                "total_before_limit": len(books),
                "books": limited_books,
            },
        )

    def _handle_books_by_author(self, query):
        author = query.get("author", "")
        if not author:
            self._send_json(
                400, {"status": "ERROR", "message": "Debes enviar author como query string."}
            )
            return

        published_date = query.get("published_date", "")
        if published_date and not is_valid_iso_date(published_date):
            self._send_json(
                400,
                {"status": "ERROR", "message": "published_date debe usar formato YYYY-MM-DD."},
            )
            return

        books = self._get_overview_books(published_date)
        if books is None:
            return

        filtered_books = [book for book in books if contains_text(book.get("author", ""), author)]
        sliced_books = apply_offset_limit(
            filtered_books,
            offset=parse_offset(query.get("offset")),
            limit=parse_limit(query.get("limit")),
        )
        self._send_json(
            200,
            {
                "status": "OK",
                "endpoint": "/api/books/author",
                "query": {"author": author, "published_date": published_date},
                "count": len(sliced_books),
                "total_before_limit": len(filtered_books),
                "books": sliced_books,
            },
        )

    def _handle_books_by_category(self, query):
        list_name = normalize_list_name(query.get("list", "combined-print-and-e-book-fiction"))
        if not list_name:
            self._send_json(400, {"status": "ERROR", "message": "Debes enviar list (categoria)."})
            return

        published_date = query.get("published_date", "")
        if published_date and not is_valid_iso_date(published_date):
            self._send_json(
                400,
                {"status": "ERROR", "message": "published_date debe usar formato YYYY-MM-DD."},
            )
            return

        books = self._get_overview_books(published_date)
        if books is None:
            return

        filtered_books = [book for book in books if matches_category(book, list_name)]
        sliced_books = apply_offset_limit(
            filtered_books,
            offset=parse_offset(query.get("offset")),
            limit=parse_limit(query.get("limit")),
        )
        self._send_json(
            200,
            {
                "status": "OK",
                "endpoint": "/api/books/category",
                "query": {"list": list_name, "published_date": published_date},
                "count": len(sliced_books),
                "total_before_limit": len(filtered_books),
                "books": sliced_books,
            },
        )

    def _handle_books_by_release_date(self, query):
        release_date = query.get("date", "")
        if not release_date:
            self._send_json(
                400, {"status": "ERROR", "message": "Debes enviar date en formato YYYY-MM-DD."}
            )
            return
        if not is_valid_iso_date(release_date):
            self._send_json(400, {"status": "ERROR", "message": "date invalida. Usa YYYY-MM-DD."})
            return

        list_name = normalize_list_name(query.get("list", ""))
        books = self._get_overview_books(release_date)
        if books is None:
            return

        filtered_books = books
        if list_name:
            filtered_books = [book for book in books if matches_category(book, list_name)]

        sliced_books = apply_offset_limit(
            filtered_books,
            offset=parse_offset(query.get("offset")),
            limit=parse_limit(query.get("limit")),
        )
        self._send_json(
            200,
            {
                "status": "OK",
                "endpoint": "/api/books/release-date",
                "query": {"date": release_date, "list": list_name},
                "count": len(sliced_books),
                "total_before_limit": len(filtered_books),
                "books": sliced_books,
            },
        )

    def _handle_books_by_title(self, query):
        title = query.get("title", "")
        if not title:
            self._send_json(400, {"status": "ERROR", "message": "Debes enviar title."})
            return

        published_date = query.get("published_date", "")
        if published_date and not is_valid_iso_date(published_date):
            self._send_json(
                400,
                {"status": "ERROR", "message": "published_date debe usar formato YYYY-MM-DD."},
            )
            return

        books = self._get_overview_books(published_date)
        if books is None:
            return

        filtered_books = [book for book in books if contains_text(book.get("title", ""), title)]
        sliced_books = apply_offset_limit(
            filtered_books,
            offset=parse_offset(query.get("offset")),
            limit=parse_limit(query.get("limit")),
        )
        self._send_json(
            200,
            {
                "status": "OK",
                "endpoint": "/api/books/title",
                "query": {"title": title, "published_date": published_date},
                "count": len(sliced_books),
                "total_before_limit": len(filtered_books),
                "books": sliced_books,
            },
        )

    def _handle_books_by_isbn(self, query):
        isbn = query.get("isbn", "")
        if not isbn:
            self._send_json(400, {"status": "ERROR", "message": "Debes enviar isbn."})
            return

        published_date = query.get("published_date", "")
        if published_date and not is_valid_iso_date(published_date):
            self._send_json(
                400,
                {"status": "ERROR", "message": "published_date debe usar formato YYYY-MM-DD."},
            )
            return

        books = self._get_overview_books(published_date)
        if books is None:
            return

        normalized_isbn = normalize_isbn(isbn)
        filtered_books = [
            book
            for book in books
            if normalized_isbn
            and (
                normalize_isbn(book.get("primary_isbn13", "")) == normalized_isbn
                or normalize_isbn(book.get("primary_isbn10", "")) == normalized_isbn
            )
        ]
        sliced_books = apply_offset_limit(
            filtered_books,
            offset=parse_offset(query.get("offset")),
            limit=parse_limit(query.get("limit")),
        )
        self._send_json(
            200,
            {
                "status": "OK",
                "endpoint": "/api/books/isbn",
                "query": {"isbn": isbn},
                "count": len(sliced_books),
                "total_before_limit": len(filtered_books),
                "books": sliced_books,
            },
        )

    def _get_overview_books(self, published_date):
        cache_key = published_date or "__latest__"
        now = time.time()
        cached_entry = self._overview_cache.get(cache_key)
        if cached_entry and (now - cached_entry["timestamp"] <= 300):
            return cached_entry["books"]

        payload = self._fetch_nyt("/lists/overview.json", {"published_date": published_date})
        if payload is None:
            return None

        result = payload.get("results", {})
        normalized_date = result.get("published_date") or published_date
        bestsellers = result.get("bestsellers_date", "")
        books = []

        for section in safe_list(result.get("lists")):
            list_name = section.get("display_name") or section.get("list_name") or ""
            list_name_encoded = section.get("list_name_encoded") or normalize_list_name(list_name)
            for book in safe_list(section.get("books")):
                books.append(
                    map_book_from_list(
                        book,
                        list_name=list_name,
                        list_name_encoded=list_name_encoded,
                        published_date=normalized_date,
                        bestsellers_date=bestsellers,
                    )
                )
        self._overview_cache[cache_key] = {"timestamp": now, "books": books}
        return books

    def _fetch_nyt(self, path, params):
        api_key = self._get_api_key()
        if not api_key:
            self._send_json(
                500,
                {
                    "status": "ERROR",
                    "message": "Falta variable de entorno NYT_API_KEY en el servidor.",
                },
            )
            return None

        clean_params = {
            key: value for key, value in (params or {}).items() if value not in (None, "")
        }
        clean_params["api-key"] = api_key

        url = f"{API_BASE}{path}?{urlencode(clean_params)}"
        request = Request(
            url,
            headers={
                "Accept": "application/json",
                "User-Agent": "nyt-food-diet-api/1.0",
            },
        )

        try:
            with urlopen(request, timeout=20) as response:
                payload = safe_json_loads(response.read())
                if response.status >= 400:
                    message = extract_nyt_error(payload) or f"NYT devolvio HTTP {response.status}."
                    self._send_json(response.status, {"status": "ERROR", "message": message})
                    return None
        except HTTPError as error:
            payload = safe_json_loads(error.read())
            message = extract_nyt_error(payload) or f"NYT devolvio HTTP {error.code}."
            self._send_json(error.code, {"status": "ERROR", "message": message})
            return None
        except URLError:
            self._send_json(
                502,
                {"status": "ERROR", "message": "No se pudo conectar con NYT API."},
            )
            return None

        if not isinstance(payload, dict):
            self._send_json(
                502,
                {"status": "ERROR", "message": "Respuesta invalida de NYT API."},
            )
            return None

        nyt_status = payload.get("status")
        if nyt_status and nyt_status != "OK":
            self._send_json(
                502,
                {
                    "status": "ERROR",
                    "message": extract_nyt_error(payload) or "NYT respondio sin estado OK.",
                },
            )
            return None

        return payload

    def _get_api_key(self):
        return os.environ.get("NYT_API_KEY", "").strip()

    def _send_json(self, status_code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def parse_limit(value):
    try:
        parsed = int(str(value).strip() or DEFAULT_LIMIT)
    except (TypeError, ValueError):
        return DEFAULT_LIMIT
    if parsed < 1:
        return 1
    if parsed > MAX_LIMIT:
        return MAX_LIMIT
    return parsed


def parse_offset(value):
    try:
        parsed = int(str(value).strip() or "0")
    except (TypeError, ValueError):
        return 0
    return max(0, parsed)


def apply_offset_limit(items, offset, limit):
    if offset >= len(items):
        return []
    return items[offset : offset + limit]


def safe_list(value):
    return value if isinstance(value, list) else []


def safe_json_loads(raw_body):
    try:
        return json.loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, AttributeError):
        return {}


def extract_nyt_error(payload):
    if not isinstance(payload, dict):
        return ""
    fault = payload.get("fault")
    if isinstance(fault, dict) and fault.get("faultstring"):
        return str(fault["faultstring"])
    if payload.get("message"):
        return str(payload["message"])
    errors = payload.get("errors")
    if isinstance(errors, list) and errors:
        return " ".join(str(item) for item in errors)
    return ""


def is_valid_iso_date(value):
    if not DATE_PATTERN.match(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def normalize_list_name(value):
    return re.sub(r"\s+", "-", str(value or "").strip().lower())


def normalize_isbn(value):
    return re.sub(r"[^0-9Xx]", "", str(value or "").strip()).upper()


def contains_text(value, query):
    return str(query or "").strip().lower() in str(value or "").strip().lower()


def matches_category(book, category_query):
    query = normalize_list_name(category_query)
    if not query:
        return False

    encoded = normalize_list_name(book.get("list_name_encoded", ""))
    display = normalize_list_name(book.get("list_name", ""))
    return query == encoded or query == display or query in encoded or query in display


def extract_amazon_url(book):
    for link in safe_list(book.get("buy_links")):
        if str(link.get("name", "")).strip().lower() == "amazon":
            return str(link.get("url", "")).strip()
    return ""


def map_book_from_list(
    book, list_name="", list_name_encoded="", published_date="", bestsellers_date=""
):
    return {
        "title": str(book.get("title", "")).strip(),
        "author": str(book.get("author") or book.get("contributor") or "").strip(),
        "description": str(book.get("description", "")).strip(),
        "publisher": str(book.get("publisher", "")).strip(),
        "book_image": str(book.get("book_image", "")).strip(),
        "amazon_url": extract_amazon_url(book),
        "review_url": "",
        "primary_isbn13": str(book.get("primary_isbn13", "")).strip(),
        "primary_isbn10": str(book.get("primary_isbn10", "")).strip(),
        "rank": book.get("rank"),
        "weeks_on_list": book.get("weeks_on_list"),
        "list_name": list_name,
        "list_name_encoded": list_name_encoded,
        "published_date": published_date,
        "bestsellers_date": bestsellers_date,
    }


def main():
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Servidor iniciado en http://127.0.0.1:{port}")
    print("Usando NYT_API_KEY desde variable de entorno.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
