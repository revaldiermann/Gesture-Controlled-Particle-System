import cv2                  # OpenCV: untuk mengambil video dari kamera & menggambar teks/garis
import mediapipe as mp      # MediaPipe: library AI dari Google untuk melacak titik jari tangan
import pygame               # Pygame: untuk membuat jendela aplikasi & menangani input keyboard/mouse
from pygame.locals import * # Konstanta Pygame (seperti DOUBLEBUF, OPENGL, K_ESCAPE)
from OpenGL.GL import *     # PyOpenGL: fungsi inti grafis 3D (warna, titik, rotasi, translasi)
from OpenGL.GLU import *    # OpenGL Utility: untuk mengatur perspektif kamera 3D
import numpy as np          # NumPy: untuk perhitungan matematika cepat & array koordinat ribuan partikel
import math                 # Math: fungsi matematika standar (akar kuadrat, dll)
import threading            # Threading: menjalankan kamera di latar belakang agar grafis 3D tidak lag
import time                 # Time: untuk memberikan jeda waktu (sleep)

# ==============================================================================
# 1. KONFIGURASI & VARIABEL BERSAMA (SHARED STATE)
# ==============================================================================
WIDTH, HEIGHT = 1000, 700   # Ukuran layar jendela OpenGL (lebar x tinggi dalam piksel)
NUM_PARTICLES = 1500        # Jumlah total partikel titik 3D yang akan ditampilkan

# Lock digunakan untuk mengunci data saat dibaca/ditulis oleh 2 thread berbeda
# agar tidak terjadi tabrakan data (race condition).
lock = threading.Lock()

# Kamus (dictionary) untuk berbagi data antara Thread Kamera dan Thread Utama (OpenGL)
shared_data = {
    "mode": 1,              # Mode bentuk partikel (1: Kosmos, 2: Saturnus, 3: Teks, 4: Hati)
    "target_x": 0.0,        # Posisi target X berdasarkan gerakan tangan
    "target_y": 0.0,        # Posisi target Y berdasarkan gerakan tangan
    "target_z": -12.0,      # Jarak kedalaman Z berdasarkan jauh/dekat tangan ke kamera
    "frame": None,          # Menyimpan gambar terbaru dari kamera untuk ditampilkan
    "running": True         # Penanda apakah program masih berjalan atau harus berhenti
}

# ==============================================================================
# 2. GENERASI KOORDINAT TARGET BENTUK 3D (PRE-COMPUTATION)
# Semua bentuk dihitung di awal agar saat aplikasi berjalan, perpindahan bentuk mulus.
# ==============================================================================

# --- MODE 1: KOSMOS / RUANG ANGKASA ACAK ---
# Membuat 1500 titik dengan koordinat (X, Y, Z) acak antara -4.0 sampai 4.0
pos_space = np.random.uniform(-4.0, 4.0, (NUM_PARTICLES, 3))

# --- MODE 2: PLANET SATURNUS (Bola Inti + Cincin) ---
pos_planet = np.zeros((NUM_PARTICLES, 3))
NUM_SPHERE = 700  # 700 partikel pertama dipakai untuk membentuk bola planet

# Membuat koordinat permukaan bola menggunakan rumus koordinat bola (Spherical Coordinates)
for i in range(NUM_SPHERE):
    phi = np.random.uniform(0, 2 * np.pi)       # Sudut horizontal (0 sampai 360 derajat)
    costheta = np.random.uniform(-1, 1)         # Distribusi vertikal merata
    theta = np.arccos(costheta)                 # Sudut vertikal
    r = 1.3                                     # Jari-jari bola planet
    pos_planet[i, 0] = r * np.sin(theta) * np.cos(phi)  # Koordinat X
    pos_planet[i, 1] = r * np.sin(theta) * np.sin(phi)  # Koordinat Y
    pos_planet[i, 2] = r * np.cos(theta)                # Koordinat Z

# Sisa partikel (dari indeks 700 sampai 1500) dipakai untuk membuat cincin datar
for i in range(NUM_SPHERE, NUM_PARTICLES):
    theta = np.random.uniform(0, 2 * np.pi)     # Sudut melingkar cincin
    r = np.random.uniform(1.8, 3.8)             # Jari-jari cincin (antara 1.8 sampai 3.8)
    pos_planet[i, 0] = r * np.cos(theta)        # Koordinat X cincin
    pos_planet[i, 1] = np.random.uniform(-0.05, 0.05)   # Ketebalan Y cincin dibuat sangat tipis
    pos_planet[i, 2] = r * np.sin(theta)        # Koordinat Z cincin

