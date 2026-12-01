# Xpu-Ha Beach Oasis · Reel original v13 · Recreación (para revisión)

**Estado:** reconstrucción hecha sin el máster v13. Los enlaces privados de chatgpt.com (máster y respaldo de audio) no se pueden abrir desde este entorno. No coincide cuadro por cuadro con la versión aprobada y no está publicada.

## Archivos entregados
| Archivo | Contenido |
|---|---|
| `Xpu-Ha_Oasis_Reel_Original_v13_Recreacion.mp4` | Máster HDR |
| `Xpu-Ha_Oasis_Reel_Original_v13_Recreacion.srt` | SRT literal en español |
| `audio/01_Voz_procesada.flac` | Voz limpia, centrada |
| `audio/02_Beat_afro_house_122_BPM_original.flac` | Música |
| `audio/03_Ambiente_mar_sintetizado.flac` | Mar |
| `audio/04_Whooshes.flac` | Whooshes |
| `audio/05_Mezcla_master.flac` | Mezcla final antes de AAC |

Todas las pistas están en estéreo a 48 kHz y alineadas al cuadro 0.

`proyecto/render.py` y `proyecto/audio.py` son el proyecto editable y reproducible: lista de cortes, eventos gráficos con tiempos, capas y mezcla.

## Parámetros comprobados en el MP4 exportado (ffprobe y ebur128)
- **Video:** 1080 × 1920, 30/1 fps constantes, 1.190 cuadros, 39,667 s.
- **Códec:** HEVC Main 10 con etiqueta `hvc1`, yuv420p10le.
- **Color:** BT.2020, matriz no constante y niveles de video. Transferencia HLG (arib‑std‑b67).
- **Tasas:** video ≈ 12,02 Mb/s. Audio AAC LC estéreo a 48 kHz y 256 kb/s objetivo (medido ≈ 270 kb/s).
- **Contenedor:** `moov` antes de `mdat` (arranque rápido).
- **Loudness:** −12,5 LUFS integrados y −1,5 dBTP después de codificar en AAC.
- **Revisión de imagen:** se decodificó completo sin errores. No hay cuadros negros ni congelados (freezedetect) y hay movimiento hasta el último cuadro.

## Montaje (cuadros máster [inicio, fin))
| Cuadros | Fuente | Origen |
|---|---|---|
| [0,114) | A1 | 1,033 s |
| [114,280) | A2 | 1,733 s |
| [280,425) | A3 | 1,433 s |
| [425,577) | A4 | 1,500 s |
| [577,901) | VO (M4A) | 19,000–29,800 s |
| [901,1190) | A5 | 0,500 s |

Las A1–A5 están grabadas a 24 fps y se convirtieron a 30 fps duplicando cuadros, sin cambiar la velocidad.

Inserto:
| Cuadros | Toma | Estado |
|---|---|---|
| [577,639) | B3 @ 345,0 s, recorte 9:16 | **Elegida a ojo** |
| [639,711) | B1 @ 4,10 s | Exacta según el prompt |
| [711,749) | B5 @ 5,0 s, glorieta | **Elegida a ojo** |
| [749,806) | B2 @ 0,50 s, recorte 9:16 a la izquierda (casas con alberca) | **Cambiada en v2** por más construcciones visibles |
| [806,842) | B6 @ 20,5 s, club de playa | **Elegida a ojo** |
| [842,877) | B2 @ 26,50 s, girada 90° a vertical a cuadro completo | Exacta según el prompt |
| [877,901) | B8 @ 3,0 s, canchas con mesas | **Elegida a ojo** |

Las cuatro marcadas no se compararon con el máster porque no está disponible. Hay que confirmarlas con el v13.

## Audio
- **Voz:** es la grabación original (A1–A5 y el M4A independiente para el inserto).
  - Limpieza: filtro de graves y reducción de ruido FFT suave.
  - Cada clip se igualó a −20 LUFS antes de comprimir (2,5:1).
  - A4 lleva corte extra en 320 Hz y expansión suave para acortar la cola de sala. No es un des‑reverberador dedicado.
  - Sin voz sintética.
