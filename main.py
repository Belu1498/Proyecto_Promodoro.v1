# main.py - Pomodoro
import customtkinter as ctk
from PIL import Image
import time, threading, os, json
import sys
import pygame
import pygame.mixer as sound
from PIL import Image


datas = []

for carpeta, subcarpetas, archivos in os.walk('assets'):
    for archivo in archivos:
        ruta_origen = os.path.join(carpeta, archivo)
        ruta_destino = carpeta  # mantiene subcarpetas
        datas.append((ruta_origen, ruta_destino))

# -------------------------
# Configuración y settings
# -------------------------
SETTINGS_FILE = "settings.json"

def load_settings():
    try:
        with open(SETTINGS_FILE, "r") as f:
            return json.load(f)
    except:
        return {
            "work_time": 25,
            "short_break": 5,
            "long_break": 15,
            "alarm_sound": "assets/alarm1.mp3"
        }

def save_settings(settings):
    with open(SETTINGS_FILE, "w") as f:
        json.dump(settings, f, indent=4)

# sonido con pygame (MP3)
try:
    pygame.mixer.init()
    PYGAME_AVAILABLE = True
except Exception:
    PYGAME_AVAILABLE = False

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")


# Función para obtener la ruta correcta de recursos
def recurso_path(ruta_relativa):
    """Devuelve la ruta absoluta correcta para imágenes y sonidos."""
    if hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, ruta_relativa)

# -------------------------
# Aplicación
# -------------------------
class PomodoroApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # -------------------------
        # Ventana
        # -------------------------
        self.title("Cronómetro Pomodoro")
        self.geometry("700x520")
        self.resizable(False, False)
        try:
            img_path = recurso_path("assets/images/fondo.png")
            imagen = Image.open(img_path).convert("RGBA")
            imagen = imagen.resize((720, 520))
            self.fondo_imagen_ctk = ctk.CTkImage(light_image=imagen, size=(720, 520))
            self.fondo_label = ctk.CTkLabel(self, image=self.fondo_imagen_ctk, text="")
            self.fondo_label.place(x=0, y=0)
        except Exception as e:
            print(f"WARNING: no se pudo cargar fondo: {e}")
            # Si falta la imagen de fondo, mostrar un label vacío
            self.fondo_label = ctk.CTkLabel(self, text="", width=720, height=520)
            self.fondo_label.place(x=0, y=0)

        try:
            self.attributes("-alpha", 1.0)
        except:
            pass

                # --- Agregar icono de la aplicación ---
        try:
            # Opción A: archivo .ico (Windows) — recomendado
            self.iconbitmap(recurso_path("assets/images/app.ico"))
        except Exception:
                pass

        print("DEBUG: Ventana creada")

        # -------------------------
        # Estado
        # -------------------------
        self.tiempo_restante = float(25 * 60)
        self.en_curso = False
        self.ultimo_tick = None

        self.progreso_archivo = "progreso.txt"
        self.pomodoros_completados = self.cargar_progreso()

        # -------------------------
        # Cargar sonidos
        # -------------------------
        # Asignar sonidos cargados globalmente (se cargan en la sección final del archivo)
        # fall back a None si no hay pygame o no se pudo cargar
        self.sonido_start = globals().get("sonido_start", None)
        self.sonido_click = globals().get("sonido_click", None)
        self.sonido_study = globals().get("sonido_study", None)
        # Reproducir loop de ambient si existe
        try:
            if self.sonido_study:
                self.sonido_study.play(-1)
        except Exception:
            pass

        # -------------------------
        # Sidebar con timer y botones (botones tamaño mediano)
        # -------------------------
        self.sidebar = ctk.CTkFrame(self, width=180, height=420, corner_radius=8)
        self.sidebar.place(x=20, y=60)

        # Tiempo grande en el área principal (a la derecha del sidebar)
        self.label_tiempo = ctk.CTkLabel(self, text=self.formatear_tiempo(int(self.tiempo_restante)),
                font=("ssee1255", 48, "bold"), text_color="#4f6d7a")
        self.label_tiempo.place(x=240, y=120)

        # Contenedor para botones dentro del sidebar
        btn_padx = 18
        btn_pady = 10
        btn_width = 150
        btn_height = 40  # tamaño mediano

        # Cargar iconos
