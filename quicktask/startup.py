import socket
import threading
import sys
import os

class SingleInstance:
    def __init__(self, port=65432):
        self.port = port
        self.lock_socket = None
        self.app_instance = None

    def check(self, app_to_wake=None):
        self.app_instance = app_to_wake
        try:
            # Tenta di occupare la porta
            self.lock_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.lock_socket.bind(('127.0.0.1', self.port))
            self.lock_socket.listen(1)
            
            # Avvia il thread di ascolto
            threading.Thread(target=self._listen, daemon=True).start()
            return True # Sei la prima e unica istanza
            
        except socket.error:
            # Porta occupata: l'app è già aperta. Invia il segnale di risveglio.
            try:
                wake_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                wake_socket.connect(('127.0.0.1', self.port))
                wake_socket.close()
            except:
                pass
            return False

    def _listen(self):
        while True:
            try:
                conn, _ = self.lock_socket.accept()
                if self.app_instance:
                    # Chiamiamo il metodo show_window dell'app principale
                    self.app_instance.show_window()
                conn.close()
            except:
                break

    def register_app(self, app):
        """Collega l'oggetto app della UI al sistema di controllo."""
        self.app_instance = app