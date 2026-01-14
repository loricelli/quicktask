import customtkinter as ctk
from datetime import datetime
from database import TaskDB
from tray_manager import TrayManager
from tkinter import messagebox
import sys
from startup import SingleInstance

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class TodoApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- FASE 1: Configurazione Percorso ---
        self.attributes("-alpha", 0.0)
        self.attributes("-topmost", True)
        self.db = TaskDB()
        
        if not self.db.file_path:
            if not self.db.request_new_path(initial=True, parent=self):
                self.destroy()
                return

        self.attributes("-alpha", 1.0)
        self.attributes("-topmost", False)

        # --- FASE 2: Inizializzazione ---
        self.title("Quick Task")
        self.geometry("620x750")
        
        self.tray = TrayManager(self)
        self.tasks = self.db.load_tasks()
        
        self.editing_task_id = None
        self.widgets_map = {} 
        self.day_sections = {}
        self.prio_colors = {"Bassa": "#27ae60", "Media": "#f39c12", "Alta": "#c0392b"}
        self.prio_list = ["Bassa", "Media", "Alta"]

        self.setup_ui()
        self.protocol("WM_DELETE_WINDOW", self.minimize_to_tray)
        self.tray.setup_tray()
        
        if self.tasks:
            for t in sorted(self.tasks, key=lambda x: x.get('full_date', '')):
                self.render_task_incremental(t)
            for d in set(t['date'] for t in self.tasks):
                self.check_auto_collapse(d)
            
        self.after(200, lambda: self.task_entry.focus_set())
        self.lift()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.header_frame = ctk.CTkFrame(self, corner_radius=15)
        self.header_frame.grid(row=1, column=0, padx=20, pady=20, sticky="ew")
        self.header_frame.grid_columnconfigure(0, weight=1)

        self.task_entry = ctk.CTkEntry(self.header_frame, placeholder_text="A cosa stai pensando?", height=45)
        self.task_entry.grid(row=0, column=0, padx=(15, 5), pady=15, sticky="ew")
        
        self.prio_combo = ctk.CTkComboBox(self.header_frame, values=self.prio_list, width=100, height=45)
        self.prio_combo.set("Media")
        self.prio_combo.grid(row=0, column=1, padx=5, pady=15)

        self.theme_switch = ctk.CTkSwitch(self.header_frame, text="Dark", command=self.toggle_theme)
        self.theme_switch.select() 
        self.theme_switch.grid(row=0, column=2, padx=(5, 15), pady=15)

        self.task_entry.bind('<Return>', lambda e: self.handle_enter())

        self.scrollable_frame = ctk.CTkScrollableFrame(self)
        self.scrollable_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.scrollable_frame.columnconfigure(0, weight=1)

    def toggle_theme(self):
        mode = "Dark" if self.theme_switch.get() == 1 else "Light"
        ctk.set_appearance_mode(mode)
        self.theme_switch.configure(text=mode)

    def render_task_incremental(self, task, top=False):
        date_str = task['date']
        if date_str not in self.day_sections:
            self.create_day_section(date_str, top)

        parent = self.day_sections[date_str]["list_frame"]
        row = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=8)
        row.pack(fill="x", side="bottom" if task['completed'] else "top", padx=5, pady=2)

        cb = ctk.CTkCheckBox(row, text="", width=24, command=lambda tid=task['id']: self.toggle_done_incremental(tid))
        if task['completed']: cb.select()
        cb.pack(side="left", padx=5)

        t_label = ctk.CTkLabel(row, text=task['text'], cursor="hand2")
        t_label.pack(side="left", fill="x", expand=True, anchor="w")
        t_label.bind("<Button-1>", lambda e, tid=task['id']: self.start_edit_incremental(tid))

        # --- RIPRISTINATO: Click diretto sul badge ---
        p_badge = ctk.CTkLabel(row, text=task['priority'].upper(), font=("Segoe UI", 8, "bold"), 
                               text_color="white", corner_radius=4, cursor="hand2")
        p_badge.pack(side="left", padx=10)
        p_badge.bind("<Button-1>", lambda e, tid=task['id']: self.cycle_priority(tid))

        ctk.CTkLabel(row, text=task['time'], font=("Segoe UI", 10), text_color="gray").pack(side="left", padx=5)
        
        ctk.CTkButton(row, text="✕", width=24, height=24, corner_radius=12, fg_color="transparent", 
                      text_color=("grey60", "grey40"), hover_color="#e74c3c", font=("Arial", 11, "bold"),
                      command=lambda tid=task['id']: self.delete_task_incremental(tid)).pack(side="right", padx=5)

        self.widgets_map[task['id']] = {"row": row, "label": t_label, "prio": p_badge, "cb": cb}
        self.apply_style(task['id'])

    def cycle_priority(self, tid):
        task = next((t for t in self.tasks if t['id'] == tid), None)
        if not task: return
        
        # Cicla la priorità
        current_idx = self.prio_list.index(task['priority'])
        next_idx = (current_idx + 1) % len(self.prio_list)
        task['priority'] = self.prio_list[next_idx]
        
        # Aggiorna UI del badge
        self.widgets_map[tid]["prio"].configure(text=task['priority'].upper())
        self.apply_style(tid)
        self.db.save_tasks(self.tasks)

    def create_day_section(self, date_str, top):
        day_container = ctk.CTkFrame(self.scrollable_frame, fg_color="transparent")
        day_container.pack(fill="x", pady=5, side="top" if top else "bottom")
        
        h_frame = ctk.CTkFrame(day_container, fg_color=("grey85", "grey25"), corner_radius=8, cursor="hand2")
        h_frame.pack(fill="x", pady=5)
        h_frame.bind("<Button-1>", lambda e: self.toggle_day_visibility(date_str))
        
        arrow_lbl = ctk.CTkLabel(h_frame, text="▼", font=("Arial", 12))
        arrow_lbl.pack(side="left", padx=(10, 0))
        
        title_lbl = ctk.CTkLabel(h_frame, text=date_str, font=("Segoe UI", 11, "bold"))
        title_lbl.pack(side="left", padx=10)

        ctk.CTkButton(h_frame, text="✕", width=24, height=24, corner_radius=12, fg_color="transparent", 
                      text_color="#c0392b", font=("Arial", 11, "bold"),
                      command=lambda d=date_str: self.delete_day_with_confirmation(d)).pack(side="right", padx=5)
        
        list_frame = ctk.CTkFrame(day_container, fg_color="transparent")
        list_frame.pack(fill="x")
        
        self.day_sections[date_str] = {
            "container": day_container, "list_frame": list_frame, 
            "is_open": True, "arrow": arrow_lbl, "title": title_lbl
        }

    def toggle_day_visibility(self, date_str):
        sec = self.day_sections.get(date_str)
        if not sec: return
        if sec["is_open"]:
            sec["list_frame"].pack_forget()
            sec["arrow"].configure(text="▶")
        else:
            sec["list_frame"].pack(fill="x")
            sec["arrow"].configure(text="▼")
        sec["is_open"] = not sec["is_open"]

    def toggle_done_incremental(self, tid):
        task = next((t for t in self.tasks if t['id'] == tid), None)
        if not task: return
        task['completed'] = not task['completed']
        self.widgets_map[tid]["row"].pack_forget()
        self.widgets_map[tid]["row"].pack(fill="x", side="bottom" if task['completed'] else "top", padx=5, pady=2)
        self.apply_style(tid)
        self.db.save_tasks(self.tasks)
        self.check_auto_collapse(task['date'])

    def apply_style(self, tid):
        task = next((t for t in self.tasks if t['id'] == tid), None)
        if not task: return
        w = self.widgets_map[tid]
        if task['completed']:
            w["label"].configure(font=("Segoe UI", 13, "overstrike"), text_color="gray")
            w["prio"].configure(fg_color="gray")
        else:
            w["label"].configure(font=("Segoe UI", 13), text_color=("black", "white"))
            w["prio"].configure(fg_color=self.prio_colors.get(task['priority'], "gray"))

    def check_auto_collapse(self, date_str):
        day_tasks = [t for t in self.tasks if t['date'] == date_str]
        sec = self.day_sections.get(date_str)
        if not day_tasks or not sec: return
        all_done = all(t['completed'] for t in day_tasks)
        if all_done:
            if sec["is_open"]: self.toggle_day_visibility(date_str)
            sec["title"].configure(text_color="gray")
        else:
            if not sec["is_open"]: self.toggle_day_visibility(date_str)
            sec["title"].configure(text_color=("black", "white"))

    def delete_task_incremental(self, tid):
        task = next((t for t in self.tasks if t['id'] == tid), None)
        if not task: return
        date_str = task['date']
        self.widgets_map[tid]["row"].destroy()
        del self.widgets_map[tid]
        self.tasks = [t for t in self.tasks if t['id'] != tid]
        self.db.save_tasks(self.tasks)
        self.check_auto_collapse(date_str)

    def delete_day_with_confirmation(self, date_str):
        if messagebox.askyesno("Conferma", f"Eliminare tutti i task del {date_str}?"):
            if date_str in self.day_sections:
                self.day_sections[date_str]["container"].destroy()
                del self.day_sections[date_str]
            self.tasks = [t for t in self.tasks if t.get('date') != date_str]
            self.db.save_tasks(self.tasks)

    def handle_enter(self):
        if self.editing_task_id: self.save_edit()
        else: self.add_task()

    def add_task(self):
        text = self.task_entry.get().strip()
        if not text: return
        now = datetime.now()
        date_str = now.strftime("%d/%m")
        task_data = {
            "id": str(now.timestamp()), "text": text, "priority": self.prio_combo.get(),
            "time": now.strftime("%H:%M"), "date": date_str,
            "full_date": now.strftime("%Y-%m-%d"), "completed": False
        }
        self.tasks.insert(0, task_data)
        self.db.save_tasks(self.tasks)
        self.render_task_incremental(task_data, top=True)
        self.task_entry.delete(0, 'end')
        self.check_auto_collapse(date_str)

    def start_edit_incremental(self, tid):
        task = next((t for t in self.tasks if t['id'] == tid), None)
        if not task: return
        self.editing_task_id = tid
        self.task_entry.delete(0, 'end')
        self.task_entry.insert(0, task['text'])
        self.prio_combo.set(task['priority'])


        self.header_frame.configure(border_width=2, border_color="#3498db")
        self.task_entry.focus_set()

        self.task_entry.bind('<Escape>', lambda e: self.cancel_edit())

    def save_edit(self):
        task = next((t for t in self.tasks if t['id'] == self.editing_task_id), None)
        if not task: return
        task['text'] = self.task_entry.get().strip()
        task['priority'] = self.prio_combo.get()
        
        self.widgets_map[self.editing_task_id]["label"].configure(text=task['text'])
        self.widgets_map[self.editing_task_id]["prio"].configure(text=task['priority'].upper())
        
        self.apply_style(self.editing_task_id)
        self.cancel_edit()
        self.db.save_tasks(self.tasks)


    def cancel_edit(self):
        self.editing_task_id = None
        self.header_frame.configure(border_width=0)
        self.task_entry.delete(0, 'end')
        
        # Rimuove il bind dell'Esc per evitare conflitti quando non stai editando
        self.task_entry.unbind('<Escape>')
        
        # Riporta il focus sulla entry per un nuovo inserimento pulito
        self.task_entry.focus_set()

    def minimize_to_tray(self): 
        self.withdraw()

    def show_window(self):
        """Riporta la finestra in primo piano, anche se era minimizzata."""
        self.deiconify()      # La rende visibile
        self.focus_force()    # Prende il focus
        self.lift()           # La porta sopra le altre finestre
        self.attributes("-topmost", True)
        self.after(200, lambda: self.attributes("-topmost", False)) # Torna normale dopo un attimo

    def exit_app(self):
        try:
            if self.tray:
                self.tray.stop()
            
            self.destroy()
            
            # os._exit(0) è un comando "atomico": uccide il processo all'istante
            # Evita che thread residui di CustomTkinter o Pystray tengano vivo l'EXE
            import os
            os._exit(0) 
        except:
            import os
            os._exit(1)


    def exit_app(self):
        """Chiude l'app in modo pulito evitando conflitti di rendering."""
        try:
            # 1. Ferma subito l'icona tray per evitare input doppi
            if self.tray:
                self.tray.stop()

            # 2. Nascondi la finestra immediatamente
            self.withdraw()
            
            # 3. Importante: usa after per ritardare la distruzione effettiva.
            # Questo permette a eventuali callback di disegno pendenti di fallire 
            # 'silenziosamente' o completarsi prima che la memoria venga svuotata.
            self.after(100, self.safe_destroy)
            
        except Exception as e:
            # Fallback estremo se qualcosa va storto
            import os
            os._exit(0)

    def safe_destroy(self):
        """Distrugge i widget e arresta il loop principale."""
        try:
            self.quit()
            self.destroy()
        finally:
            # Forza la chiusura del processo a livello OS per l'EXE
            import os
            os._exit(0)


if __name__ == "__main__":
    # 1. Crea l'oggetto per il controllo istanza
    checker = SingleInstance()
    
    # 2. Controlla se l'app è già aperta
    # Se check() restituisce False, chiudiamo tutto subito
    if not checker.check():
        sys.exit(0)

    # 3. Se arriviamo qui, siamo l'unica istanza
    app = TodoApp()
    
    # 4. Registriamo l'app nell'istanza SingleInstance 
    # così il thread può chiamare app.show_window()
    checker.register_app(app)
    
    app.mainloop()