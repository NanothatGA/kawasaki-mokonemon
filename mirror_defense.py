import socket
import threading
import logging
from datetime import datetime

# Configuration de la journalisation des incidents
logging.basicConfig(
    filename="karate_mirror_audit.log",
    level=logging.INFO,
    format="%(asctime)s - [ALERTE MIROIR] - %(message)s"
)

SIGNATURES_SUSPECTES = [
    b"<script>",
    b"UNION SELECT",
    b"../",
    b"eval(",
    b"/etc/passwd"
]

class EffetMiroirKarate:
    def __init__(self, host: str = "127.0.0.1", port: int = 8888):
        self.host = host
        self.port = port
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    def analyser_et_refleter(self, client_socket: socket.socket, addr: tuple):
        ip_source, port_source = addr
        try:
            donnees = client_socket.recv(4096)
            if not donnees:
                return

            # Vérification de signatures offensives
            est_malveillant = any(sig in donnees for sig in SIGNATURES_SUSPECTES)

            if est_malveillant:
                logging.info(f"Contre-attaque miroir déclenchée contre {ip_source}:{port_source} | Payload: {donnees[:100]}")
                # Effet miroir : renvoi immédiat de la charge utile brute + blocage de session
                reponse_miroir = (
                    b"HTTP/1.1 403 Forbidden\r\n"
                    b"X-Defense-Mode: Karate-Mirror-Reflect\r\n"
                    b"Content-Type: text/plain; charset=utf-8\r\n\r\n"
                    b"[EFFET MIROIR ACTIF] Charge utile interceptee et renvoyee :\n" + donnees
                )
                client_socket.sendall(reponse_miroir)
            else:
                client_socket.sendall(b"HTTP/1.1 200 OK\r\n\r\nStatut: Trafic nominal.")
        except Exception as e:
            logging.error(f"Erreur sur la session {ip_source}: {e}")
        finally:
            client_socket.close()

    def demarrer(self):
        self.server.bind((self.host, self.port))
        self.server.listen(5)
        print(f"[*] Bouclier Effet Miroir Karaté actif sur {self.host}:{self.port} (Mode Labo Local)")
        while True:
            client, addr = self.server.accept()
            thread = threading.Thread(target=self.analyser_et_refleter, args=(client, addr))
            thread.daemon = True
            thread.start()

if __name__ == "__main__":
    bouclier = EffetMiroirKarate()
    bouclier.demarrer()
