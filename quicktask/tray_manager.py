import pystray
from pystray import MenuItem as item
from PIL import Image
import threading
import os
import sys

class TrayManager:
    def __init__(self, app):
        self.app = app
        self.icon = None

    def resource_path(self, relative_path):
        """ Gestisce il percorso delle risorse per PyInstaller (EXE) e sviluppo (.py) """
        try:
            # PyInstaller crea una cartella temporanea e memorizza il percorso in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)

    def setup_tray(self):
        try:
            # Usa resource_path per trovare l'icona ovunque sia l'app
            icon_path = self.resource_path("icona.ico")
            
            if not os.path.exists(icon_path):
                # Fallback: crea un'icona colorata se il file manca (per debug)
                img = Image.new('RGB', (64, 64), color=(30, 144, 255))
            else:
                img = Image.open(icon_path)

            menu = (
                item('Apri', self.app.show_window, default=True),
                item('Esci', self.app.exit_app)
            )
            
            self.icon = pystray.Icon("QuickTask", img, "Quick Task", menu)
            
            # Avvio in thread separato
            threading.Thread(target=self.icon.run, daemon=True).start()
            
        except Exception as e:
            # Se sei senza console, questo errore lo vedrai solo se lo scrivi su un file log
            print(f"Errore caricamento icona tray: {e}")

    def stop(self):
        if self.icon:
            self.icon.stop()