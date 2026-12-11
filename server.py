import http.server
import json
import socketserver
import urllib.parse
import urllib.request
import os
from datetime import datetime

PORT = int(os.environ.get("PORT", "8090"))
DIRECTORY = os.path.dirname(os.path.abspath(__file__))
EXTERNAL_DB_PATH = os.path.join(DIRECTORY, "external_database.json")
E_DRIVE_DB_PATH = r"E:\doctor_ai_external_db.json"
SMS_LOG_PATH = os.path.join(DIRECTORY, "sms_confirmations.log")
ADMIN_PHONE = "+8801758871568"


class DoctorAIHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def _send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.path = "/doctor_ai_desktop_diagram.html"

        if self.path.startswith("/api/tts"):
            parsed = urllib.parse.urlparse(self.path)
            params = urllib.parse.parse_qs(parsed.query)
            q = params.get("q", [""])[0]
            lang = params.get("lang", ["bn"])[0]
            if not q:
                self.send_error(400, "Missing query text")
                return
            tts_url = f"https://translate.google.com/translate_tts?ie=UTF-8&tl={urllib.parse.quote(lang)}&client=tw-ob&q={urllib.parse.quote(q)}"
            req = urllib.request.Request(tts_url, headers={"User-Agent": "Mozilla/5.0"})
            try:
                with urllib.request.urlopen(req, timeout=10) as resp:
                    audio_bytes = resp.read()
                self.send_response(200)
                self.send_header("Content-Type", "audio/mpeg")
                self.send_header("Content-Length", str(len(audio_bytes)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(audio_bytes)
            except Exception as e:
                self.send_error(502, f"TTS error: {e}")
            return

        if self.path == "/api/version":
            if os.path.exists(EXTERNAL_DB_PATH):
                try:
                    with open(EXTERNAL_DB_PATH, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    self._send_json(200, {
                        "ok": True,
                        "dbVersion": data.get("dbVersion", 1),
                        "problemCount": len(data.get("problemDB", [])),
                        "updatedAt": data.get("lastExternalSync", "")
                    })
                except Exception as e:
                    self._send_json(500, {"ok": False, "error": str(e)})
            else:
                self._send_json(200, {"ok": True, "dbVersion": 1, "problemCount": 100, "updatedAt": ""})
            return

        if self.path == "/api/load":
            if os.path.exists(EXTERNAL_DB_PATH):
                try:
                    with open(EXTERNAL_DB_PATH, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    self._send_json(200, {"ok": True, "data": data, "path": EXTERNAL_DB_PATH})
                except Exception as e:
                    self._send_json(500, {"ok": False, "error": str(e)})
            else:
                self._send_json(200, {"ok": False, "data": None})
            return

        super().do_GET()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            payload = {}

        if self.path == "/api/save":
            try:
                payload["dbVersion"] = int(payload.get("dbVersion") or 1)
                with open(EXTERNAL_DB_PATH, "w", encoding="utf-8") as f:
                    json.dump(payload, f, ensure_ascii=False, indent=2)
                saved_target = EXTERNAL_DB_PATH
                if os.path.exists("E:\\"):
                    try:
                        with open(E_DRIVE_DB_PATH, "w", encoding="utf-8") as ef:
                            json.dump(payload, ef, ensure_ascii=False, indent=2)
                        saved_target = E_DRIVE_DB_PATH
                    except Exception:
                        pass
                self._send_json(200, {
                    "ok": True,
                    "savedAt": datetime.now().strftime("%H:%M:%S"),
                    "path": saved_target
                })
            except Exception as e:
                self._send_json(500, {"ok": False, "error": str(e)})
            return

        if self.path == "/api/sms-confirm":
            msg = str(payload.get("message", "Doctor AI update")).strip()
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            entry = f"[{ts}] SMS_CONFIRM -> {ADMIN_PHONE}: {msg}\n"
            try:
                with open(SMS_LOG_PATH, "a", encoding="utf-8") as f:
                    f.write(entry)
                self._send_json(200, {
                    "ok": True,
                    "to": ADMIN_PHONE,
                    "message": msg,
                    "timestamp": ts,
                    "smsUri": f"sms:{ADMIN_PHONE}?body={urllib.parse.quote(msg)}"
                })
            except Exception as e:
                self._send_json(500, {"ok": False, "error": str(e)})
            return

        self.send_error(404, "Not found")


if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(("", PORT), DoctorAIHandler) as httpd:
        print(f"Doctor AI server running on http://localhost:{PORT}")
        httpd.serve_forever()