- **Música, mar y whooshes: recreados, no son las pistas originales del v13.** Los generé por síntesis en este entorno, así que no tienen samples de terceros.
  - Música: afro house de 122 BPM en 4/4. Lleva bombo al piso, bajo sincopado, congas y bongós, shaker y hats, y pad y pluck que se abren en el inserto.
  - Mezcla: música sola −22,8 LUFS y mar solo −34,8 LUFS. La música baja unos 4 dB bajo la voz y sube +1,5 dB en el B‑roll.
  - Whooshes (v2): 3,80 s (arrastre A1→A2), 9,33 s y 14,17 s (cortes entre clips), 19,23 s y 30,03 s (entrada y salida del inserto), cada corte de dron con whooshes cortos y suaves, y un swish ligero bajo la entrada de cada titular grande.
  - Si se consigue `audio/` del respaldo v13, reemplazar con `04_Mezcla_aprobada.flac` (sola, sin sumar las demás pistas).
- No pude escuchar la mezcla. Solo verifiqué con mediciones (LUFS, picos y niveles relativos).

## Imagen
- **A1–A5:** la señal HLG original se mantiene sin filtro ni corrección de color.
- **B‑roll SDR Rec.709:** por toma, balance de blancos parcial, exposición (más subida en la costa y en B6), curva S suave y +13–14 % de croma. Después se convirtió a HLG/BT.2020 con el método de luz de display BT.2408 (blanco SDR = 203 cd/m², 75 % HLG).
- **B8 (ya en HLG):** solo +12 % de croma.
- **Titulares detrás de Giovanni:** recorte de persona con MediaPipe multiclase, en dos pasadas (cuerpo y torso/cabeza), refinado con filtro guiado. Se calcula cuadro a cuadro sobre el mismo cuadro, sin retraso.
- **Tipografía:** DejaVu Sans Bold/Regular en todo el reel; blanco HLG ≈ 0,80 con sombra corta.

## Pendiente o diferente del pedido (para decidir en revisión)
1. Comparar con el máster v13: encuadres, orden y pausas de los textos, y las tomas equivalentes del inserto.
2. Los tiempos por palabra salen de la envolvente de la voz y de los tiempos guía del prompt. No hubo transcripción automática porque los modelos no se pueden descargar aquí. El SRT y los acentos de texto pueden estar desfasados ±100–200 ms.
3. **Tracking (v2):** seguimiento de cabeza y hombros en A1–A5. Acercamiento progresivo 1,10→1,17/1,18 (en A4 solo 1,04→1,07, corrección mínima), con recentrado suavizado hacia el sujeto. Se decodifica a 1,2× desde el 4K, así que no hay reescalado hacia arriba.
4. El texto frontal blanco pierde contraste sobre fondos muy claros (A1 «Revisa estas», B8 «CLUB DEPORTIVO» sobre cielo). Se puede agregar una caja translúcida si en revisión no se lee.
5. Falta revisar el recorte cuadro a cuadro por un humano, sobre todo en cruces de manos y cabello en A4 y A5.
6. Monto, financiamiento y crédito son reproducción de la locución histórica. **Hay que confirmar condiciones y vigencia antes de publicar.** No se agregaron precios, tasas ni otras promesas, y no aparece el nombre comercial del club de playa.

## Cambios v2 (según comentarios)
- Los titulares grandes detrás del sujeto duran más:
  - INVERTIR EN UN / TERRENO: 0,80–2,40 s (antes 1,06–2,15). Entra antes de «invertir».
  - YA EXISTE: hasta 5,80 s.
  - LISTO PARA / CONSTRUIR: 8,00 s hasta el corte.
  - TERRENOS / GRANDES: 11,37–13,00 s, con el subtítulo «la dimensión de los terrenos» abajo.
  - BENEFICIOS / PROPIETARIOS: 16,65 s hasta el corte (19,23 s).
  - DESDE UN / MILLÓN / DE PESOS: hasta 34,35 s.
- Toma de «comunidad habitada»: B2 @ 0,50 s, con más casas visibles.
- Más whooshes y tracking de cabeza y hombros (detalles arriba).
- **Nota:** «TERRENOS GRANDES» y que el monto siga en pantalla hasta 34,35 s son cambios pedidos sobre el v13.
