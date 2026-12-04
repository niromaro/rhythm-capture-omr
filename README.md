# rhythm-capture-omr

The photo reader behind [Rhythm Capture](https://nirmaromclarinet.com/rhythm-capture/):
a small web service that takes a photo or scan of printed sheet music and returns MusicXML.

The recognition is done by [homr](https://github.com/liebharc/homr) (AGPL-3.0), used unchanged.
This repository only wraps it in an HTTP endpoint, so under the AGPL its source is public here.

## API

| Request | Answer |
| --- | --- |
| `GET /` | `{"status":"ok", "seconds_today":…, "daily_seconds":…}` |
| `POST /read` with the file as the body and `Content-Type: image/jpeg`, `image/png`, `image/webp` or `application/pdf` (≤ 15 MB) | MusicXML (`application/vnd.recordare.musicxml+xml`), or `{"error": "…"}` with 4xx/5xx |

Uploads are written to a temporary folder for the reading and deleted before the answer is sent.

## Limits

Environment variables, all optional:

- `DAILY_SECONDS` (default 2500): reading time per day for the whole service; then 429 until tomorrow.
- `PER_VISITOR` (default 40): readings per visitor (IP) per day.
- `READ_TIMEOUT` (default 150): seconds before one reading is stopped.
- `ALLOWED_ORIGINS_REGEX`: which sites may call it from a browser (default: the site, its Cloudflare previews, localhost).

The counters are kept in memory, so they reset when the service sleeps. A flood of requests keeps
it awake, so the limits hold when they are needed.

## Run

```
pip install -r requirements.txt
python -m homr.main --init --no-title      # downloads the models once
uvicorn server:app --port 8080
curl -H "Content-Type: image/png" --data-binary @page.png localhost:8080/read > page.musicxml
```

Deploying to Google Cloud Run: [docs/deploy-he.md](docs/deploy-he.md) (Hebrew).

## License

AGPL-3.0, the same as homr. See [LICENSE](LICENSE).
