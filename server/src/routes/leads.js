import { Router } from "express";
import fs from "fs/promises";
import path from "path";

const router = Router();
const dataFile = path.resolve("data/leads.json");

async function readLeads() {
  try {
    const raw = await fs.readFile(dataFile, "utf-8");
    return JSON.parse(raw);
  } catch {
    return [];
  }
}

router.post("/leads", async (req, res) => {
  try {
    const { name, phone, email, message, designSummary } = req.body || {};

    if (!name || !phone) {
      return res.status(400).json({ error: "Nombre y teléfono son obligatorios." });
    }

    const leads = await readLeads();
    leads.push({
      name: String(name).slice(0, 200),
      phone: String(phone).slice(0, 60),
      email: email ? String(email).slice(0, 200) : "",
      message: message ? String(message).slice(0, 2000) : "",
      designSummary: designSummary ? String(designSummary).slice(0, 500) : "",
      createdAt: new Date().toISOString(),
    });

    await fs.mkdir(path.dirname(dataFile), { recursive: true });
    await fs.writeFile(dataFile, JSON.stringify(leads, null, 2));

    console.log(`Nuevo lead recibido: ${name} (${phone})`);
    res.json({ ok: true });
  } catch (err) {
    console.error("Error guardando lead:", err);
    res.status(500).json({ error: "No se pudo guardar tu solicitud. Intenta de nuevo." });
  }
});

export default router;
