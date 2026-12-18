"""
Tracker optimizado: manos + cara + cuerpo (MediaPipe) y objetos (YOLO).
Solo se ejecuta lo que esta prendido, con limite de FPS para no calentar el CPU.

Teclas:
  H = manos on/off      F = cara on/off      B = cuerpo on/off
  O = objetos on/off    C = cambiar de camara  Q / ESC = salir
"""
import os
import sys
import time

import cv2
import mediapipe as mp

# ----------------------- CONFIG -----------------------
CAMERA_INDEX = 0
FRAME_W, FRAME_H = 640, 480   # baja resolucion = mucho menos CPU
TARGET_FPS = 24               # tope de FPS (menos = mas frio). 20-30 va bien
START_ON = {"hands": True, "face": False, "body": False, "objects": False}

YOLO_MODEL = "yolov8n.pt"
YOLO_CONF = 0.40
YOLO_IMGSZ = 320              # tamano de analisis de YOLO (320 liviano, 640 preciso)
YOLO_EVERY_N_FRAMES = 4       # correr YOLO cada N frames
CPU_THREADS = 2               # hilos que puede usar el CPU (menos = menos calor)

# Objetos fuera del set COCO (ej. destornillador). Vacio [] = YOLO normal (80 clases).
CUSTOM_CLASSES = []           # ej: ["screwdriver", "apple", "wrench"]
# -------------------------------------------------------

cv2.setNumThreads(CPU_THREADS)


def resource_path(rel):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)


def open_camera(index):
    backend = cv2.CAP_DSHOW if sys.platform.startswith("win") else cv2.CAP_ANY
    cap = cv2.VideoCapture(index, backend)
    if cap.isOpened():
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)
        cap.set(cv2.CAP_PROP_FPS, TARGET_FPS)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    return cap


def find_cameras(max_index=6):
    found = []
    for i in range(max_index):
        cap = open_camera(i)
        if cap.isOpened() and cap.read()[0]:
            found.append(i)
        cap.release()
    return found


def load_yolo():
    """Se carga solo cuando se prende 'objetos' por primera vez."""
    import torch
    torch.set_num_threads(CPU_THREADS)
    from ultralytics import YOLO
    if CUSTOM_CLASSES:
        from ultralytics import YOLOWorld
        model = YOLOWorld(resource_path("yolov8s-worldv2.pt")
                          if os.path.exists(resource_path("yolov8s-worldv2.pt"))
                          else "yolov8s-worldv2.pt")
        model.set_classes(CUSTOM_CLASSES)
    else:
        path = resource_path(YOLO_MODEL)
        model = YOLO(path if os.path.exists(path) else YOLO_MODEL)
    device = 0 if torch.cuda.is_available() else "cpu"
    return model, device