#        icon_start = ctk.CTkImage(Image.open(recurso_path(("assets/images/start.png")), size=(50, 50)))
#        icon_pause = ctk.CTkImage(Image.open(recurso_path("assets/images/pause.png")), size=(50, 50))
#        icon_restart = ctk.CTkImage(Image.open(recurso_path("assets/images/restart.png")), size=(50, 50))

        # -----------------------------
        # Cargar imágenes
        # -----------------------------


        ruta_start = recurso_path("assets/images/start.png")
        ruta_pause = recurso_path("assets/images/pause.png")
        ruta_restart = recurso_path("assets/images/restart.png")

        # Cargar imágenes con PIL

        try:
            imagen_start = Image.open(ruta_start)
        except Exception as e:
            print(f"WARNING: No se pudo cargar start.png: {e}")
            imagen_start = None
        try:
            imagen_pause = Image.open(ruta_pause)
        except Exception as e:
            print(f"WARNING: No se pudo cargar pause.png: {e}")
            imagen_pause = None
        try:
            imagen_restart = Image.open(ruta_restart)
        except Exception as e:
            print(f"WARNING: No se pudo cargar restart.png: {e}")
            imagen_restart = None

        # Crear CTkImage para los botones (uso seguro: solo si la imagen se cargó)
        icon_start = None
        icon_pause = None
        icon_restart = None

        try:
            if imagen_start:
                img = imagen_start.convert("RGBA").resize((50, 50))
                icon_start = ctk.CTkImage(light_image=img, size=(50, 50))
        except Exception as e:
            print(f"WARNING: Error creando icon_start: {e}")
            icon_start = None

        try:
            if imagen_pause:
                img = imagen_pause.convert("RGBA").resize((50, 50))
                icon_pause = ctk.CTkImage(light_image=img, size=(50, 50))
        except Exception as e:
            print(f"WARNING: Error creando icon_pause: {e}")
            icon_pause = None

        try:
            if imagen_restart:
                img = imagen_restart.convert("RGBA").resize((50, 50))
                icon_restart = ctk.CTkImage(light_image=img, size=(50, 50))
        except Exception as e:
            print(f"WARNING: Error creando icon_restart: {e}")
            icon_restart = None

        # Botones de control

        self.btn_iniciar = ctk.CTkButton(self.sidebar, text="Iniciar",
                image=icon_start,
                command=lambda: self._click_then(self.iniciar),
                width=btn_width, height=btn_height, corner_radius=12)
        self.btn_iniciar.pack(padx=btn_padx, pady=(24, btn_pady))

        self.btn_pausar = ctk.CTkButton(self.sidebar, text="Pausar",
                image=icon_pause,
                command=lambda: self._click_then(self.pausar),
                width=btn_width, height=btn_height, corner_radius=12)
        self.btn_pausar.pack(padx=btn_padx, pady=btn_pady)

        self.btn_reiniciar = ctk.CTkButton(self.sidebar, text="Reiniciar",
                image=icon_restart,
                command=lambda: self._click_then(self.reiniciar),
                width=btn_width, height=btn_height, corner_radius=12)
        self.btn_reiniciar.pack(padx=btn_padx, pady=btn_pady)

        # Spacer flexible para empujar el progreso al fondo del sidebar
        self._sidebar_spacer = ctk.CTkLabel(self.sidebar, text="")
        self._sidebar_spacer.pack(expand=True, fill="both")

        self.label_progreso = ctk.CTkLabel(self.sidebar, text=f"Pomodoros completados: {self.pomodoros_completados}",
                font=("Calibri", 12), text_color="#4f6d7a")
        self.label_progreso.pack(padx=12, pady=16)

        # -------------------------
        # Mutear sonido 
        # -------------------------

        # Estado de mute
        self.sonido_muted = False

        # Botón para mutear/desmutear sonido
        self.btn_mute = ctk.CTkButton(self.sidebar, text="Sonido ON", width=150, height=32, corner_radius=12,
                                    command=self.toggle_mute)
        self.btn_mute.pack(padx=18, pady=(0, 10))

        # -------------------------
        # Timer
        # -------------------------
        self.after(200, self.actualizar_tiempo)

    # -------------------------
    # Métodos
    # -------------------------

    def toggle_mute(self):
        self.sonido_muted = not self.sonido_muted
        if self.sonido_muted:
            self.btn_mute.configure(text="Sonido OFF")
            if PYGAME_AVAILABLE:
                pygame.mixer.pause()
        else:
            self.btn_mute.configure(text="Sonido ON")
            if PYGAME_AVAILABLE:
                pygame.mixer.unpause()

    def _click_then(self, func):
        if PYGAME_AVAILABLE and self.sonido_click and not self.sonido_muted:
            try:
                self.sonido_click.play()
            except:
                pass
        self.after(20, func)

    def cargar_progreso(self):
        if not os.path.exists(self.progreso_archivo):
            return 0
        try:
            with open(self.progreso_archivo, "r", encoding="utf-8") as f:
                return int(f.read().strip() or 0)
        except:
            return 0

    def guardar_progreso(self):
        try:
            with open(self.progreso_archivo, "w", encoding="utf-8") as f:
                f.write(str(self.pomodoros_completados))
        except:
            pass

    def reset_stats(self):
        self.pomodoros_completados = 0
        self.guardar_progreso()
        self.label_progreso.configure(text=f"Pomodoros completados: {self.pomodoros_completados}")

    def formatear_tiempo(self, segundos_int):
        m = segundos_int // 60
        s = segundos_int % 60
        return f"{m:02d}:{s:02d}"

    def iniciar(self):
        if PYGAME_AVAILABLE and self.sonido_start and not self.sonido_muted:
            try:
                self.sonido_start.play()
            except:
                pass
        if not self.en_curso:
            self.en_curso = True
            self.ultimo_tick = time.time()

    def pausar(self):
        if self.en_curso:
            self.en_curso = False

    def reiniciar(self):
        self.en_curso = False
        self.tiempo_restante = float(25 * 60)
        self.label_tiempo.configure(text=self.formatear_tiempo(int(self.tiempo_restante)))

    def actualizar_tiempo(self):
        if self.en_curso:
            ahora = time.time()
            delta = ahora - self.ultimo_tick
            self.ultimo_tick = ahora
            self.tiempo_restante -= delta
            if self.tiempo_restante <= 0.1:
                self.tiempo_restante = 0.0
                self.en_curso = False
                threading.Thread(target=self.reproducir_sonido_termino).start()
                self.pomodoros_completados += 1
                self.label_progreso.configure(text=f"Pomodoros completados: {self.pomodoros_completados}")
                self.guardar_progreso()
        try:
            self.label_tiempo.configure(text=self.formatear_tiempo(int(self.tiempo_restante)))
        except:
            self.label_tiempo.configure(text="00:00")
        self.after(200, self.actualizar_tiempo)

    def reproducir_sonido_termino(self):
        if PYGAME_AVAILABLE and not self.sonido_muted:
            try:
                if self.sonido_start:
                    self.sonido_start.play()
            except:
                pass

    def toggle_theme(self):
        mode = ctk.get_appearance_mode()
        if mode == "light":
            ctk.set_appearance_mode("dark")
            self.btn_theme.configure(text="Tema: Dark")
        else:
            ctk.set_appearance_mode("light")
            self.btn_theme.configure(text="Tema: Light")

    def set_default_times(self):
        self.tiempo_restante = float(25 * 60)
        self.label_tiempo.configure(text=self.formatear_tiempo(int(self.tiempo_restante)))



# -----------------------------
# Cargar sonidos
# -----------------------------
def cargar_sonido(ruta_relativa):
    if not PYGAME_AVAILABLE:
        return None
    try:
        ruta = recurso_path(ruta_relativa)
        if not os.path.exists(ruta):
            print(f"WARNING: sonido no encontrado: {ruta_relativa}")
            return None
        return sound.Sound(ruta)
    except Exception as e:
        print(f"WARNING: error cargando sonido {ruta_relativa}: {e}")
        return None

# Cargar globalmente para reutilizar en la clase sin volver a inicializar varias veces
sonido_start = cargar_sonido("assets/sounds/start.mp3")
sonido_click = cargar_sonido("assets/sounds/click_2.mp3")
sonido_study = cargar_sonido("assets/sounds/study.mp3")

# -------------------------
# Run
# -------------------------
if __name__ == "__main__":
    app = PomodoroApp()
    print("DEBUG: App mainloop iniciada")
    app.mainloop()
