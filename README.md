# AI Doctor Ana — Natural Food & Report Verification Platform

100% Free Natural Food Doctor AI with:
- 100-disease internal database (`diseases_db_100.js`) with 3-check verification
- Bangla & British English text mode + audio playback (`/api/tts`)
- Voice input (`en-GB` & `bn-BD`)
- Admin Disease Hub (auto-sync OTA updates via `/api/version` & `/api/load`)
- Mobile PWA install (`manifest.json` + `sw.js`)
- External database persistence (`/api/save` + `E:\doctor_ai_external_db.json` when available)

## Run Locally
```bash
python server.py
```
Open `http://localhost:8090`

## Deploy Globally (Render / Railway)
1. Push this folder to GitHub.
2. Connect the GitHub repository on **Render** (Blueprint / Web Service) or **Railway**.
3. `server.py` automatically binds to `PORT` and serves `/` directly.
