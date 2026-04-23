import { MongoClient } from "mongodb";

let translations, jobs;

export async function connect() {
  const client = new MongoClient(process.env.MONGO_URI);
  await client.connect();
  const db = client.db();
  translations = db.collection("translations");
  jobs = db.collection("jobs");
  await jobs.createIndex({ jobId: 1 }, { unique: true });
}

export async function getCached(textHash) {
  return translations.findOne({ textHash });
}

export async function createJob(jobId, text, requestStartMs) {
  await jobs.insertOne({
    jobId,
    text,
    status: "pending",
    createdAt: new Date(),
    requestStartMs,
  });
}

export async function getJob(jobId) {
  return jobs.findOne({ jobId });
}

export async function getRecentJobs(limit = 20) {
  return jobs.find().sort({ createdAt: -1 }).limit(limit).toArray();
}

export async function getMetrics() {
  const [total, done, errors, cacheSize] = await Promise.all([
    jobs.countDocuments(),
    jobs.countDocuments({ status: "done" }),
    jobs.countDocuments({ status: "error" }),
    translations.countDocuments(),
  ]);

  const latencyData = await jobs.aggregate([
    { $match: { status: "done", pipelineMs: { $exists: true } } },
    {
      $group: {
        _id: null,
        avgPipelineMs: { $avg: "$pipelineMs" },
        minPipelineMs: { $min: "$pipelineMs" },
        maxPipelineMs: { $max: "$pipelineMs" },
        p50: { $percentile: { input: "$pipelineMs", p: [0.5], method: "approximate" } },
        p95: { $percentile: { input: "$pipelineMs", p: [0.95], method: "approximate" } },
      },
    },
  ]).toArray();

  const latency = latencyData[0] ?? {};
  const cacheHitRate = total > 0
    ? ((cacheSize / (total + cacheSize)) * 100).toFixed(1)
    : "0.0";

  return {
    jobs: { total, done, errors, pending: total - done - errors },
    cacheEntries: cacheSize,
    cacheHitRatePct: parseFloat(cacheHitRate),
    pipeline: {
      avgMs: Math.round(latency.avgPipelineMs ?? 0),
      minMs: Math.round(latency.minPipelineMs ?? 0),
      maxMs: Math.round(latency.maxPipelineMs ?? 0),
      p50Ms: Math.round((latency.p50?.[0]) ?? 0),
      p95Ms: Math.round((latency.p95?.[0]) ?? 0),
    },
  };
}
