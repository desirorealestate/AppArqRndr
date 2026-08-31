// types/casa.ts

export type TipoAcabado = string; // ej: "madera", "ceramica", "estuco", "ladrillo"

export interface Punto {
  fila: number;
  columna: number;
}

export interface Muro {
  id: string;
  inicio: Punto;
  fin: Punto;
  altura: number; // en metros, ej: 2.5
  acabado?: TipoAcabado;
}

export interface Puerta {
  id: string;
  muroId: string;
  posicion: number; // 0 a 1, qué tan lejos está sobre el muro
  ancho: number; // en metros
}

export interface Ventana {
  id: string;
  muroId: string;
  posicion: number; // 0 a 1
  ancho: number;
  alturaDesdeSuelo: number;
}

export interface Area {
  id: string;
  nombre?: string; // ej: "Sala", "Cocina"
  acabadoPiso?: TipoAcabado;
  metrosCuadrados: number;
}

export interface Planta {
  numero: number; // 1, 2, 3...
  muros: Muro[];
  puertas: Puerta[];
  ventanas: Ventana[];
  areas: Area[];
}

export interface Exterior {
  tipoFachada?: TipoAcabado;
  tipoTecho?: string; // ej: "plano", "a dos aguas", "teja"
  tieneJardin: boolean;
  tienePiscina: boolean;
  estilo?: string; // ej: "moderno", "colonial", "minimalista"
}

export interface ModeloCasa {
  id: string;
  plantas: Planta[];
  exterior: Exterior;
  metrosCuadradosTotal: number;
}
