import express from "express";
import cors from "cors";
import dotenv from "dotenv";
import renderRouter from "./routes/render.js";
import leadsRouter from "./routes/leads.js";

dotenv.config();

const app = express();

app.use(cors());
app.use(express.json({ limit: "15mb" }));

app.get("/api/health", (_req, res) => {
  res.json({ ok: true });
});

app.use("/api", renderRouter);
app.use("/api", leadsRouter);

app.use((err, _req, res, _next) => {
  console.error(err);
  res.status(500).json({ error: "Error inesperado en el servidor." });
});

const PORT = process.env.PORT || 4000;
app.listen(PORT, () => {
  console.log(`AppArqRndr backend escuchando en http://localhost:${PORT}`);
});
