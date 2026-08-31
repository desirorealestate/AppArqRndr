import type { BlockPreset, Voxel } from "./types";

export const GRID_SIZE = 14;
export const MAX_LEVELS = 3;

export const BLOCK_PRESETS: BlockPreset[] = [
  { id: "wall-brick", type: "wall", label: "Muro ladrillo", color: "#b5541f" },
  { id: "wall-white", type: "wall", label: "Muro blanco", color: "#f2f0e9" },
  { id: "wall-gray", type: "wall", label: "Muro gris", color: "#8a8f94" },
  { id: "window", type: "window", label: "Ventana", color: "#9fd3e8", opacity: 0.65 },
  { id: "door", type: "door", label: "Puerta", color: "#6b4226" },
  { id: "roof-red", type: "roof", label: "Techo teja", color: "#8c2f2f" },
  { id: "roof-gray", type: "roof", label: "Techo gris", color: "#4a4f55" },
  { id: "floor", type: "floor", label: "Piso interior", color: "#d8c9a3" },
  { id: "grass", type: "grass", label: "Jardín", color: "#4caf50" },
];

let idCounter = 0;
export function nextVoxelId() {
  idCounter += 1;
  return `v${idCounter}-${Date.now()}`;
}

/** Genera una casa base sencilla (perímetro con puerta y ventanas, techo y piso)
 * para que el cliente tenga un punto de partida y no vea el lienzo vacío. */
export function generateStarterHouse(): Voxel[] {
  const voxels: Voxel[] = [];
  const size = 8;
  const start = Math.floor((GRID_SIZE - size) / 2);
  const end = start + size - 1;
  const wallColor = "#f2f0e9";
  const roofColor = "#8c2f2f";

  for (let x = start; x <= end; x++) {
    for (let z = start; z <= end; z++) {
      const onEdge = x === start || x === end || z === start || z === end;
      if (!onEdge) {
        voxels.push({ id: nextVoxelId(), x, z, level: 0, type: "floor", color: "#d8c9a3" });
        continue;
      }

      const isDoor = z === start && x === start + Math.floor(size / 2);
      const isWindow =
        !isDoor &&
        ((z === start && (x === start + 1 || x === end - 1)) ||
          (z === end && (x === start + 1 || x === end - 1)) ||
          (x === start && z === start + Math.floor(size / 2)) ||
          (x === end && z === start + Math.floor(size / 2)));

      if (isDoor) {
        voxels.push({ id: nextVoxelId(), x, z, level: 0, type: "door", color: "#6b4226" });
      } else if (isWindow) {
        voxels.push({ id: nextVoxelId(), x, z, level: 0, type: "window", color: "#9fd3e8", opacity: 0.65 });
      } else {
        voxels.push({ id: nextVoxelId(), x, z, level: 0, type: "wall", color: wallColor });
      }
    }
  }

  for (let x = start; x <= end; x++) {
    for (let z = start; z <= end; z++) {
      voxels.push({ id: nextVoxelId(), x, z, level: 1, type: "roof", color: roofColor });
    }
  }

  for (let x = 0; x < GRID_SIZE; x++) {
    for (let z = 0; z < GRID_SIZE; z++) {
      const inHouse = x >= start && x <= end && z >= start && z <= end;
      if (!inHouse) {
        voxels.push({ id: nextVoxelId(), x, z, level: -1, type: "grass", color: "#4caf50" });
      }
    }
  }

  return voxels;
}

export function summarizeDesign(voxels: Voxel[]): string {
  const counts: Partial<Record<Voxel["type"], number>> = {};
  const levels = new Set<number>();

  voxels.forEach((v) => {
    counts[v.type] = (counts[v.type] || 0) + 1;
    if (v.level >= 0) levels.add(v.level);
  });

  const floors = Math.max(levels.size, 1);
  const parts: string[] = [`${floors} planta(s)`];

  if (counts.wall) parts.push(`${counts.wall} tramos de muro`);
  if (counts.window) parts.push(`${counts.window} ventanas`);
  if (counts.door) parts.push(`${counts.door} puertas`);
  if (counts.roof) parts.push(`techo cubriendo ${counts.roof} secciones`);
  if (counts.floor) parts.push(`piso interior definido`);
  if (counts.grass) parts.push(`área de jardín alrededor`);

  return parts.join(", ");
}