# --- MODE 3: TULISAN 3D "I LOVE YOU" ---
# Trik: Gambar teks di kanvas hitam putih OpenCV, lalu ambil posisi piksel yang berwarna putih!
text_img = np.zeros((200, 800), dtype=np.uint8)
cv2.putText(text_img, "I LOVE YOU", (20, 130), cv2.FONT_HERSHEY_SIMPLEX, 3.5, 255, 12, cv2.LINE_AA)

# Cari semua posisi piksel (y, x) yang bernilai > 0 (piksel huruf)
y_indices, x_indices = np.where(text_img > 0)

# Konversi koordinat piksel layar (200x800) ke koordinat dunia 3D OpenGL (pusat di 0,0)
x_text = (x_indices - 400) / 70.0
y_text = -(y_indices - 100) / 70.0  # Diberi minus karena sumbu Y OpenCV terbalik dengan OpenGL
z_text = np.random.uniform(-0.1, 0.1, len(x_text)) # Beri sedikit ketebalan 3D pada sumbu Z

# Gabungkan X, Y, Z dan pilih secara acak sejumlah NUM_PARTICLES (1500 titik)
text_points = np.stack((x_text, y_text, z_text), axis=-1)
chosen_indices = np.random.choice(len(text_points), NUM_PARTICLES)
pos_text = text_points[chosen_indices]

# --- MODE 4: BENTUK HATI / LOVE 3D ---
pos_heart = np.zeros((NUM_PARTICLES, 3))
for i in range(NUM_PARTICLES):
    t = np.random.uniform(-np.pi, np.pi)
    p = np.random.uniform(-np.pi, np.pi)
    
    # Rumus matematika parametrik klasik untuk menggambar kurva hati (Heart Curve)
    x = 2.0 * (np.sin(t) ** 3)
    y = 2.0 * np.cos(t) - 0.7 * np.cos(2*t) - 0.3 * np.cos(3*t) - 0.1 * np.cos(4*t)
    z = np.sin(p) * 0.4  # Memberikan efek menggembung (volume 3D) pada hati
    
    pos_heart[i, 0] = x * 0.85
    pos_heart[i, 1] = (y * 0.85) + 0.5  # Geser sedikit ke atas agar pas di tengah layar
    pos_heart[i, 2] = z

# current_pos menyimpan posisi aktual partikel saat ini (akan terus bergerak menuju target_pos)
current_pos = np.copy(pos_space)
target_pos = np.copy(pos_space)


# ==============================================================================
# 3. FUNGSI LOGIKA DETEKSI GESTUR JARI
# ==============================================================================
def hitung_mode_gestur(hand_landmarks):
    """
    Menentukan mode berdasarkan jari yang berdiri/terbuka.
    Catatan: Di koordinat kamera, nilai Y semakin kecil jika posisi semakin ke atas.
    """
    tips = [8, 12, 16, 20]  # Indeks titik ujung jari: [Telunjuk, Tengah, Manis, Kelingking]
    pips = [6, 10, 14, 18]  # Indeks titik sendi tengah masing-masing jari
    
    # Cek apakah ujung jari berada di atas sendi tengahnya (True = jari berdiri, False = terlipat)
    jari_berdiri = [hand_landmarks.landmark[t].y < hand_landmarks.landmark[p].y for t, p in zip(tips, pips)]
    
    # 1. Semua jari terlipat (mengepal) -> Mode 4 (Hati)
    if sum(jari_berdiri) == 0: 
        return 4  
    # 2. Hanya jari telunjuk yang berdiri -> Mode 2 (Saturnus)
    if jari_berdiri[0] and not any(jari_berdiri[1:]):
        return 2  
    # 3. Telunjuk dan jari tengah berdiri (pose Peace/V) -> Mode 3 (Teks I LOVE YOU)
    if jari_berdiri[0] and jari_berdiri[1] and not jari_berdiri[2] and not jari_berdiri[3]:
        return 3  
    
    # 4. Selain gestur di atas (misal tangan terbuka lebar) -> Mode 1 (Kosmos)
    return 1  


