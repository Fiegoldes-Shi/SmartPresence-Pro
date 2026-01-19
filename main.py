import customtkinter as ctk
import cv2
import os
import sys
import time
import shutil
import threading
import numpy as np
from PIL import Image, ImageDraw, ImageTk, ImageFont

# Import Modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from config import settings
from modules.trainer import FaceTrainer
from modules.utils import check_lighting_condition, check_blur

# ==========================================
# 🎨 DESIGN SYSTEM (APPLE PRO DARK)
# ==========================================
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

COLOR_BG        = "#000000"  # Pure Black
COLOR_CARD      = "#1C1C1E"  # Card Gray
COLOR_ACCENT    = "#0A84FF"  # iOS Blue
COLOR_SUCCESS   = "#30D158"  # iOS Green
COLOR_DANGER    = "#FF453A"  # iOS Red
COLOR_WARNING   = "#FF9F0A"  # iOS Orange
COLOR_TEXT      = "#FFFFFF"
COLOR_SUBTEXT   = "#8E8E93"

# Fonts yang Mudah Dibaca
FONT_HERO       = ("Segoe UI", 28, "bold")
FONT_TITLE      = ("Segoe UI", 22, "bold")
FONT_SUBTITLE   = ("Segoe UI", 16)
FONT_BODY       = ("Segoe UI", 14)
FONT_CAPTION    = ("Segoe UI", 12)

class SmartPresenceApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Setup Jendela Aplikasi
        self.title("Sistem Absensi Wajah")
        self.geometry("1100x720") 
        self.resizable(False, False)
        self.configure(fg_color=COLOR_BG)

        # Variables
        self.cap = None
        self.is_running = False
        self.mode = "HOME"
        
        # Load AI
        self.face_cascade = cv2.CascadeClassifier(settings.CASCADE_PATH)
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.model_loaded = self._load_model()
        self.names_map = self._load_names_map()

        # Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._setup_sidebar()
        self._setup_main_area()
        self.nav_verify()

    # --- HELPERS ---
    def _load_model(self):
        path = os.path.join(settings.MODEL_DIR, 'training.xml')
        if os.path.exists(path):
            self.recognizer.read(path)
            return True
        return False

    def _load_names_map(self):
        names = {}
        if os.path.exists(settings.DATA_DIR):
            for f in os.listdir(settings.DATA_DIR):
                try: names[int(f.split('.')[1])] = f.split('.')[0]
                except: continue
        return names

    def _check_existing_data(self, nim):
        if not os.path.exists(settings.DATA_DIR): return False
        for f in os.listdir(settings.DATA_DIR):
            if f".{nim}." in f:
                return True
        return False

    def _delete_user_data(self, nim):
        if not os.path.exists(settings.DATA_DIR): return
        for f in os.listdir(settings.DATA_DIR):
            if f".{nim}." in f:
                os.remove(os.path.join(settings.DATA_DIR, f))

    # ==========================================
    # 📱 SIDEBAR (MENU KIRI)
    # ==========================================
    def _setup_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=COLOR_CARD)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # Header Aplikasi
        title_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        title_frame.pack(pady=(50, 40), padx=30, anchor="w")
        ctk.CTkLabel(title_frame, text="SmartPresence", font=("Segoe UI", 22, "bold"), text_color="white").pack(anchor="w")
        ctk.CTkLabel(title_frame, text="Sistem Absensi Digital", font=FONT_CAPTION, text_color=COLOR_SUBTEXT).pack(anchor="w")

        # Menu Navigasi
        self.btn_verify = self._create_nav_btn("Menu Absensi", self.nav_verify)
        self.btn_reg  = self._create_nav_btn("Daftar Wajah Baru", self.nav_reg)
        
        # Tombol Keluar (Posisi disesuaikan agar rapi tanpa versi)
        ctk.CTkButton(self.sidebar, text="Keluar Aplikasi", fg_color="#2C2C2E", hover_color=COLOR_DANGER, 
                      height=45, width=200, corner_radius=20, font=FONT_BODY, command=self.on_close).pack(side="bottom", pady=40)

    def _create_nav_btn(self, text, command):
        btn = ctk.CTkButton(self.sidebar, text=text, fg_color="transparent", text_color=COLOR_SUBTEXT,
                            hover_color="#2C2C2E", anchor="w", height=50, width=220, 
                            corner_radius=12, font=FONT_BODY, command=command)
        btn.pack(pady=5, padx=20)
        return btn

    def _highlight_btn(self, active_btn):
        for btn in [self.btn_verify, self.btn_reg]:
            btn.configure(fg_color="transparent", text_color=COLOR_SUBTEXT)
        active_btn.configure(fg_color=COLOR_ACCENT, text_color="white")

    # ==========================================
    # 🖥️ AREA UTAMA (KANAN)
    # ==========================================
    def _setup_main_area(self):
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=30, pady=30)

    def _clear_main(self):
        self.unbind('<Return>') 
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def nav_verify(self):
        self._stop_camera()
        self._clear_main()
        self._highlight_btn(self.btn_verify)
        self.show_verify_ui()

    def nav_reg(self):
        self._stop_camera()
        self._clear_main()
        self._highlight_btn(self.btn_reg)
        self.show_register_ui()

    # ==========================================
    # 1. HALAMAN ABSENSI (User Friendly)
    # ==========================================
    def show_verify_ui(self):
        center = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        center.pack(expand=True, fill="both")

        ctk.CTkLabel(center, text="", height=10).pack() # Spacer

        ctk.CTkLabel(center, text="Absensi Wajah", font=FONT_HERO).pack(pady=(0, 5))
        ctk.CTkLabel(center, text="Silakan masukkan NIM Anda untuk absen.", font=FONT_BODY, text_color=COLOR_SUBTEXT).pack(pady=(0, 20))
        
        # Input NIM
        self.verify_input = ctk.CTkEntry(center, placeholder_text="Tulis NIM Anda disini...", width=300, height=50, 
                                         justify="center", font=("Segoe UI", 20, "bold"), fg_color=COLOR_CARD, 
                                         border_width=0, corner_radius=14)
        self.verify_input.pack(pady=5)
        self.verify_input.focus()

        self.bind('<Return>', lambda e: self.start_verification())

        # Tombol Scan (Tanpa tulisan Enter)
        self.btn_scan = ctk.CTkButton(center, text="Mulai Cek Wajah", width=180, height=45, fg_color=COLOR_ACCENT, corner_radius=22,
                                      font=("Segoe UI", 14, "bold"), command=self.start_verification)
        self.btn_scan.pack(pady=15)

        # Tempat Kamera
        self.cam_placeholder = ctk.CTkLabel(center, text="", width=400, height=400)
        self.cam_placeholder.pack(pady=5)
        
        self.lbl_verify_msg = ctk.CTkLabel(center, text="Silakan isi NIM lalu klik tombol.", font=FONT_BODY, text_color=COLOR_SUBTEXT)
        self.lbl_verify_msg.pack(pady=5)

    def start_verification(self):
        nim = self.verify_input.get()
        if not nim.isdigit():
            self.lbl_verify_msg.configure(text="⚠️ Mohon masukkan NIM dengan angka yang benar.", text_color=COLOR_DANGER)
            return
        
        target = int(nim)
        if target not in self.names_map:
            self.lbl_verify_msg.configure(text="⚠️ NIM tersebut belum terdaftar.", text_color=COLOR_DANGER)
            return

        self.verify_input.configure(state="disabled")
        self.verify_target = {'nim': target, 'name': self.names_map[target], 'counter': 0}
        self.mode = "VERIFY"
        self._start_camera()

    # ==========================================
    # 2. HALAMAN PENDAFTARAN (User Friendly)
    # ==========================================
    def show_register_ui(self):
        ctk.CTkLabel(self.main_frame, text="Pendaftaran Wajah Baru", font=FONT_HERO).pack(anchor="w", pady=(0, 5))
        ctk.CTkLabel(self.main_frame, text="Kami perlu merekam wajah Anda dari 5 arah agar akurat.", font=FONT_BODY, text_color=COLOR_SUBTEXT).pack(anchor="w", pady=(0, 15))

        self.entry_name = self._create_input("Nama Lengkap Anda")
        self.entry_nim = self._create_input("NIM Anda (Angka)")

        self.bind('<Return>', lambda e: self.pre_check_registration())

        # Tombol Register (Tanpa tulisan Enter)
        ctk.CTkButton(self.main_frame, text="Mulai Proses Perekaman", height=45, fg_color=COLOR_ACCENT, corner_radius=22,
                      font=("Segoe UI", 14, "bold"), command=self.pre_check_registration).pack(pady=15, fill="x")

        self.reg_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.reg_container.pack(fill="both", expand=True)
        
        self.cam_placeholder = ctk.CTkLabel(self.reg_container, text="", height=10, fg_color="transparent")
        self.cam_placeholder.pack()
        self.lbl_status = ctk.CTkLabel(self.reg_container, text="", font=FONT_CAPTION, text_color=COLOR_SUBTEXT)
        self.lbl_status.pack(pady=5)

    def _create_input(self, placeholder):
        entry = ctk.CTkEntry(self.main_frame, placeholder_text=placeholder, height=45, corner_radius=12,
                             fg_color=COLOR_CARD, border_width=0, font=("Segoe UI", 16))
        entry.pack(pady=6, fill="x")
        return entry

    def pre_check_registration(self):
        name = self.entry_name.get()
        nim = self.entry_nim.get()

        if not name or not nim.isdigit():
            self.lbl_status.configure(text="⚠️ Mohon lengkapi Nama dan NIM dengan benar.", text_color=COLOR_WARNING)
            return

        if self._check_existing_data(nim):
            self.show_overwrite_confirmation(name, nim)
        else:
            self.start_registration_camera(name, nim)

    def show_overwrite_confirmation(self, name, nim):
        """Popup Konfirmasi Data Ganda"""
        top = ctk.CTkToplevel(self)
        top.geometry("380x230")
        top.overrideredirect(True)
        top.configure(fg_color=COLOR_CARD)
        
        x = self.winfo_x() + (self.winfo_width()//2) - 190
        y = self.winfo_y() + (self.winfo_height()//2) - 115
        top.geometry(f"+{x}+{y}")
        
        ctk.CTkFrame(top, height=4, fg_color=COLOR_WARNING).pack(fill="x")

        ctk.CTkLabel(top, text="NIM Sudah Terdaftar", font=FONT_TITLE, text_color="white").pack(pady=(25, 10))
        ctk.CTkLabel(top, text=f"Data wajah untuk NIM {nim} sudah ada.", font=FONT_BODY, text_color=COLOR_SUBTEXT).pack()
        ctk.CTkLabel(top, text="Apakah Anda ingin memperbarui foto wajah?", font=FONT_BODY, text_color=COLOR_SUBTEXT).pack()

        btn_frame = ctk.CTkFrame(top, fg_color="transparent")
        btn_frame.pack(pady=(25, 0), fill="x", padx=30)

        def on_cancel():
            top.destroy()
            self.lbl_status.configure(text="Pendaftaran dibatalkan.", text_color=COLOR_SUBTEXT)

        def on_update():
            top.destroy()
            self._delete_user_data(nim)
            self.start_registration_camera(name, nim)

        ctk.CTkButton(btn_frame, text="Batalkan", fg_color="#2C2C2E", hover_color=COLOR_DANGER, width=130, height=40, corner_radius=20, command=on_cancel).pack(side="left")
        ctk.CTkButton(btn_frame, text="Perbarui Data", fg_color=COLOR_ACCENT, width=130, height=40, corner_radius=20, command=on_update).pack(side="right")
        
        top.grab_set()

    def start_registration_camera(self, name, nim):
        self.reg_data = {
            'name': name, 'nim': nim, 'count': 0, 'max_per_phase': 10,
            'phases': ["DEPAN", "KIRI", "KANAN", "ATAS", "BAWAH"],
            'current_phase_idx': 0, 'is_paused': True,
            'timer_start': time.time(), 'countdown_duration': 3
        }
        
        if not os.path.exists(settings.DATA_DIR): os.makedirs(settings.DATA_DIR)
        
        for w in self.reg_container.winfo_children(): w.destroy()
        
        self.cam_placeholder = ctk.CTkLabel(self.reg_container, text="", width=500, height=375)
        self.cam_placeholder.pack(pady=(10, 10)) 
        
        self.lbl_status = ctk.CTkLabel(self.reg_container, text="Menyiapkan kamera...", font=FONT_BODY)
        self.lbl_status.pack()

        self.mode = "REGISTER"
        self._start_camera()

    def show_registration_success(self, name, nim):
        """Tampilan Sukses"""
        self._stop_camera()
        for w in self.reg_container.winfo_children(): w.destroy()

        success_card = ctk.CTkFrame(self.reg_container, fg_color=COLOR_CARD, corner_radius=20)
        success_card.pack(fill="both", expand=True, padx=80, pady=20)

        ctk.CTkLabel(success_card, text="✓", font=("Arial", 90), text_color=COLOR_SUCCESS).pack(pady=(30, 10))
        
        ctk.CTkLabel(success_card, text="Pendaftaran Berhasil!", font=FONT_TITLE).pack()
        ctk.CTkLabel(success_card, text=f"{name}", font=("Segoe UI", 20, "bold"), text_color=COLOR_ACCENT).pack(pady=(5, 0))
        ctk.CTkLabel(success_card, text=f"NIM: {nim}", font=FONT_BODY, text_color=COLOR_SUBTEXT).pack(pady=5)

        ctk.CTkButton(success_card, text="Selesai & Kembali", height=45, width=220, fg_color=COLOR_ACCENT, 
                      corner_radius=22, font=("Segoe UI", 14, "bold"), command=self.nav_verify).pack(pady=(20, 20))

    # ==========================================
    # 📷 LOGIKA KAMERA & DETEKSI
    # ==========================================
    def _start_camera(self):
        if self.cap is None:
            self.cap = cv2.VideoCapture(settings.CAM_ID, cv2.CAP_DSHOW)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, settings.FRAME_WIDTH)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, settings.FRAME_HEIGHT)
        self.is_running = True
        self._camera_loop()

    def _stop_camera(self):
        self.is_running = False
        if self.cap: self.cap.release(); self.cap = None

    def _camera_loop(self):
        if not self.is_running: return
        ret, frame = self.cap.read()
        
        if ret:
            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            is_dark, _ = check_lighting_condition(frame, settings.BRIGHTNESS_THRESHOLD)
            is_blurry, _ = check_blur(frame, settings.BLUR_THRESHOLD)

            # --- MODE REGISTER ---
            if self.mode == "REGISTER":
                current_idx = self.reg_data['current_phase_idx']
                
                if current_idx >= len(self.reg_data['phases']):
                    self._stop_camera()
                    self.lbl_status.configure(text="Sedang menyimpan data wajah...", text_color=COLOR_ACCENT)
                    self.update()
                    try:
                        FaceTrainer().train()
                        self.model_loaded = self._load_model()
                        self.names_map = self._load_names_map()
                        self.show_registration_success(self.reg_data['name'], self.reg_data['nim'])
                    except Exception as e:
                        self.lbl_status.configure(text=f"Gagal Menyimpan: {e}")
                    return

                phase = self.reg_data['phases'][current_idx]
                
                if self.reg_data['is_paused']:
                    elapsed = time.time() - self.reg_data['timer_start']
                    rem = int(self.reg_data['countdown_duration'] - elapsed) + 1
                    
                    overlay = frame.copy()
                    cv2.rectangle(overlay, (0,0), (640, 480), (0,0,0), -1)
                    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
                    
                    txt = str(rem) if rem > 0 else "MULAI!"
                    if rem <= 0: self.reg_data['is_paused'] = False
                    
                    # Instruksi yang lebih jelas
                    pos_text = f"ARAHKAN WAJAH: {phase}"
                    cv2.putText(frame, pos_text, (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255,255,255), 2)
                    cv2.putText(frame, txt, (280, 320), cv2.FONT_HERSHEY_SIMPLEX, 3, (0,255,255), 5)
                else:
                    faces = self.face_cascade.detectMultiScale(gray, 1.2, 5)
                    col = (0, 255, 0)
                    msg = f"Merekam: {phase}"
                    
                    if is_dark: col=(0,0,255); msg="⚠️ GELAP / KURANG CAHAYA"
                    elif is_blurry: col=(0,0,255); msg="⚠️ GAMBAR BURAM"
                    
                    for (x,y,w,h) in faces:
                        cv2.rectangle(frame, (x,y), (x+w,y+h), col, 2)
                        if not is_dark and not is_blurry:
                            self.reg_data['count'] += 1
                            total = (current_idx * 10) + self.reg_data['count']
                            cv2.imwrite(os.path.join(settings.DATA_DIR, f"{self.reg_data['name']}.{self.reg_data['nim']}.{total}.jpg"), gray[y:y+h, x:x+w])
                            
                            if self.reg_data['count'] >= 10:
                                self.reg_data['current_phase_idx'] += 1
                                self.reg_data['count'] = 0
                                self.reg_data['is_paused'] = True
                                self.reg_data['timer_start'] = time.time()

                    cv2.putText(frame, msg, (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, col, 2)
                    cv2.putText(frame, f"Foto: {self.reg_data['count']}/10", (10, 450), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)

                img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                self.cam_placeholder.configure(image=ctk.CTkImage(img, size=(500, 375)))
                self.lbl_status.configure(text=f"Tahap: {phase}")

            # --- MODE VERIFY ---
            elif self.mode == "VERIFY":
                faces = self.face_cascade.detectMultiScale(gray, 1.2, 5)
                detected = False
                
                for (x,y,w,h) in faces:
                    id, dist = self.recognizer.predict(gray[y:y+h, x:x+w])
                    if id == self.verify_target['nim'] and dist < settings.CONFIDENCE_THRESHOLD and not is_blurry and not is_dark:
                        detected = True
                        self.verify_target['counter'] += 1
                    else:
                        self.verify_target['counter'] = 0

                h_img, w_img, _ = frame.shape
                dim = min(h_img, w_img)
                crop = frame[(h_img-dim)//2:(h_img+dim)//2, (w_img-dim)//2:(w_img+dim)//2]
                crop = cv2.resize(crop, (400, 400))
                
                img_pil = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGBA))
                mask = Image.new('L', (400, 400), 0)
                draw = ImageDraw.Draw(mask)
                draw.ellipse((10, 10, 390, 390), fill=255)
                output = Image.new('RGBA', (400, 400), (0,0,0,0))
                output.paste(img_pil, (0,0), mask=mask)

                ring_col = COLOR_ACCENT
                msg_txt = "Memindai wajah..."
                warning_text = ""

                if is_dark:
                    ring_col = COLOR_DANGER
                    msg_txt = "⚠️ WAJAH TIDAK TERLIHAT"
                    warning_text = "GELAP"
                elif is_blurry:
                    ring_col = COLOR_DANGER
                    msg_txt = "⚠️ KAMERA GOYANG"
                    warning_text = "BURAM"
                elif len(faces) == 0:
                    ring_col = COLOR_SUBTEXT
                    msg_txt = "Arahkan wajah ke kamera"
                elif detected and self.verify_target['counter'] > 5:
                    ring_col = COLOR_SUCCESS
                    msg_txt = f"Halo, {self.verify_target['name']}!"
                    if self.verify_target['counter'] > 12:
                        self._stop_camera()
                        self.show_success_popup()
                        return

                draw_ui = ImageDraw.Draw(output)
                draw_ui.ellipse((10, 10, 390, 390), outline=ring_col, width=8)

                if warning_text:
                    try: font_warn = ImageFont.truetype("arial.ttf", 12)
                    except: font_warn = ImageFont.load_default()
                    
                    bbox = draw_ui.textbbox((0, 0), warning_text, font=font_warn)
                    w_text, h_text = bbox[2] - bbox[0], bbox[3] - bbox[1]
                    x_pos, y_pos = (400 - w_text) / 2, (400 - h_text) / 2
                    
                    draw_ui.rectangle([x_pos-5, y_pos-5, x_pos+w_text+5, y_pos+h_text+5], fill="#FF0000")
                    draw_ui.text((x_pos, y_pos), warning_text, fill="white", font=font_warn)

                self.cam_placeholder.configure(image=ctk.CTkImage(output, size=(400, 400)))
                self.lbl_verify_msg.configure(text=msg_txt, text_color=ring_col)

        self.after(20, self._camera_loop)

    def show_success_popup(self):
        """Popup Absensi Berhasil"""
        top = ctk.CTkToplevel(self)
        top.geometry("340x320")
        top.overrideredirect(True)
        top.configure(fg_color=COLOR_CARD)
        
        x = self.winfo_x() + (self.winfo_width()//2) - 170
        y = self.winfo_y() + (self.winfo_height()//2) - 150
        top.geometry(f"+{x}+{y}")

        ctk.CTkFrame(top, height=4, fg_color=COLOR_SUCCESS).pack(fill="x")

        ctk.CTkLabel(top, text="✓", font=("Arial", 80), text_color=COLOR_SUCCESS).pack(pady=(30, 10))
        ctk.CTkLabel(top, text="Absensi Tercatat!", font=FONT_TITLE, text_color="white").pack()
        ctk.CTkLabel(top, text=f"{self.verify_target['name']}", font=FONT_SUBTITLE, text_color=COLOR_ACCENT).pack(pady=5)
        
        time_str = time.strftime("%H:%M:%S")
        ctk.CTkLabel(top, text=f"Waktu Masuk: {time_str}", font=FONT_CAPTION, text_color=COLOR_SUBTEXT).pack(pady=(0, 25))

        def close_popup():
            top.destroy()
            self.verify_input.configure(state="normal")
            self.verify_input.delete(0, 'end')
            self.verify_input.focus()
            self.cam_placeholder.configure(image=None, text="")
            self.lbl_verify_msg.configure(text="Silakan isi NIM lalu klik tombol.", text_color=COLOR_SUBTEXT)

        btn = ctk.CTkButton(top, text="Tutup Halaman", fg_color="#2C2C2E", hover_color=COLOR_DANGER, 
                            height=50, width=200, corner_radius=25, font=("Segoe UI", 16, "bold"), 
                            command=close_popup)
        btn.pack(side="bottom", pady=(0, 30))

        top.bind('<Return>', lambda e: close_popup())
        top.focus_force()

    def on_close(self):
        self._stop_camera()
        self.destroy()

if __name__ == "__main__":
    if not os.path.exists(settings.CASCADE_PATH):
        import setup_model; setup_model.download_haarcascade()
    app = SmartPresenceApp()
    app.mainloop()