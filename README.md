# Tracker

> Real-time hand, face, body and object tracking in Python. Works with your PC webcam or with your phone through Camo Studio. Can be packaged as a standalone Windows `.exe`.

Programa de escritorio en Python que usa la cámara para hacer **tracking de manos, cara y cuerpo** y **detección de objetos** en tiempo real. Funciona tanto con la **cámara de la PC** como con la **app Camo Studio** (el celular como cámara de la PC), y se puede empaquetar como un `.exe` de Windows.

## Características

- Tracking de **manos** (hasta 2, con 21 puntos cada una).
- Malla de **cara** (contornos faciales).
- Esqueleto de **cuerpo** (pose).
- Detección de **objetos** (manzana, tijera, taza, celular, etc.) con YOLO.
- Cada módulo se activa y desactiva en vivo con el teclado: solo corre lo que está prendido, así el procesador no se calienta de más.
- Compatible con la **cámara de la PC** y con **Camo Studio**.
- Se puede descargar como `.exe` listo para usar desde Releases, o clonar el repositorio y ejecutarlo con Python.

## Con qué está hecho

| Herramienta | Para qué se usa |
|---|---|
| [Python 3.12](https://www.python.org/) | Lenguaje del proyecto |
| [OpenCV](https://opencv.org/) | Captura de cámara, ventana y dibujo |
| [MediaPipe](https://developers.google.com/mediapipe) (0.10.21) | Tracking de manos, cara y cuerpo |
| [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) (YOLOv8n) | Detección de objetos |
| [PyTorch](https://pytorch.org/) | Motor sobre el que corre YOLO |
| [PyInstaller](https://pyinstaller.org/) | Generación del `.exe` |

> **Importante:** usá **Python 3.12** (3.10 a 3.12 funcionan). MediaPipe no tiene versiones compatibles con Python 3.13 o 3.14 que incluyan la API `solutions` que usa este proyecto, por eso `requirements.txt` fija `mediapipe==0.10.21`.

## Estructura del proyecto

```
tracker/
├── tracker.py          # Programa principal
├── requirements.txt    # Dependencias con versiones fijadas
├── build_exe.bat       # Script para generar el .exe (Windows)
├── INSTRUCCIONES.txt   # Guía corta de uso
└── README.md
```

## Cómo obtenerlo

Hay dos formas de usar el programa: descargar el `.exe` ya armado (la más fácil) o clonar el repositorio y configurarlo a mano.

### Opción A: descargar el `.exe` (sin instalar nada)

No necesitás Python ni instalar librerías.

1. Entrá a la sección **[Releases](../../releases)** del repositorio y descargá el último `.zip` (por ejemplo `Tracker-windows.zip`).
2. Descomprimilo en cualquier carpeta. Tiene que quedar la carpeta `Tracker` completa, con `Tracker.exe` y `_internal` juntos.
3. (Opcional) Abrí **Camo Studio** y conectá el celular si querés usarlo como cámara.
4. Ejecutá `Tracker.exe`.

Notas:

- Es solo para **Windows**.
- Windows SmartScreen o el antivirus pueden mostrar una advertencia porque el `.exe` no está firmado y fue generado con PyInstaller. Si descargaste el archivo desde este repositorio, podés elegir "Más información" > "Ejecutar de todas formas". Si preferís no confiar en un binario, usá la Opción B y generalo vos mismo.
- La primera vez puede tardar unos segundos en abrir.

### Opción B: clonar el repositorio y configurar todo a mano

Necesitás **Python 3.12** y **Git** instalados.

```bat
git clone https://github.com/TU_USUARIO/TU_REPOSITORIO.git
cd TU_REPOSITORIO
py -3.12 -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
```

Verificá que `python --version` muestre `3.12.x` con el entorno activo. Después seguí con la sección **Cómo usarlo** para ejecutarlo como script o generar tu propio `.exe`.

## Cómo usarlo

Si descargaste el `.exe` (Opción A), simplemente ejecutá `Tracker.exe` y saltá a la sección **Controles**. Lo siguiente es para quienes clonaron el repositorio (Opción B).

### Ejecutar como script

```bat
venv\Scripts\activate
python tracker.py
```

### Generar el `.exe`

Hacé doble clic en `build_exe.bat`. El script crea el entorno si hace falta, instala las dependencias, verifica las versiones y empaqueta todo. Al terminar, el ejecutable queda en:

```
dist\Tracker\Tracker.exe
```

Notas sobre el `.exe`:

- Es una carpeta (`--onedir`): hay que llevar **toda la carpeta `Tracker`**, con `_internal` al lado del `.exe`.
- Pesa bastante (puede superar 1 GB) porque incluye PyTorch.
- Si algo falla, ejecutalo desde `cmd` (`cd dist\Tracker` y luego `Tracker.exe`) para ver el error.

## Cámara: PC o Camo Studio

El programa funciona con **cualquier cámara que Windows reconozca**, así que tenés dos opciones:

1. **Cámara de la PC (webcam):** no hace falta configurar nada. Abrí el programa y listo.
2. **Camo Studio:** permite usar tu celular como cámara de la PC. Abrí **Camo Studio** y conectá el celular **antes** de ejecutar el programa. Camo crea una cámara virtual de Windows que aparece como una cámara más, igual que en Zoom o Meet.

El programa detecta las cámaras disponibles al iniciar. Con la tecla **C** podés cambiar entre ellas hasta encontrar la que querés.

> Algunas cámaras virtuales solo pueden ser usadas por una aplicación a la vez. Si Camo está siendo usada por Zoom, Meet u otra app, cerrala antes de abrir Tracker.

## Controles

| Tecla | Acción |
|---|---|
| `H` | Manos on/off |
| `F` | Cara on/off |
| `B` | Cuerpo on/off |
| `O` | Objetos on/off |
| `C` | Cambiar de cámara |
| `Q` / `ESC` | Salir |

Por defecto arranca solo con las **manos** activadas. Podés cambiarlo en `START_ON`.

## Configuración

Al principio de `tracker.py` hay un bloque de configuración:

| Variable | Descripción |
|---|---|
| `CAMERA_INDEX` | Cámara con la que arranca |
| `FRAME_W`, `FRAME_H` | Resolución (más baja = menos uso de CPU) |
| `TARGET_FPS` | Tope de FPS para no calentar el procesador |
| `START_ON` | Módulos activados al iniciar |
| `YOLO_MODEL` | Modelo de YOLO (`yolov8n.pt` rápido, `yolov8s.pt` o `yolov8m.pt` más precisos) |
| `YOLO_IMGSZ` | Tamaño de análisis de YOLO (320 liviano, 640 preciso) |
| `YOLO_EVERY_N_FRAMES` | Cada cuántos frames corre YOLO |
| `CPU_THREADS` | Hilos de CPU que puede usar |
| `CUSTOM_CLASSES` | Lista de objetos personalizados (ver abajo) |

### Detectar objetos que no están en COCO

El modelo YOLO normal reconoce 80 clases comunes, pero **no** objetos como un destornillador. Para eso podés llenar `CUSTOM_CLASSES` y el programa usa YOLO-World, que detecta lo que le nombres:

```python
CUSTOM_CLASSES = ["screwdriver", "apple", "wrench"]
```

Necesita internet la primera vez para descargar el modelo y es menos preciso que un modelo entrenado para ese objeto específico.

## Rendimiento

Si el procesador se calienta:

- Apagá lo que no uses (`O` es lo que más pesa).
- Bajá `TARGET_FPS` a 15–20.
- Mantené la resolución en 640x480.
- Subí `YOLO_EVERY_N_FRAMES`.
- Con una placa NVIDIA y PyTorch con soporte CUDA, YOLO usa la GPU automáticamente.

## Problemas comunes

- **Windows bloquea el `.exe` o aparece SmartScreen**: es normal en ejecutables sin firmar. Elegí "Más información" > "Ejecutar de todas formas", o generá el `.exe` vos mismo con la Opción B.
- **`No module named 'cv2'`**: no instalaste las dependencias o no activaste el entorno virtual.
- **`module 'mediapipe' has no attribute 'solutions'`**: tenés una versión nueva de MediaPipe o Python 3.13/3.14. Usá Python 3.12 y `mediapipe==0.10.21`.
- **`operator torchvision::nms does not exist` en el `.exe`**: el `.exe` se generó sin incluir `torch` y `torchvision` completos. Usá el `build_exe.bat` incluido.
- **No encuentra ninguna cámara**: abrí Camo Studio y conectá el celular antes de ejecutar, o cerrá otras apps que estén usando la cámara.

## Licencia

Agregá acá la licencia que prefieras (por ejemplo MIT).

## Créditos

Hecho con [OpenCV](https://opencv.org/), [MediaPipe](https://developers.google.com/mediapipe), [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) y [PyTorch](https://pytorch.org/). Camo Studio es una aplicación de terceros y este proyecto no está afiliado a ella.
