# Translation Worker

Python service that translates English text to ASL fingerspelling pose files.

## What it does

1. Consumes jobs from the Redis `translations` queue.
2. Calls the `text_to_gloss_to_pose` CLI (from `spoken-to-signed`) with the bundled ASL fingerspelling lexicon.
3. Writes a `.pose` file to `/shared/outputs/`.
4. Updates the job record in MongoDB with status, result, and pipeline timing.

## Endpoints

- `POST /translate` — direct translation (for debugging, bypasses queue)
- `GET /health` — liveness check

## Language

- Input: English (`en`)
- Output: American Sign Language fingerspelling (`ase`)

## Limitation

Uses fingerspelling only (letter-by-letter). Full ASL vocabulary requires a separate lexicon not currently available open-source.
