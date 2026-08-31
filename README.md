# AppArqRndr — Diseña tu casa y mira el render antes de construirla

Aplicación web estilo **Los Sims** para que tus clientes diseñen su propia casa
colocando bloques (muros, ventanas, puertas, techos, piso, jardín) en un
lienzo 3D, y luego generen un **render fotorrealista con IA** de lo que
construyeron. La idea: que se enamoren de su diseño y pidan cotización de
construcción contigo.

## Cómo funciona

1. **Modo construcción (cliente)** — En el navegador, el usuario elige un
   bloque de la paleta (muro, ventana, puerta, techo, piso, jardín), un color
   y la planta en la que quiere construir, y hace clic sobre la grilla 3D
   para colocar/quitar bloques, igual que en el modo construcción de Los
   Sims.
2. **Generar render con IA** — Al hacer clic en "Generar render", el
   navegador toma una captura del diseño 3D y un resumen de texto (número de
   muros, ventanas, puertas, pisos, etc.) y se lo envía al backend.
3. **Backend + OpenAI** — El backend arma un prompt fotorrealista de
   arquitectura y llama a la API de imágenes de OpenAI (`gpt-image-1`) en
   modo *edición de imagen*, usando la captura del boceto como referencia
   para mantener la forma y proporciones del diseño. Devuelve la imagen
   generada al navegador.
4. **Cotizar** — El cliente ve el render y puede dejar sus datos
   (nombre, teléfono, email, mensaje) en un formulario de contacto que se
   guarda en el backend como un lead para que tu equipo comercial le dé
   seguimiento.

## Estructura del proyecto

```
AppArqRndr/
├── client/   Frontend (React + Vite + TypeScript + react-three-fiber)
└── server/   Backend (Node + Express + OpenAI SDK)
```

## Requisitos

- Node.js 18+
- Una API key de OpenAI con acceso a generación de imágenes
  (https://platform.openai.com/api-keys)

## Puesta en marcha

### 1. Backend

```bash
cd server
cp .env.example .env
# Edita .env y coloca tu OPENAI_API_KEY
npm install
npm run dev
```

El servidor queda escuchando en `http://localhost:4000`.

### 2. Frontend

En otra terminal:

```bash
cd client
cp .env.example .env   # opcional, por defecto apunta a http://localhost:4000
npm install
npm run dev
```

Abre la URL que imprime Vite (normalmente `http://localhost:5173`).

### Alternativa: levantar ambos con un solo comando

Desde la raíz del repo:

```bash
npm install
npm run dev
```

(usa `concurrently` para correr backend y frontend juntos; de todas formas
necesitas configurar `server/.env` con tu `OPENAI_API_KEY` la primera vez).

## Variables de entorno

**server/.env**
| Variable | Descripción |
| --- | --- |
| `OPENAI_API_KEY` | Clave de la API de OpenAI usada para generar los renders |
| `PORT` | Puerto del backend (por defecto `4000`) |

**client/.env**
| Variable | Descripción |
| --- | --- |
| `VITE_API_URL` | URL base del backend (por defecto `http://localhost:4000`) |

## Dónde quedan los leads

Cada vez que un cliente pide cotización, el backend agrega un registro a
`server/data/leads.json` (nombre, teléfono, email, mensaje, resumen del
diseño y fecha). Es un almacenamiento simple pensado para arrancar rápido;
para producción se recomienda:

- Conectarlo a un CRM o base de datos real (Airtable, Google Sheets, Postgres…).
- Enviar una notificación (email/WhatsApp) al equipo de ventas cuando llegue
  un lead nuevo.
- Agregar autenticación si vas a exponer el backend públicamente, y mover la
  `OPENAI_API_KEY` a un secreto del hosting (Render, Railway, Fly.io, etc.).

## Próximos pasos sugeridos

- Guardar/cargar diseños por usuario (requiere cuentas + base de datos).
- Compartir el diseño y el render por un link público para que el cliente lo
  reenvíe a familiares.
- Más presets de bloques (materiales, alberca, cochera) y plantillas de casa
  para empezar más rápido.
- Panel interno para tu equipo con la lista de leads y sus renders.
