# 🚀 Quick Task - Zero Lag

Una To-Do List scattante, minimalista e ottimizzata per Windows, sviluppata in Python con **CustomTkinter**. L'app è progettata per gestire centinaia di task senza rallentamenti grazie alla manipolazione incrementale dell'interfaccia.

<img src="screenshot/app.png" width="400" alt="Home">


## ✨ Caratteristiche principali

* **Zero Lag UI:** Aggiunta ed eliminazione dei task istantanea senza ricaricare l'intera lista.
* **Accordion Intelligente:** I task sono raggruppati per data. I gruppi si chiudono automaticamente quando completi tutti i task del giorno.
* **System Tray Integration:** Cliccando sulla "X", l'app si minimizza nell'area di notifica (vicino all'orologio) per restare sempre pronta all'uso.
* **Modalità Scura/Chiara:** Supporto nativo per il tema di sistema.
* **Database Locale:** Salvataggio automatico in un file JSON nella cartella Documenti.

## 📁 Struttura del Progetto

* `main.py`: Il cuore dell'applicazione e dell'interfaccia grafica.
* `database.py`: Gestione del caricamento/salvataggio dati.
* `tray_manager.py`: Gestione dell'icona nella barra di sistema e minimizzazione.
* `startup.py`: Gestione avvio startup di istanze multiple.
* `requirements.txt`: Elenco delle dipendenze necessarie.
* `icona.ico`: L'icona dell'applicazione (necessaria per l'EXE).

---

## 🛠 Installazione ed Esecuzione in locale

Assicurati di avere **Python 3.10+** installato sul tuo sistema.

1.  **Clona o scarica** questa cartella sul tuo PC.
2.  Apri il terminale nella cartella del progetto e installa le dipendenze:
    ```bash
    pip install -r requirements.txt
    ```
3.  Esegui l'applicazione:
    ```bash
    python main.py
    ```

---

## 📦 Come creare l'eseguibile (.EXE)

Per generare un singolo file eseguibile che non richieda l'installazione di Python, usiamo `PyInstaller`.

1.  Assicurati di avere `icona.ico` nella cartella principale.
2.  Lancia il seguente comando nel terminale:
    ```bash
    pyinstaller --noconsole --onefile --icon=icona.ico --add-data "icona.ico;." -n QuickTask --collect-all customtkinter --hidden-import pystray main.py
    ```
3.  A fine processo, troverai il file `main.exe` (che puoi rinominare in `QuickTask.exe`) dentro la cartella **`dist/`**.

> **Nota:** Se ricevi errori relativi al pacchetto `typing`, disinstallalo con `pip uninstall typing -y` e riprova.

---

## 🖱 Comandi Rapidi nell'App

* **INVIO:** Aggiunge un nuovo task o salva la modifica in corso.
* **ESC:** Annulla la modifica di un task.
* **Click sulla Data:** Apre/Chiude (Collapse) manualmente il gruppo del giorno.
* **Click sul Testo:** Entra in modalità modifica per quel task.
* **Tasto Destro sull'icona Tray:** Permette di uscire definitivamente dall'app.

---

## 📝 TODO (Sviluppi Futuri)

* [ ] **Modifica cartella task**: Possibilità di cambiare la cartella in cui sono i task
* [ ] **Ricerca Rapida:** Aggiungere una barra per filtrare i task esistenti.
* [ ] **Notifiche:** Reminder desktop per i task ad alta priorità.
* [ ] **Auto-Start:** Opzione per avviare l'app all'accensione di Windows.
* [ ] **Backup Automatico:** Creazione di una copia di sicurezza ogni 24 ore.
  