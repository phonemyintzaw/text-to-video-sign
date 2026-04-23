import "dotenv/config";
import express from "express";
import cors from "cors";
import { connect } from "./cache.js";
import { router } from "./routes.js";

const app = express();
app.use(cors());
app.use(express.json());
app.use("/api", router);
app.use("/outputs", express.static(process.env.SHARED_OUTPUT_DIR || "/shared/outputs"));
app.use(express.static("public"));

const port = parseInt(process.env.BACKEND_PORT || "3000");

await connect();
const server = app.listen(port, () => console.log(`Backend listening on port ${port}`));

for (const sig of ["SIGTERM", "SIGINT"]) {
  process.on(sig, () => { server.close(() => process.exit(0)); });
}
