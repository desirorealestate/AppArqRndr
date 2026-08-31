import { useState } from "react";
import { submitLead } from "../api";

interface LeadFormProps {
  designSummary: string;
  onClose: () => void;
}

export default function LeadForm({ designSummary, onClose }: LeadFormProps) {
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [message, setMessage] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [sent, setSent] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (!name.trim() || !phone.trim()) {
      setError("Por favor completa tu nombre y teléfono.");
      return;
    }

    setSubmitting(true);
    try {
      await submitLead({ name, phone, email, message, designSummary });
      setSent(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "No se pudo enviar tu solicitud.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="render-overlay">
      <div className="render-panel lead-panel">
        <button className="close-btn" onClick={onClose} aria-label="Cerrar">
          ×
        </button>

        {sent ? (
          <div className="lead-success">
            <h2>¡Listo! 🎉</h2>
            <p>Recibimos tus datos. Un asesor se pondrá en contacto contigo pronto para cotizar tu casa.</p>
            <button className="primary-btn" onClick={onClose}>
              Cerrar
            </button>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="lead-form">
            <h2>Cotiza la construcción de tu casa</h2>
            <p className="lead-subtitle">Déjanos tus datos y te contactamos para platicar sobre tu proyecto.</p>

            <label>
              Nombre*
              <input value={name} onChange={(e) => setName(e.target.value)} required />
            </label>
            <label>
              Teléfono*
              <input value={phone} onChange={(e) => setPhone(e.target.value)} required />
            </label>
            <label>
              Email
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
            </label>
            <label>
              Mensaje
              <textarea value={message} onChange={(e) => setMessage(e.target.value)} rows={3} />
            </label>

            {error && <p className="form-error">{error}</p>}

            <button className="primary-btn" type="submit" disabled={submitting}>
              {submitting ? "Enviando..." : "Enviar solicitud"}
            </button>
          </form>
        )}
      </div>
    </div>
  );
}
