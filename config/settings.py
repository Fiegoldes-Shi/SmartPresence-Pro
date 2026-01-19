import os

# ==============================================================================
# CONFIGURATION SETTINGS
# ==============================================================================

# PATHS
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data', 'dataset')
MODEL_DIR = os.path.join(BASE_DIR, 'data', 'models')
CASCADE_PATH = os.path.join(BASE_DIR, 'haarcascade_frontalface_default.xml')

# CAMERA
CAM_ID = 0          # Ganti ke 1 jika webcam eksternal tidak terdeteksi
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

# AI & QUALITY CONTROL
BRIGHTNESS_THRESHOLD = 40  # Minimal cahaya (0-255)
BLUR_THRESHOLD = 50        # Minimal ketajaman (Makin tinggi makin ketat)
CONFIDENCE_THRESHOLD = 85  # Toleransi kemiripan wajah (LBPH)