# ==============================================================================
# 4. THREAD BACKGROUND: PROSES KAMERA & AI MEDIAPIPE
# Dijalankan terpisah agar deteksi AI tidak memperlambat FPS animasi 3D.
# ==============================================================================
def camera_thread_func():
    cap = cv2.VideoCapture(0)  # Buka kamera utama (indeks 0)
    cv2.waitKey(500)           # Trik khusus macOS: pancing izin akses kamera
    
    # Perkecil resolusi tangkapan kamera agar pemrosesan AI lebih ringan & cepat
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 480)   
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 360)
    
    # Inisialisasi model deteksi tangan MediaPipe
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        max_num_hands=1,               # Cukup deteksi 1 tangan saja
        min_detection_confidence=0.5,  # Tingkat keyakinan minimal deteksi awal
        min_tracking_confidence=0.5    # Tingkat keyakinan pelacakan antar-frame
    )

    while shared_data["running"]:
        ret, frame = cap.read()
        if not ret:
            time.sleep(0.01)
            continue

        frame = cv2.flip(frame, 1)  # Balik gambar secara horizontal (efek cermin)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) # MediaPipe butuh format warna RGB
        results = hands.process(rgb_frame) # Proses deteksi tangan dengan AI

        # Nilai default jika tidak ada tangan yang terdeteksi
        local_mode = 1
        local_x, local_y, local_z = 0.0, 0.0, -12.0

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Gambar kerangka titik & garis tangan pada layar monitor kamera
                mp.solutions.drawing_utils.draw_landmarks(
                    frame, hand_landmarks, mp_hands.HAND_CONNECTIONS
                )
                
                # Tentukan mode berdasarkan pose jari
                local_mode = hitung_mode_gestur(hand_landmarks)
                
                # Ambil titik pergelangan tangan (landmark 0) untuk menggerakkan objek (X, Y)
                wrist = hand_landmarks.landmark[0]
                local_x = (wrist.x - 0.5) * 10.0   # Konversi rentang [0..1] ke [-5..5]
                local_y = -(wrist.y - 0.5) * 7.0   # Konversi rentang [0..1] ke [3.5..-3.5]
                
                # Hitung jarak antara pergelangan (0) dan pangkal kelingking (17)
                # Semakin dekat tangan ke kamera, jarak ini makin besar -> objek makin maju (Z)
                pinky_mcp = hand_landmarks.landmark[17]
                distance = math.sqrt((wrist.x - pinky_mcp.x)**2 + (wrist.y - pinky_mcp.y)**2)
                local_z = -10.0 - (1.0 / (distance + 0.01)) * 0.2

        # Simpan hasil deteksi ke shared_data secara aman menggunakan lock
        with lock:
            shared_data["mode"] = local_mode
            shared_data["target_x"] = local_x
            shared_data["target_y"] = local_y
            shared_data["target_z"] = local_z
            shared_data["frame"] = frame.copy()

    # Bersihkan resource saat program selesai
    hands.close()
    cap.release()


# Mulai jalankan thread kamera di latar belakang
camera_thread = threading.Thread(target=camera_thread_func, daemon=True)
camera_thread.start()

# Jeda 1 detik agar kamera siap sebelum Pygame membuka jendela GUI utama
time.sleep(1.0)


# ==============================================================================
# 5. MAIN THREAD: RENDERING GRAFIS 3D OPENGL
# ==============================================================================
pygame.init()
pygame.display.set_mode((WIDTH, HEIGHT), DOUBLEBUF | OPENGL) # Aktifkan mode 3D OpenGL
pygame.display.set_caption("Space Gesture Controller - Mac Optimized")

# Pengaturan kamera/lensa 3D OpenGL
glMatrixMode(GL_PROJECTION)
glLoadIdentity()
gluPerspective(45, (WIDTH / HEIGHT), 0.1, 50.0) # Sudut pandang 45 derajat, jarak pandang 0.1 s/d 50
glMatrixMode(GL_MODELVIEW)
glEnable(GL_DEPTH_TEST) # Aktifkan pengujian kedalaman agar objek depan menutupi objek belakang

clock = pygame.time.Clock()
rotation_angle = 0.0
hand_x, hand_y, hand_z = 0.0, 0.0, -12.0

