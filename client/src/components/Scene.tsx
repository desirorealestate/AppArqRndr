import { useMemo, useRef } from "react";
import { Canvas, type ThreeEvent } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import * as THREE from "three";
import { GRID_SIZE } from "../blocks";
import type { Voxel } from "../types";

interface SceneProps {
  voxels: Voxel[];
  currentLevel: number;
  mode: "place" | "erase";
  onPlace: (x: number, z: number) => void;
  onErase: (id: string) => void;
  onReady: (gl: THREE.WebGLRenderer) => void;
}

function levelToWorldY(level: number) {
  return level;
}

function FloorPlane({
  level,
  size,
  disabled,
  onPlace,
}: {
  level: number;
  size: number;
  disabled: boolean;
  onPlace: (x: number, z: number) => void;
}) {
  const handleClick = (e: ThreeEvent<MouseEvent>) => {
    e.stopPropagation();
    if (disabled) return;
    const x = Math.floor(e.point.x + size / 2);
    const z = Math.floor(e.point.z + size / 2);
    if (x < 0 || x >= size || z < 0 || z >= size) return;
    onPlace(x, z);
  };

  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, levelToWorldY(level), 0]} onClick={handleClick}>
      <planeGeometry args={[size, size]} />
      <meshBasicMaterial color="#7ec97e" transparent opacity={0.12} side={THREE.DoubleSide} />
    </mesh>
  );
}

function VoxelMesh({
  voxel,
  size,
  eraseMode,
  onErase,
}: {
  voxel: Voxel;
  size: number;
  eraseMode: boolean;
  onErase: (id: string) => void;
}) {
  const position: [number, number, number] = [
    voxel.x - size / 2 + 0.5,
    levelToWorldY(voxel.level) + 0.5,
    voxel.z - size / 2 + 0.5,
  ];

  return (
    <mesh
      position={position}
      onClick={(e) => {
        if (!eraseMode) return;
        e.stopPropagation();
        onErase(voxel.id);
      }}
    >
      <boxGeometry args={[0.98, 0.98, 0.98]} />
      <meshStandardMaterial
        color={voxel.color}
        transparent={voxel.opacity !== undefined}
        opacity={voxel.opacity ?? 1}
      />
    </mesh>
  );
}

export default function Scene({ voxels, currentLevel, mode, onPlace, onErase, onReady }: SceneProps) {
  const readyRef = useRef(false);

  const grouped = useMemo(() => voxels, [voxels]);

  return (
    <Canvas
      shadows={false}
      gl={{ preserveDrawingBuffer: true, antialias: true }}
      camera={{ position: [GRID_SIZE * 0.9, GRID_SIZE * 0.9, GRID_SIZE * 0.9], fov: 45 }}
      onCreated={({ gl }) => {
        gl.setClearColor("#bfe3ff");
        if (!readyRef.current) {
          readyRef.current = true;
          onReady(gl);
        }
      }}
    >
      <ambientLight intensity={0.7} />
      <directionalLight position={[10, 20, 10]} intensity={1.1} />

      <FloorPlane level={currentLevel} size={GRID_SIZE} disabled={mode !== "place"} onPlace={onPlace} />

      {grouped.map((voxel) => (
        <VoxelMesh key={voxel.id} voxel={voxel} size={GRID_SIZE} eraseMode={mode === "erase"} onErase={onErase} />
      ))}

      <gridHelper args={[GRID_SIZE, GRID_SIZE, "#666", "#999"]} position={[0, 0.001, 0]} />
      <OrbitControls makeDefault minDistance={4} maxDistance={40} maxPolarAngle={Math.PI / 2.1} />
    </Canvas>
  );
}
