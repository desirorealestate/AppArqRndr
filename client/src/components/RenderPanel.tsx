interface RenderPanelProps {
  image: string | null;
  loading: boolean;
  error: string | null;
  onClose: () => void;
  onRequestQuote: () => void;
}

export default function RenderPanel({ image, loading, error, onClose, onRequestQuote }: RenderPanelProps) {
  if (!loading && !error && !image) return null;

  return (
    <div className="render-overlay">
      <div className="render-panel">
        <button className="close-btn" onClick={onClose} aria-label="Cerrar">
          ×
        </button>

        {loading && (
          <div className="render-loading">
            <div className="spinner" />
            <p>Generando el render fotorrealista de tu casa...</p>
          </div>
        )}

        {!loading && error && (
          <div className="render-error">
            <p>{error}</p>
          </div>
        )}

        {!loading && !error && image && (
          <div className="render-result">
            <h2>¡Así se vería tu casa! 🏡</h2>
            <img src={image} alt="Render fotorrealista de la casa diseñada" />
            <button className="primary-btn" onClick={onRequestQuote}>
              Quiero cotizar la construcción de esta casa
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
