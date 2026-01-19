import cv2
import os
import numpy as np
from config import settings

class FaceTrainer:
    def __init__(self):
        # Inisialisasi Model LBPH
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.detector = cv2.CascadeClassifier(settings.CASCADE_PATH)
        
        # Buat folder model jika belum ada
        if not os.path.exists(settings.MODEL_DIR):
            os.makedirs(settings.MODEL_DIR)

    def get_images_and_labels(self):
        image_paths = [os.path.join(settings.DATA_DIR, f) for f in os.listdir(settings.DATA_DIR) if f.endswith('.jpg')]
        face_samples = []
        ids = []

        print(f"[INFO] Memproses {len(image_paths)} gambar dataset...")

        for image_path in image_paths:
            try:
                # Baca gambar sebagai Grayscale
                img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
                img_numpy = np.array(img, 'uint8')
                
                # Parsing NIM dari nama file (Format: Nama.NIM.Urutan.jpg)
                filename = os.path.split(image_path)[-1]
                id = int(filename.split(".")[1])
                
                # Deteksi wajah lagi untuk memastikan akurasi
                faces = self.detector.detectMultiScale(img_numpy)
                for (x, y, w, h) in faces:
                    face_samples.append(img_numpy[y:y+h, x:x+w])
                    ids.append(id)
            except Exception as e:
                continue # Skip file yang error

        return face_samples, ids

    def train(self):
        faces, ids = self.get_images_and_labels()
        
        if len(ids) == 0:
            raise ValueError("Tidak ada data wajah ditemukan. Lakukan Registrasi dulu.")
            
        # Proses Training
        self.recognizer.train(faces, np.array(ids))
        
        # Simpan Model
        self.recognizer.write(os.path.join(settings.MODEL_DIR, 'training.xml'))
        return len(np.unique(ids))