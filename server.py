"""Small standard-library HTTP server for the RAG chat UI."""

import json
import traceback
from email import policy
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv

load_dotenv()

from graph.graph import app
from ingestion import add_uploaded_document, list_uploaded_documents


ROOT = Path(__file__).parent
WEB_ROOT = ROOT / "web"


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self._send(200, json.dumps({"ok": True}))
        if path == "/api/documents":
            return self._send(200, json.dumps({"documents": list_uploaded_documents()}, ensure_ascii=False))
        relative = "index.html" if path == "/" else path.lstrip("/")
        target = (WEB_ROOT / relative).resolve()
        if WEB_ROOT.resolve() not in target.parents or not target.is_file():
            return self._send(404, "Not found", "text/plain; charset=utf-8")
        mime = "text/html; charset=utf-8" if target.suffix == ".html" else "text/css; charset=utf-8" if target.suffix == ".css" else "text/javascript; charset=utf-8"
        self._send(200, target.read_bytes(), mime)

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/api/documents":
            return self._upload_documents()
        if path != "/api/ask":
            return self._send(404, json.dumps({"error": "Not found"}))
        try:
            length = min(int(self.headers.get("Content-Length", "0")), 100_000)
            payload = json.loads(self.rfile.read(length))
            question = str(payload.get("question", "")).strip()
            if not question:
                return self._send(400, json.dumps({"error": "Bir soru yazın."}, ensure_ascii=False))
            if len(question) > 4000:
                return self._send(400, json.dumps({"error": "Soru 4000 karakterden kısa olmalı."}, ensure_ascii=False))

            result = app.invoke({"question": question})
            sources = []
            seen = set()
            for doc in result.get("documents") or []:
                metadata = getattr(doc, "metadata", {}) or {}
                source = metadata.get("source") or metadata.get("url") or "Bilgi tabanı / web araması"
                if source not in seen:
                    seen.add(source)
                    sources.append({"title": metadata.get("title") or source.rsplit("/", 1)[-1], "url": source if str(source).startswith("http") else None})
            return self._send(200, json.dumps({"answer": result.get("generation", ""), "sources": sources}, ensure_ascii=False))
        except Exception as exc:
            print(f"Request failed: {exc}")
            traceback.print_exc()
            return self._send(500, json.dumps({"error": "Yanıt oluşturulamadı. API anahtarlarını ve servis bağlantısını kontrol edip yeniden deneyin."}, ensure_ascii=False))

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))

    def _upload_documents(self):
        content_type = self.headers.get("Content-Type", "")
        if not content_type.lower().startswith("multipart/form-data"):
            return self._send(400, json.dumps({"error": "Dosyalar multipart/form-data olarak gönderilmeli."}, ensure_ascii=False))
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                return self._send(400, json.dumps({"error": "Yüklenecek dosya seçin."}, ensure_ascii=False))
            if length > 25 * 1024 * 1024:
                return self._send(413, json.dumps({"error": "Toplam yükleme boyutu 25 MB sınırını aşıyor."}, ensure_ascii=False))

            raw = self.rfile.read(length)
            message = BytesParser(policy=policy.default).parsebytes(
                f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("ascii") + raw
            )
            added = []
            for part in message.iter_parts():
                filename = part.get_filename()
                if not filename:
                    continue
                data = part.get_payload(decode=True) or b""
                if len(data) > 15 * 1024 * 1024:
                    raise ValueError(f"{filename}: Dosya 15 MB sınırını aşıyor.")
                chunks = add_uploaded_document(Path(filename).name, data)
                added.append({"name": Path(filename).name, "chunks": chunks})
            if not added:
                return self._send(400, json.dumps({"error": "Yüklenecek dosya seçin."}, ensure_ascii=False))
            return self._send(200, json.dumps({"added": added, "documents": list_uploaded_documents()}, ensure_ascii=False))
        except ValueError as exc:
            return self._send(400, json.dumps({"error": str(exc)}, ensure_ascii=False))
        except Exception as exc:
            print(f"Document upload failed: {exc}")
            traceback.print_exc()
            return self._send(500, json.dumps({"error": "Belgeler eklenemedi. Dosya biçimini ve API bağlantısını kontrol edin."}, ensure_ascii=False))


if __name__ == "__main__":
    host, port = "127.0.0.1", 8000
    print(f"RAG arayüzü hazır: http://{host}:{port}")
    ThreadingHTTPServer((host, port), Handler).serve_forever()
