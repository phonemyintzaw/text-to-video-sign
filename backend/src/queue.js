import Redis from "ioredis";

const redis = new Redis(process.env.REDIS_URL);

export async function enqueueTranslation(jobId, textHash, text) {
  const payload = JSON.stringify({
    jobId,
    textHash,
    text,
    spokenLang: process.env.SPOKEN_LANGUAGE || "en",
    signedLang: process.env.SIGNED_LANGUAGE || "ase",
  });
  await redis.lpush("translations", payload);
}
