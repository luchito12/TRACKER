@echo off
cd /d "%~dp0"
echo Carpeta de trabajo: %cd%

if not exist tracker.py (
    echo ERROR: no encuentro tracker.py en esta carpeta. Ponelo junto a este .bat.
    pause & exit /b 1
)

REM Si existe un venv que NO es Python 3.12, lo borramos y lo rehacemos
if exist venv\Scripts\python.exe (
    venv\Scripts\python.exe -c "import sys; sys.exit(0 if sys.version_info[:2]==(3,12) else 1)"
    if errorlevel 1 (
        echo El venv de esta carpeta no es Python 3.12. Lo borro y lo rehago...
        rmdir /s /q venv
    )
)

if not exist venv\Scripts\python.exe (
    echo Creando entorno con Python 3.12...
    py -3.12 -m venv venv
    if errorlevel 1 (
        echo ERROR: no tenes Python 3.12 instalado. Instalalo desde python.org y reintenta.
        pause & exit /b 1
    )
)
call venv\Scripts\activate

echo Instalando librerias...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR instalando librerias. Mira el mensaje de arriba.
    pause & exit /b 1
)

echo Verificando versiones...
python -c "import sys, mediapipe as mp; print('Python', sys.version.split()[0], '| mediapipe', mp.__version__); mp.solutions.holistic"
if errorlevel 1 (
    echo ERROR: este mediapipe no tiene 'solutions'. Fijate que requirements.txt tenga mediapipe==0.10.21
    pause & exit /b 1
)

echo Descargando modelo de objetos...
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
if errorlevel 1 (
    echo ERROR descargando el modelo. Revisa tu internet.
    pause & exit /b 1
)

echo Limpiando builds viejos...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo Generando exe (tarda varios minutos)...
python -m PyInstaller --noconfirm --clean --onedir --name Tracker --collect-all mediapipe --collect-all ultralytics --collect-all torch --collect-all torchvision --hidden-import torchvision.ops --add-data "yolov8n.pt;." tracker.py
if errorlevel 1 (
    echo ERROR generando el exe. Mira el mensaje de arriba.
    pause & exit /b 1
)

echo.
echo Listo: %cd%\dist\Tracker\Tracker.exe
pause
