# Pomodoro App para PC

**Versión:** v1

---

## Descripción
Aplicación de escritorio para gestión de tiempo basada en la técnica Pomodoro. Permite configurar intervalos de estudio y descanso, reproducir sonidos de notificación, llevar un registro de pomodoros completados y cambiar entre tema claro y oscuro.

---

## Herramientas utilizadas
- **Python 3.11**
- **Visual Studio Code** (IDE)
- **PyInstaller** (para generar el archivo ejecutable .exe)
- **PIL / Pillow** (para manipulación de imágenes)
- **Pygame** (para reproducir sonidos)
- **CustomTkinter** (para interfaz gráfica moderna y personalizable)
- **Threading y Time** (para control del temporizador y actualización de la interfaz)

---

## Librerías principales
- `customtkinter` → interfaz gráfica moderna con soporte para dark/light mode.
- `PIL.Image` → carga y manipula imágenes para botones e interfaz.
- `pygame.mixer` → reproducción de sonidos de alerta y música de fondo.
- `os`, `sys`, `json` → manejo de archivos, rutas relativas y almacenamiento de configuración.
- `threading` → ejecución de sonidos sin bloquear la interfaz.
- `time` → cálculo de intervalos de tiempo y actualización del temporizador.

---

## Proceso de desarrollo
1. Se creó la ventana principal con CustomTkinter y se diseñó un sidebar con botones.
2. Se configuró un temporizador que se actualiza cada 200 ms y controla los intervalos de trabajo y descanso.
3. Se agregaron sonidos de notificación usando Pygame para alertar cuando termina un Pomodoro.
4. Se implementó un sistema de progreso, que guarda la cantidad de pomodoros completados en un archivo `progreso.txt`.
5. Se configuró soporte de temas claro y oscuro.
6. Se organizaron los assets (imágenes y sonidos) en carpetas dentro de `assets/`.
7. Finalmente se empaquetó la aplicación con PyInstaller para generar un `.exe` ejecutable.

---

## Explicación de algunas líneas de código
- `sys._MEIPASS` → usado para obtener la ruta correcta a los recursos cuando se ejecuta el `.exe` creado por PyInstaller.
- `pygame.mixer.init()` → inicializa el módulo de sonido de Pygame para reproducir archivos mp3.
- `threading.Thread(target=...)` → permite reproducir sonidos sin bloquear el temporizador ni la interfaz.
- `after(200, self.actualizar_tiempo)` → actualiza el tiempo en pantalla cada 200 milisegundos sin detener la GUI.
- `CTkImage(imagen, size=(50,50))` → crea imágenes escaladas para los botones de la interfaz.

---

## Cómo ejecutar la aplicación
1. Clonar el repositorio:
git clone <URL_DEL_REPOSITORIO>

2. Instalar las librerías necesarias:


pip install -r requirements.txt

> *Recomendado*: tener Python 3.11 y pip actualizado.
3. Ejecutar la app directamente con Python:


python main.py

4. Para generar el ejecutable `.exe` (Windows):


pyinstaller --onefile --windowed main.py

- El `.exe` generado se encontrará en la carpeta `dist/`.
- Los assets se incluyen usando el argumento `datas` en el archivo `.spec`.

---

## Contribuciones
Si quieres mejorar esta app, puedes enviar pull requests o reportar issues.  
Se pueden agregar nuevas funcionalidades como sonidos personalizados, notificaciones del sistema, o historial de pomodoros.

---

## Licencia
Este proyecto está bajo licencia MIT.