# Loop Utama Animasi (berjalan terus hingga pengguna menekan ESC, Q, atau menutup jendela)
while shared_data["running"]:
    # Tangani input keyboard & tombol tutup jendela Pygame
    pygame.event.pump()
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
            shared_data["running"] = False

    # Ambil data terbaru dari thread kamera secara aman
    with lock:
        current_mode = shared_data["mode"]
        target_hand_x = shared_data["target_x"]
        target_hand_y = shared_data["target_y"]
        target_hand_z = shared_data["target_z"]
        frame = shared_data["frame"]

    # Tampilkan jendela kecil monitor kamera beserta tulisan mode yang sedang aktif
    if frame is not None:
        mode_labels = {
            1: "ROTASI KOSMOS (Terbuka)", 
            2: "SATURNUS 3D (Satu Jari)", 
            3: "TEKS I LOVE YOU (Peace)", 
            4: "BENTUK HATI / LOVE (Kepal)"
        }
        cv2.putText(frame, f"MODE: {mode_labels[current_mode]}", (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        cv2.imshow("Hand Sensor Monitor", frame)
        
        # Jika menekan tombol 'q' di jendela kamera, hentikan program
        if cv2.waitKey(1) & 0xFF == ord('q'):
            shared_data["running"] = False

    # Bersihkan layar OpenGL menjadi hitam pekat sebelum menggambar frame baru
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    # --- EFEK INTERPOLASI HALUS (LERP / SMOOTHING) ---
    # Menggerakkan posisi objek secara bertahap (25% per frame) menuju posisi tangan
    # agar gerakan terlihat mulus dan tidak patah-patah.
    hand_x += (target_hand_x - hand_x) * 0.25
    hand_y += (target_hand_y - hand_y) * 0.25
    hand_z += (target_hand_z - hand_z) * 0.25

    # Pilih target bentuk partikel & kecepatan putaran berdasarkan mode gestur
    if current_mode == 1:
        target_pos = pos_space
        rotation_angle += 0.5   # Putar perlahan
    elif current_mode == 2:
        target_pos = pos_planet
        rotation_angle += 2.0   # Putar lebih cepat
    elif current_mode == 3:
        target_pos = pos_text
        rotation_angle = 0.0    # Teks tidak diputar agar tetap terbaca jelas
    elif current_mode == 4:
        target_pos = pos_heart
        rotation_angle += 1.5   # Putar sedang

    # Animasi Morphing: Setiap partikel bergeser 15% menuju bentuk targetnya pada setiap frame
    current_pos += (target_pos - current_pos) * 0.15

    # Terapkan posisi dan kemiringan objek 3D di ruang OpenGL
    if current_mode in [2, 3, 4]:
        glTranslatef(hand_x, hand_y, hand_z) # Ikuti posisi tangan
        if current_mode == 2:
            glRotatef(25, 1.0, 0.0, 0.5)     # Miringkan Saturnus 25 derajat agar cincinnya terlihat
    else:
        glTranslatef(0.0, 0.0, -12.0)        # Mode kosmos diam di tengah layar
    
    # Putar objek pada sumbu vertikal (sumbu Y)
    glRotatef(rotation_angle, 0.0, 1.0, 0.0)

    # Aktifkan transparansi warna partikel (Alpha Blending) & atur ukuran titik
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glPointSize(4.5)  
    
    # --- GAMBAR SEMUA PARTIKEL ---
    glBegin(GL_POINTS)
    for i in range(NUM_PARTICLES):
        # Atur warna (Red, Green, Blue, Alpha/Transparansi) sesuai mode
        if current_mode == 3:
            glColor4f(0.0, 0.8, 1.0, 0.9)   # Biru Cyan terang untuk teks
        elif current_mode == 4:
            glColor4f(1.0, 0.1, 0.4, 0.95)  # Merah muda / Pink untuk hati
        elif current_mode == 2 and i >= NUM_SPHERE:
            glColor4f(1.0, 0.7, 0.3, 0.6)   # Kuning keemasan transparan untuk cincin Saturnus
        elif current_mode == 2 and i < NUM_SPHERE:
            glColor4f(1.0, 0.5, 0.0, 0.85)  # Oranye untuk bola inti Saturnus
        else:
            glColor4f(0.1, 0.5, 1.0, 0.8)   # Biru angkasa untuk mode Kosmos
            
        # Gambar titik pada koordinat (X, Y, Z) saat ini
        glVertex3f(current_pos[i, 0], current_pos[i, 1], current_pos[i, 2])
    glEnd()

    # Tampilkan hasil gambar ke layar dan batasi kecepatan maksimal di 60 FPS
    pygame.display.flip()
    clock.tick(60)

# Tutup semua jendela saat loop berhenti
cv2.destroyAllWindows()
pygame.quit()
