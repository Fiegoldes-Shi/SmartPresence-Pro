import cv2
import numpy as np

def check_lighting_condition(frame, threshold):
    """Cek apakah gambar terlalu gelap"""
    if frame is None: return False, 0
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    avg_brightness = np.mean(gray)
    return avg_brightness < threshold, avg_brightness

def check_blur(frame, threshold):
    """Cek apakah gambar blur (tidak fokus)"""
    if frame is None: return True, 0
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # Menghitung variansi Laplacian (Metode standar deteksi blur)
    score = cv2.Laplacian(gray, cv2.CV_64F).var()
    is_blurry = score < threshold
    return is_blurry, score