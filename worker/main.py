import json
import os
import threading
import time
from datetime import datetime, timezone

import redis
from fastapi import FastAPI
from pymongo import MongoClient
from pydantic import BaseModel

from pipeline import translate

app = FastAPI()

_mongo = MongoClient(os.environ["MONGO_URI"])
_db = _mongo["asl_translate"]
_redis = redis.from_url(os.environ["REDIS_URL"])


class TranslateRequest(BaseModel):
    text: str


@app.post("/translate")
def translate_endpoint(req: TranslateRequest):
    return translate(req.text)


@app.get("/health")
def health():
    return {"status": "ok"}


def job_worker():
    while True:
        item = _redis.brpop("translations", timeout=5)
        if item is None:
            continue
        _, raw = item
        job = json.loads(raw)
        job_id = job["jobId"]
        text = job["text"]

        pipeline_start = time.monotonic()
        try:
            result = translate(text)
            pipeline_ms = round((time.monotonic() - pipeline_start) * 1000)
            status = result["status"]

            completed_at = datetime.now(timezone.utc)
            _db.jobs.update_one(
                {"jobId": job_id},
                {"$set": {
                    "status": "done" if status == "ok" else "error",
                    "result": result,
                    "completedAt": completed_at,
                    "pipelineMs": pipeline_ms,
                }},
            )
            if status == "ok":
                text_hash = job.get("textHash")
                if text_hash:
                    _db.translations.update_one(
                        {"textHash": text_hash},
                        {"$set": {
                            "textHash": text_hash,
                            "text": text,
                            "result": result,
                            "createdAt": completed_at,
                        }},
                        upsert=True,
                    )
        except Exception as e:
            pipeline_ms = round((time.monotonic() - pipeline_start) * 1000)
            _db.jobs.update_one(
                {"jobId": job_id},
                {"$set": {
                    "status": "error",
                    "result": {"status": "error", "message": str(e)},
                    "completedAt": datetime.now(timezone.utc),
                    "pipelineMs": pipeline_ms,
                }},
            )


if __name__ == "__main__":
    import uvicorn
    worker_thread = threading.Thread(target=job_worker, daemon=True)
    worker_thread.start()
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("WORKER_PORT", 8000)))
