# Filters

Es un proyecto de realidad aumentada que genera un portal interactivo en el video de la cámara utilizando el seguimiento de manos en tiempo real. A través de un gesto natural, el usuario puede alternar entre 13 filtros visuales distintos que se renderizan en vivo dentro del portal, con transiciones suaves y una interfaz moderna.

---

## Características

- Seguimiento de manos en tiempo real mediante MediaPipe Hands.
- Portal en perspectiva construido dinámicamente a partir de las puntas de índice y pulgar de ambas manos.
- **Glow effect** animado con pulsación en los bordes del portal.
- **Transiciones suaves** (crossfade) al cambiar de filtro.
- 13 filtros visuales aplicados exclusivamente dentro del área del portal.
- **HUD overlay** con nombre del filtro, contador y feedback visual al cambiar.
- Sistema de histéresis para evitar cambios accidentales por temblores o imprecisión del tracking.

## Filtros incluidos

| Filtro | Descripción |
|--------|-------------|
| `filtro_grid` | Superposición de cuadrícula sobre la imagen original |
| `filtro_1` | Duotono segmentado por umbrales de luminosidad |
| `filtro_2` | Trama de puntos (halftone) en blanco y negro |
| `filtro_3` | Aberración cromática con separación de canales RGB |
| `filtro_5` | Simulación de cámara térmica mediante colormap |
| `filtro_6` | Estilo vintage sepia con viñeteado y grano |
| `filtro_blanco` | Efecto de vidrio esmerilado sobre la imagen |
| `filtro_rosa` | Halftone en duotono rosa-magenta |
| `filtro_neon` | Detección de bordes Canny con colormap hot y glow |
| `filtro_glitch` | Glitch digital con desplazamiento de slices y aberración |
| `filtro_matrix` | Lluvia de caracteres Matrix en verde sobre la silueta |
| `filtro_pixel` | Pixelación / mosaico con interpálación nearest-neighbor |
| `filtro_oil` | Efecto de pintura al óleo con filtro bilateral |

## Controles

| Tecla | Acción |
|-------|--------|
| **Gesto de manos** | Acercar índice y pulgar de ambas manos para cambiar de filtro |
| `q` | Salir de la aplicación |

## Instalación

Clonar el repositorio:

```bash
git clone https://github.com/mishu006/Filters.git
cd Filters
```

Crear un entorno virtual:

```bash
python -m venv venv
```

Activarlo:

```bash
venv\Scripts\activate      # Windows
source venv/bin/activate   # macOS / Linux
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

Con la cámara activa, levanta ambas manos con el índice y el pulgar extendidos: el portal se genera automáticamente entre ellas. Acércalas para "cerrarlas" y avanzar al siguiente filtro de la lista. Presiona **`q`** con la ventana activa para finalizar la ejecución.

## Estructura del proyecto

```
Filters/
├── main.py            Punto de entrada: bucle de captura, transiciones y ciclo de filtros
├── hand_tracking.py   Detección de dedos extendidos a partir de los landmarks
├── geometry.py        Geometría del portal, glow effect y detección del gesto de cierre
├── filters.py         Definición de los trece filtros disponibles
├── transitions.py     Sistema de transiciones suaves (crossfade con easing)
├── ui.py              HUD overlay: nombre de filtro, contador, flash de feedback
├── requirements.txt
└── README.md
```

## Extender el proyecto

Para agregar un nuevo filtro, basta con definir una función en `filters.py` que reciba un recorte en formato BGR (`numpy.ndarray`) y devuelva un recorte del mismo tamaño:

```python
def filtro_nuevo(roi: np.ndarray) -> np.ndarray:
    return roi
```

Después, incorpórala a la lista `FILTROS` y agrega su nombre a `FILTER_NAMES` al final del archivo. El ciclo de filtros se ajusta automáticamente.

## Stack técnico

- Python 3.10
- OpenCV
- MediaPipe
- NumPy

## Licencia

Este proyecto se distribuye bajo licencia MIT.
