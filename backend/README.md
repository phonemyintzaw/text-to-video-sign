# Backend API

Node.js/Express service that manages translation requests, job queuing, and caching.

## Endpoints

- `POST /api/translate` — submit English text for translation. Returns cached result immediately or enqueues a job.
- `GET /api/job/:jobId` — poll job status. When `status: "done"`, result contains `pose_file`.
- `GET /api/metrics` — pipeline performance metrics (latency, cache hit rate, job counts).
- `GET /outputs/:filename` — serve a `.pose` file by filename.

## Caching

Results are cached in MongoDB by SHA-256 hash of the input text. Repeat requests return instantly without hitting the worker.

## Queue

Jobs are pushed to a Redis list (`translations`) and consumed by the Python worker via `BRPOP`.
