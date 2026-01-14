import json
import os
from tkinter import filedialog, messagebox

class TaskDB:
    def __init__(self):
        self.config_path = "config.json"
        self.file_path = self._get_stored_path()

    def _get_stored_path(self):
        # Se esiste già una configurazione, caricala
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r") as f:
                    return json.load(f).get("db_path")
            except:
                pass
        return None

    def request_new_path(self, initial=False, parent=None):
        if initial:
            # messagebox eredita il parent e appare in primo piano
            messagebox.showinfo("Configurazione Iniziale", "Scegli dove vuoi salvare il file dei tuoi task.\nPuoi anche selezionare una cartella Cloud (OneDrive/Dropbox) per sincronizzarli.",parent=parent)

        
        path = filedialog.asksaveasfilename(
            parent=parent, # <--- Questo è il segreto
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
            initialfile="tasks_data.json",
            title="Seleziona posizione database"
        )
        
        if path:
            self.file_path = path
            with open(self.config_path, "w") as f:
                json.dump({"db_path": path}, f)
            return True
        return False

    def load_tasks(self):
        if self.file_path and os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r") as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_tasks(self, tasks):
        if not self.file_path:
            return
        with open(self.file_path, "w") as f:
            json.dump(tasks, f)