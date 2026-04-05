import socket
import ssl
import sys
import threading
import time
from datetime import datetime


def animação_texto(texto, delay=0.05):
    for char in texto:
        sys.stdout.write(char)
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()


def loading():
    for _ in range(3):
        for ponto in ["   ", ".  ", ".. ", "..."]:
            print(f"\rIniciando{ponto}", end="")
            time.sleep(0.4)
    print("\n")


banner = """
███████╗ ██████╗ █████╗ ███╗   ██╗
██╔════╝██╔════╝██╔══██╗████╗  ██║
███████╗██║     ███████║██╔██╗ ██║
╚════██║██║     ██╔══██║██║╚██╗██║
███████║╚██████╗██║  ██║██║ ╚████║
╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═══╝
      PORT SCANNER by @fck._mott
"""

print(banner)

animação_texto("Inicializando módulos...")
time.sleep(0.5)
animação_texto("Carregando dependências...")
time.sleep(0.5)

loading()

animação_texto(">> fckmott recon iniciado...", 0.03)
print("\n")

continuar = input("Deseja continuar?: (S/n): ").lower()

if continuar != "s":
    print("Encerrando...")
    exit()

ip = input("Digite o IP: ")

inicio = datetime.now()

PORT_SERVICES = {
    21: "FTP",
    22: "SSH",
    25: "SMTP",
    80: "HTTP",
    443: "HTTPS",
    3306: "MySQL",
    8080: "HTTP-ALT",
}


def pegar_banner(ip, porta):
    try:
        s = socket.socket()
        s.settimeout(3)
        s.connect((ip, porta))

        # tenta receber direto
        try:
            banner = s.recv(1024)
        except:
            banner = b""

        # HTTP
        if not banner and porta in [80, 8080]:
            s.send(f"GET / HTTP/1.1\r\nHost: {ip}\r\n\r\n".encode())
            banner = s.recv(1024)

        # HTTPS (usa socket separado)
        if porta == 443:
            try:
                context = ssl.create_default_context()
                secure_sock = context.wrap_socket(socket.socket(), server_hostname=ip)
                secure_sock.settimeout(3)
                secure_sock.connect((ip, porta))
                secure_sock.send(f"GET / HTTP/1.1\r\nHost: {ip}\r\n\r\n".encode())
                banner = secure_sock.recv(1024)
                secure_sock.close()
            except:
                pass

        s.close()
        return banner.decode(errors="ignore").strip()

    except:
        return ""


def identificar_servico(porta, banner):
    nome = PORT_SERVICES.get(porta, "Desconhecido")

    banner_lower = banner.lower()

    if "ssh" in banner_lower:
        nome = "SSH"
    elif "ftp" in banner_lower:
        nome = "FTP"
    elif "http" in banner_lower:
        nome = "HTTP"
    elif "mysql" in banner_lower:
        nome = "MySQL"

    return nome


def scan(porta):
    try:
        s = socket.socket()
        s.settimeout(2)

        if s.connect_ex((ip, porta)) == 0:
            banner = pegar_banner(ip, porta)
            servico = identificar_servico(porta, banner)

            print(f"[+] Porta {porta} ABERTA | Serviço: {servico}")

            if banner:
                print(f"    ↳ Banner: {banner.splitlines()[0]}")
            else:
                print("    ↳ Banner: não identificado")

        s.close()

    except:
        pass


threads = []
max_threads = 100

for porta in range(1, 1025):
    while threading.active_count() > max_threads:
        pass

    t = threading.Thread(target=scan, args=(porta,))
    t.start()
    threads.append(t)

for t in threads:
    t.join()

fim = datetime.now()
print(f"\nScan finalizado em: {fim - inicio}")
