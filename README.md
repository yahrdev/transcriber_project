# Transcriber

A microservice platform that turns video and audio files into text.

Upload a file (or pass a link to it), and the platform converts it to audio, transcribes it with the OpenAI Whisper API and gives you a `.txt` file. Long-running processing happens in the background with **Celery** and **Redis**, so the API responds immediately and the web page shows the progress.

## How it works

```
Browser ──► Web UI ──► Gateway ──► Redis (task queue) ──► Celery worker
                          │                                   │
                          ▼                                   ├──► Downloader   (gets the file by link)
                       MongoDB  ◄── job status ───────────────┤
                                                              ├──► Converter    (video → audio)
                                                              └──► Transcriber  (audio → text, OpenAI Whisper)
```

1. The client sends a file or a link to the **Gateway**.
2. The Gateway validates the request, creates a job in **MongoDB** with status `pending`, puts a task into the **Redis** queue and immediately returns `202 Accepted` with a `job_id`.
3. A **Celery worker** takes the task from the queue and runs the pipeline: download (for links) → convert to audio → transcribe. The job status changes to `processing`, then `completed` or `failed`.
4. The **Web UI** polls the job status every few seconds and shows the download button when the result is ready.

The worker runs with limited concurrency (`--concurrency=2`), because audio processing keeps the whole file in memory. Extra jobs wait in the queue instead of overloading the server.

## Services

| Service | Framework | Port | Responsibility |
|---|---|---|---|
| `web_ui_service` | Flask | 7999 | Upload page, progress page, result download |
| `gateway_service` | FastAPI | 8000 | Public API, validation, job management, Celery tasks |
| `celery_worker` | Celery | — | Runs the processing pipeline in the background (same code as Gateway) |
| `downloader_service` | FastAPI | 8001 | Downloads media by URL or file path |
| `converter_service` | Flask | 8002 | Converts video to audio with ffmpeg / pydub |
| `transcriber_service` | FastAPI | 8003 | Splits audio into chunks and transcribes them with OpenAI Whisper |
| `redis` | — | — | Message broker for Celery |
| `mongo` | — | 27017 | Stores job statuses and results |

All services share a Docker volume for temporary files, so only file paths are passed between them, not the files themselves.

## Gateway API

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/jobs` | Create a job from a link or file path. Returns `202` and `job_id` |
| `POST` | `/jobs/upload` | Create a job from an uploaded file (multipart form). Returns `202` and `job_id` |
| `GET` | `/jobs/{job_id}/status` | Job status: `pending`, `processing`, `completed` or `failed` |
| `GET` | `/jobs/{job_id}/result/download` | Download the result `.txt`. Returns `409` if the job is not finished or failed |

Interactive documentation (Swagger) is available at `http://localhost:8000/docs`.

Errors are returned in one unified format with an error code, for example `BIG_FILE` (413), `NOT_FINISHED` (409) or `INVALID_LANGUAGE_FORMAT` (422).

## Tech stack

- **Python** — FastAPI, Flask, Pydantic
- **Celery + Redis** — background task processing
- **MongoDB** — job storage
- **OpenAI Whisper API** — speech-to-text
- **ffmpeg, pydub** — media conversion
- **Docker, Docker Compose** — multi-stage images, one command to start everything
- **Pytest, unittest** — unit and integration tests

## Getting started

### Requirements

- Docker and Docker Compose
- An OpenAI API key

### 1. Configure the environment

Every service has a `.env.example` file. Copy each of them to `.env` next to it:

```bash
cp .env.example .env
cp gateway_service/.env.example gateway_service/.env
cp converter_service/.env.example converter_service/.env
cp downloader_service/.env.example downloader_service/.env
cp transcriber_service/.env.example transcriber_service/.env
cp web_ui_service/.env.example web_ui_service/.env
```

Then fill in your own values:

- root `.env` — MongoDB username, password and database name;
- `gateway_service/.env` — MongoDB connection string with the same credentials;
- `transcriber_service/.env` — your OpenAI API key.

`.env` files are listed in `.gitignore` and must never be committed.

> **Tip:** set `TRANSCRIBER_TYPE=test_api` in `transcriber_service/.env` to use a mock transcriber and avoid OpenAI costs during development.

### 2. Start the project

```bash
docker compose up -d --build
```

Then open:

- **Web UI:** http://localhost:7999
- **API docs:** http://localhost:8000/docs

Useful commands:

```bash
docker compose ps                        # status of all containers
docker compose logs -f celery_worker     # follow the worker logs
docker compose down                      # stop everything
```

## Testing

Each service has its own unit and integration tests. Run them from the service folder:

```bash
cd gateway_service
python -m pytest tests/unit -v
python -m pytest tests/integration -v
```

Gateway integration tests need a running MongoDB. Celery tasks are mocked in tests, so Redis is not required: the tests check that a task is queued, and run the pipeline directly when the result matters.

## Project structure

```
├── gateway_service/        # API, job pipeline, Celery app and tasks
├── downloader_service/     # downloading media
├── converter_service/      # video → audio
├── transcriber_service/    # audio → text
├── web_ui_service/         # Flask frontend (upload, progress, result pages)
├── docker-compose.yml
└── docker-compose.override.yml   # local development settings
```

## To-do

- [ ] **Update outdated dependencies** — several packages have known vulnerabilities (Dependabot alerts); update them and pin safe versions
- [ ] **Retries for temporary errors** — retry Celery tasks automatically when the OpenAI API is unavailable or rate-limited
- [ ] **Stream large uploads** — save uploaded files to disk in chunks instead of reading the whole file into memory
- [ ] **Per-job file isolation** — store temporary files in a separate folder per job (`/shared/jobs/<job_id>/`) for safe parallel processing
- [ ] **Split the pipeline into a Celery chain** — separate tasks and queues for download, conversion and transcription
- [ ] **Real-time progress** — send progress to the browser with SSE or WebSocket instead of polling
- [ ] **Monitoring** — Flower for Celery, structured logs with `job_id` across all services
- [ ] **Multiple transcription providers** — local Whisper models and other APIs
- [ ] **Payment microservice**
