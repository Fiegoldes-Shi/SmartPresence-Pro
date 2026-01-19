import urllib.request
import os

def download_haarcascade():
    url = "https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_frontalface_default.xml"
    filename = "haarcascade_frontalface_default.xml"
    
    print(f"[INFO] Memeriksa file '{filename}'...")
    if not os.path.exists(filename):
        print("[DOWNLOAD] Sedang mengunduh dari server OpenCV...")
        try:
            urllib.request.urlretrieve(url, filename)
            print("[SUKSES] File berhasil diunduh.")
        except Exception as e:
            print(f"[ERROR] Gagal download: {e}")
    else:
        print("[INFO] File sudah tersedia.")

if __name__ == "__main__":
    download_haarcascade()