import { BLOCK_PRESETS, MAX_LEVELS } from "../blocks";
import type { BlockPreset, Mode } from "../types";

interface ToolbarProps {
  selectedPreset: BlockPreset;
  onSelectPreset: (preset: BlockPreset) => void;
  mode: Mode;
  onModeChange: (mode: Mode) => void;
  currentLevel: number;
  onLevelChange: (level: number) => void;
  onGenerateStarter: () => void;
  onClear: () => void;
  onGenerateRender: () => void;
  generating: boolean;
}

const LEVEL_LABELS = ["Planta baja", "Piso 1", "Piso 2"];

export default function Toolbar({
  selectedPreset,
  onSelectPreset,
  mode,
  onModeChange,
  currentLevel,
  onLevelChange,
  onGenerateStarter,
  onClear,
  onGenerateRender,
  generating,
}: ToolbarProps) {
  return (
    <aside className="toolbar">
      <div className="toolbar-section">
        <h2>Bloques</h2>
        <div className="preset-grid">
          {BLOCK_PRESETS.map((preset) => (
            <button
              key={preset.id}
              className={`preset-btn ${selectedPreset.id === preset.id ? "active" : ""}`}
              onClick={() => onSelectPreset(preset)}
              title={preset.label}
            >
              <span className="swatch" style={{ background: preset.color }} />
              {preset.label}
            </button>
          ))}
        </div>
      </div>

      <div className="toolbar-section">
        <h2>Planta</h2>
        <div className="level-row">
          {Array.from({ length: MAX_LEVELS }).map((_, i) => (
            <button
              key={i}
              className={`level-btn ${currentLevel === i ? "active" : ""}`}
              onClick={() => onLevelChange(i)}
            >
              {LEVEL_LABELS[i] ?? `Piso ${i}`}
            </button>
          ))}
        </div>
      </div>

      <div className="toolbar-section">
        <h2>Herramienta</h2>
        <div className="mode-row">
          <button className={`mode-btn ${mode === "place" ? "active" : ""}`} onClick={() => onModeChange("place")}>
            Colocar
          </button>
          <button className={`mode-btn ${mode === "erase" ? "active" : ""}`} onClick={() => onModeChange("erase")}>
            Borrar
          </button>
        </div>
      </div>

      <div className="toolbar-section actions">
        <button className="ghost-btn" onClick={onGenerateStarter}>
          Empezar con una casa base
        </button>
        <button className="ghost-btn danger" onClick={onClear}>
          Vaciar lienzo
        </button>
        <button className="primary-btn" onClick={onGenerateRender} disabled={generating}>
          {generating ? "Generando render..." : "✨ Generar render con IA"}
        </button>
      </div>
    </aside>
  );
}
