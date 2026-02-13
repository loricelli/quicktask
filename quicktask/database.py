import os
import json
from tkinter import filedialog, messagebox

class TaskDB:
    def __init__(self):
        # 1. Definiamo la cartella in AppData/Roaming/QuickTask
        # Questo garantisce che non ci siano errori di permessi (PermissionError)
        self.app_data_dir = os.path.join(os.environ['APPDATA'], 'QuickTask')
        
        # 2. Creiamo la cartella se non esiste
        if not os.path.exists(self.app_data_dir):
            try:
                os.makedirs(self.app_data_dir)
            except Exception as e:
                # Fallback estremo: se non può scrivere in AppData, usa la cartella locale
                self.app_data_dir = os.path.abspath(".")
                
        self.config_path = os.path.join(self.app_data_dir, 'config.json')
        self.file_path = self.load_config()

    def load_config(self):
        """Carica il percorso del database dal file di configurazione."""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    path = data.get('db_path')
                    # Verifica che il file del database esista ancora davvero
                    if path and os.path.exists(path):
                        return path
            except Exception:
                return None
        return None

    def request_new_path(self, initial=False, parent=None):
        """Chiede all'utente dove salvare il database dei task."""
        if initial:
            messagebox.showinfo(
                "Configurazione Iniziale", 
                "Benvenuto! Seleziona dove vuoi salvare il file dei tuoi task (es. Documenti).",
                parent=parent
            )
        
        # Suggeriamo un nome file predefinito
        path = filedialog.asksaveasfilename(
            parent=parent,
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
            initialfile="tasks_data.json",
            title="Seleziona posizione database"
        )
        
        if path:
            try:
                self.file_path = path
                # Salviamo il percorso scelto nel file config (in AppData)
                with open(self.config_path, 'w', encoding='utf-8') as f:
                    json.dump({"db_path": path}, f, indent=4)
                
                # Se il file non esiste ancora, creiamolo vuoto
                if not os.path.exists(path):
                    with open(path, 'w', encoding='utf-8') as f:
                        json.dump([], f)
                        
                return True
            except Exception as e:
                messagebox.showerror("Errore", f"Impossibile salvare la configurazione: {e}", parent=parent)
                return False
        return False

    def load_tasks(self):
        """Carica i task dal file JSON."""
        if self.file_path and os.path.exists(self.file_path):
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def save_tasks(self, tasks):
        """Salva i task nel file JSON."""
        if self.file_path:
            try:
                with open(self.file_path, 'w', encoding='utf-8') as f:
                    json.dump(tasks, f, indent=4)
            except Exception as e:
                print(f"Errore durante il salvataggio: {e}")