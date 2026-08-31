import { Router } from "express";
import OpenAI from "openai";
import { toFile } from "openai/uploads";

const router = Router();

function buildPrompt(description, style) {
  return [
    "Convierte este boceto de bloques 3D en un render arquitectónico fotorrealista de una casa real, tomado como si fuera una fotografía profesional de arquitectura.",
    "Conserva la forma general del diseño: la cantidad de plantas, la posición aproximada de puertas y ventanas, y la silueta del techo.",
    "Usa materiales reales y creíbles (fachada, techo, vidrio, madera, jardín), iluminación natural de día, cielo despejado y césped cuidado alrededor.",
    style ? `Estilo arquitectónico deseado: ${style}.` : "",
    description ? `Detalles del diseño hecho por el cliente: ${description}.` : "",
    "No agregues texto, marcas de agua ni personas en la imagen.",
  ]
    .filter(Boolean)
    .join(" ");
}

router.post("/render", async (req, res) => {
  try {
    const { image, description, style } = req.body || {};

    if (!image || typeof image !== "string") {
      return res.status(400).json({ error: "Falta la imagen del diseño (captura del lienzo 3D)." });
    }

    if (!process.env.OPENAI_API_KEY) {
      return res.status(500).json({
        error: "El servidor no tiene configurada OPENAI_API_KEY. Revisa server/.env.",
      });
    }

    const base64Data = image.replace(/^data:image\/\w+;base64,/, "");
    const buffer = Buffer.from(base64Data, "base64");
    const inputFile = await toFile(buffer, "diseno.png", { type: "image/png" });

    const client = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });
    const prompt = buildPrompt(description, style);

    const result = await client.images.edit({
      model: "gpt-image-1",
      image: inputFile,
      prompt,
      size: "1024x1024",
    });

    const b64 = result.data?.[0]?.b64_json;
    if (!b64) {
      return res.status(502).json({ error: "OpenAI no devolvió una imagen. Intenta de nuevo." });
    }

    res.json({ image: `data:image/png;base64,${b64}` });
  } catch (err) {
    console.error("Error generando render:", err);
    res.status(500).json({ error: "No se pudo generar el render. Intenta de nuevo en unos segundos." });
  }
});

export default router;
