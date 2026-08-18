import os
import shutil
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Ruta a tu carpeta de descargas
RUTA_DESCARGAS = os.path.expanduser("~/Downloads")

# Diccionario con las reglas de clasificación
CATEGORIAS = {
    "Documentos": [".pdf", ".docx", ".xlsx", ".pptx", ".txt"],
    "Imagenes": [".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp"],
    "Instaladores": [".exe", ".msi", ".dmg", ".deb"],
    "Comprimidos": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Audio_Video": [".mp3", ".mp4", ".mkv", ".wav"]
}

class ManejadorArchivos(FileSystemEventHandler):
    def on_created(self, event):
        # Ignorar directorios que se creen manualmente
        if event.is_directory:
            return

        ruta_archivo = event.src_path
        
        # Pausa breve para asegurar que el navegador o sistema terminó de escribir el archivo
        time.sleep(1)
        
        self.procesar_archivo(ruta_archivo)

    def procesar_archivo(self, ruta_archivo):
        if not os.path.exists(ruta_archivo):
            return

        nombre_archivo = os.path.basename(ruta_archivo)
        _, extension = os.path.splitext(nombre_archivo)
        extension = extension.lower()

        # Ignorar descargas incompletas de navegadores
        if extension in [".tmp", ".crdownload", ".part"]:
            return

        for categoria, extensiones in CATEGORIAS.items():
            if extension in extensiones:
                carpeta_destino = os.path.join(RUTA_DESCARGAS, categoria)
                os.makedirs(carpeta_destino, exist_ok=True)
                
                # Evitar sobrescribir si ya existe un archivo con el mismo nombre
                destino_final = os.path.join(carpeta_destino, nombre_archivo)
                if os.path.exists(destino_final):
                    base, ext = os.path.splitext(nombre_archivo)
                    nombre_archivo = f"{base}_{int(time.time())}{ext}"
                    destino_final = os.path.join(carpeta_destino, nombre_archivo)

                try:
                    shutil.move(ruta_archivo, destino_final)
                    print(f"[+] Movido automáticamente: {nombre_archivo} -> {categoria}/")
                except Exception as e:
                    print(f"[!] Error al mover {nombre_archivo}: {e}")
                break

if __name__ == "__main__":
    event_handler = ManejadorArchivos()
    observer = Observer()
    observer.schedule(event_handler, RUTA_DESCARGAS, recursive=False)
    
    print(f"Monitoreando la carpeta: {RUTA_DESCARGAS}")
    print("Presiona Ctrl+C para detener el servicio.")
    
    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\nMonitoreo detenido.")
    
    observer.join()