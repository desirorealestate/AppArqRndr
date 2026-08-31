const API_URL = import.meta.env.VITE_API_URL || "http://localhost:4000";

export interface RenderResponse {
  image: string;
}

export async function requestRender(params: {
  image: string;
  description: string;
  style: string;
}): Promise<RenderResponse> {
  const res = await fetch(`${API_URL}/api/render`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.error || "No se pudo generar el render.");
  }
  return data as RenderResponse;
}

export interface LeadPayload {
  name: string;
  phone: string;
  email?: string;
  message?: string;
  designSummary?: string;
}

export async function submitLead(payload: LeadPayload): Promise<void> {
  const res = await fetch(`${API_URL}/api/leads`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.error || "No se pudo enviar tu solicitud.");
  }
}