def draw_label(img, text, x, y, color):
    (w, h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
    cv2.rectangle(img, (x, y - h - 8), (x + w + 6, y), color, -1)
    cv2.putText(img, text, (x + 3, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)


def main():
    mp_draw = mp.solutions.drawing_utils
    mp_styles = mp.solutions.drawing_styles
    mp_hands = mp.solutions.hands
    mp_face = mp.solutions.face_mesh
    mp_pose = mp.solutions.pose

    cameras = find_cameras()
    if not cameras:
        print("No encontre ninguna camara. Si usas Camo, abri Camo Studio y conecta el celu primero.")
        input("Enter para salir...")
        return
    print(f"Camaras disponibles: {cameras}")
    cam_pos = cameras.index(CAMERA_INDEX) if CAMERA_INDEX in cameras else 0
    cap = open_camera(cameras[cam_pos])

    show = dict(START_ON)
    # Cada modelo se crea solo cuando se prende y se libera cuando se apaga
    models = {"hands": None, "face": None, "body": None}
    yolo = None
    yolo_device = "cpu"
    last_boxes = []

    def make(name):
        if name == "hands":
            return mp_hands.Hands(max_num_hands=2, model_complexity=0,
                                  min_detection_confidence=0.5, min_tracking_confidence=0.5)
        if name == "face":
            return mp_face.FaceMesh(max_num_faces=1, refine_landmarks=False,
                                    min_detection_confidence=0.5, min_tracking_confidence=0.5)
        return mp_pose.Pose(model_complexity=1,  # 1 viene incluido; 0 y 2 se descargan de internet
                            min_detection_confidence=0.5, min_tracking_confidence=0.5)

    def sync_models():
        for name in models:
            if show[name] and models[name] is None:
                models[name] = make(name)
            elif not show[name] and models[name] is not None:
                models[name].close()
                models[name] = None

    sync_models()
    frame_i = 0
    fps, t_prev = 0.0, time.time()
    frame_time = 1.0 / TARGET_FPS

    while True:
        t_start = time.time()
        ok, frame = cap.read()
        if not ok:
            time.sleep(0.01)
            continue
        frame = cv2.flip(frame, 1)

        if any(show[k] for k in ("hands", "face", "body")):
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb.flags.writeable = False

            if models["body"]:
                r = models["body"].process(rgb)
                if r.pose_landmarks:
                    mp_draw.draw_landmarks(frame, r.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                                           mp_styles.get_default_pose_landmarks_style())
            if models["face"]:
                r = models["face"].process(rgb)
                if r.multi_face_landmarks:
                    for fl in r.multi_face_landmarks:
                        mp_draw.draw_landmarks(frame, fl, mp_face.FACEMESH_CONTOURS, None,
                                               mp_styles.get_default_face_mesh_contours_style())
            if models["hands"]:
                r = models["hands"].process(rgb)
                if r.multi_hand_landmarks:
                    for hl in r.multi_hand_landmarks:
                        mp_draw.draw_landmarks(frame, hl, mp_hands.HAND_CONNECTIONS,
                                               mp_styles.get_default_hand_landmarks_style(),
                                               mp_styles.get_default_hand_connections_style())

        if show["objects"]:
            if yolo is None:
                print("Cargando modelo de objetos...")
                yolo, yolo_device = load_yolo()
            if frame_i % YOLO_EVERY_N_FRAMES == 0:
                r = yolo.predict(frame, conf=YOLO_CONF, imgsz=YOLO_IMGSZ,
                                 device=yolo_device, verbose=False)[0]
                last_boxes = []
                for b in r.boxes:
                    x1, y1, x2, y2 = map(int, b.xyxy[0])
                    last_boxes.append((x1, y1, x2, y2,
                                       f"{r.names[int(b.cls[0])]} {float(b.conf[0]):.2f}"))
            for x1, y1, x2, y2, label in last_boxes:
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 200, 255), 2)
                draw_label(frame, label, x1, max(y1, 20), (0, 200, 255))

        now = time.time()
        fps = 0.9 * fps + 0.1 * (1.0 / max(now - t_prev, 1e-6))
        t_prev = now
        state = " ".join(f"{k[0].upper()}:{'on' if v else 'off'}" for k, v in show.items())
        cv2.putText(frame, f"FPS {fps:.0f} | cam {cameras[cam_pos]} | {state}",
                    (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.imshow("Tracker (Q para salir)", frame)
        frame_i += 1

        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), 27):
            break
        elif key == ord("h"):
            show["hands"] = not show["hands"]; sync_models()
        elif key == ord("f"):
            show["face"] = not show["face"]; sync_models()
        elif key == ord("b"):
            show["body"] = not show["body"]; sync_models()
        elif key == ord("o"):
            show["objects"] = not show["objects"]; last_boxes = []
        elif key == ord("c") and len(cameras) > 1:
            cap.release()
            cam_pos = (cam_pos + 1) % len(cameras)
            cap = open_camera(cameras[cam_pos])

        # Tope de FPS: duerme lo que sobre del frame para no usar el CPU al maximo
        sleep = frame_time - (time.time() - t_start)
        if sleep > 0:
            time.sleep(sleep)

    for m in models.values():
        if m:
            m.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
