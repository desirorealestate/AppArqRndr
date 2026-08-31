export type BlockType = "wall" | "window" | "door" | "roof" | "floor" | "grass";

export interface BlockPreset {
  id: string;
  type: BlockType;
  label: string;
  color: string;
  opacity?: number;
}

export interface Voxel {
  id: string;
  x: number;
  z: number;
  level: number;
  type: BlockType;
  color: string;
  opacity?: number;
}

export type Mode = "place" | "erase";
