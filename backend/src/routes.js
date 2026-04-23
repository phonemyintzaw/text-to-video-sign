import { createHash, randomUUID } from "crypto";
import express from "express";
import { getCached, createJob, getJob } from "./cache.js";
import { enqueueTranslation } from "./queue.js";

export const router = express.Router();

router.post("/translate", async (req, res) => {
  const text = (req.body.text || "").trim().toLowerCase();
  if (!text) return res.status(400).json({ error: "text is required" });

  const requestStart = Date.now();
  const textHash = createHash("sha256").update(text).digest("hex");
  const cached = await getCached(textHash);
  if (cached) {
    return res.json({ cached: true, latencyMs: Date.now() - requestStart, result: cached.result });
  }

  const jobId = randomUUID();
  await createJob(jobId, text, requestStart);
  await enqueueTranslation(jobId, textHash, text);
  res.json({ cached: false, jobId, status: "pending" });
});

router.get("/job/:jobId", async (req, res) => {
  const job = await getJob(req.params.jobId);
  if (!job) return res.status(404).json({ error: "job not found" });
  res.json(job);
});

router.get("/metrics", async (req, res) => {
  const { getMetrics } = await import("./cache.js");
  res.json(await getMetrics());
});

router.get("/jobs/recent", async (req, res) => {
  const { getRecentJobs } = await import("./cache.js");
  res.json(await getRecentJobs());
});
