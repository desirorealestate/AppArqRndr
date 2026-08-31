import { useCallback, useRef, useState } from "react";
import type * as THREE from "three";
import "./App.css";
import Scene from "./components/Scene";
import Toolbar from "./components/Toolbar";
import RenderPanel from "./components/RenderPanel";
import LeadForm from "./components/LeadForm";
import { BLOCK_PRESETS, generateStarterHouse, nextVoxelId, summarizeDesign } from "./blocks";
import { requestRender } from "./api";
import type { BlockPreset, Mode, Voxel } from "./types";

const STYLE_OPTIONS = [
  "Moderno minimalista",
  "Clásico mexicano",
  "Contemporáneo con madera",
  "Mediterráneo",
];

export default function App() {
  const [voxels, setVoxels] = useState<Voxel[]>([]);
  const [selectedPreset, setSelectedPreset] = useState<BlockPreset>(BLOCK_PRESETS[0]);
  const [mode, setMode] = useState<Mode>("place");
  const [currentLevel, setCurrentLevel] = useState(0);
  const [style, setStyle] = useState(STYLE_OPTIONS[0]);

  const [renderImage, setRenderImage] = useState<string | null>(null);
  const [renderLoading, setRenderLoading] = useState(false);
  const [renderError, setRenderError] = useState<string | null>(null);
  const [showLeadForm, setShowLeadForm] = useState(false);
  const [lastSummary, setLastSummary] = useState("");

  const glRef = useRef<THREE.WebGLRenderer | null>(null);

  const handleReady = useCallback((gl: THREE.WebGLRenderer) => {
    glRef.current = gl;
  }, []);

  const handlePlace = useCallback(
    (x: number, z: number) => {
      setVoxels((prev) => {
        const occupied = prev.some((v) => v.x === x && v.z === z && v.level === currentLevel);
        if (occupied) return prev;
        return [
          ...prev,
          {
            id: nextVoxelId(),
            x,
            z,
            level: currentLevel,
            type: selectedPreset.type,
            color: selectedPreset.color,
            opacity: selectedPreset.opacity,
          },
        ];
      });
    },
    [currentLevel, selectedPreset]
  );

  const handleErase = useCallback((id: string) => {
    setVoxels((prev) => prev.filter((v) => v.id !== id));
  }, []);

  const handleGenerateStarter = useCallback(() => {
    setVoxels(generateStarterHouse());
  }, []);

  const handleClear = useCallback(() => {
    if (voxels.length > 0 && !confirm("¿Vaciar todo el diseño actual?")) return;
    setVoxels([]);
  }, [voxels.length]);

  const handleGenerateRender = useCallback(async () => {
    if (voxels.length === 0) {
      setRenderError("Coloca al menos algunos bloques antes de generar el render.");
      setRenderLoading(false);
      setRenderImage(null);
      return;
    }
    if (!glRef.current) return;

    setRenderLoading(true);
    setRenderError(null);
    setRenderImage(null);

    try {
      const canvas = glRef.current.domElement;
      const image = canvas.toDataURL("image/png");
      const description = summarizeDesign(voxels);
      setLastSummary(description);

      const result = await requestRender({ image, description, style });
      setRenderImage(result.image);
    } catch (err) {
      setRenderError(err instanceof Error ? err.message : "No se pudo generar el render.");
    } finally {
      setRenderLoading(false);
    }
  }, [voxels, style]);

  const closeRenderPanel = () => {
    setRenderImage(null);
    setRenderError(null);
    setRenderLoading(false);
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>🏗️ Diseña tu casa</h1>
        <p>Arma tu casa con bloques como en Los Sims y mira cómo se vería construida.</p>
        <div className="style-picker">
          <label>
            Estilo para el render:{" "}
            <select value={style} onChange={(e) => setStyle(e.target.value)}>
              {STYLE_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </label>
        </div>
      </header>

      <main className="app-body">
        <Toolbar
          selectedPreset={selectedPreset}
          onSelectPreset={setSelectedPreset}
          mode={mode}
          onModeChange={setMode}
          currentLevel={currentLevel}
          onLevelChange={setCurrentLevel}
          onGenerateStarter={handleGenerateStarter}
          onClear={handleClear}
          onGenerateRender={handleGenerateRender}
          generating={renderLoading}
        />

        <div className="scene-wrapper">
          <Scene
            voxels={voxels}
            currentLevel={currentLevel}
            mode={mode}
            onPlace={handlePlace}
            onErase={handleErase}
            onReady={handleReady}
          />
          <p className="scene-hint">
            {mode === "place"
              ? "Haz clic sobre la grilla para colocar el bloque seleccionado."
              : "Haz clic sobre un bloque para borrarlo."}
          </p>
        </div>
      </main>

      <RenderPanel
        image={renderImage}
        loading={renderLoading}
        error={renderError}
        onClose={closeRenderPanel}
        onRequestQuote={() => setShowLeadForm(true)}
      />

      {showLeadForm && <LeadForm designSummary={lastSummary} onClose={() => setShowLeadForm(false)} />}
    </div>
  );
}
