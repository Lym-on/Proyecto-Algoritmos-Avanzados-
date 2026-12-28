import os
import socket

import qrcode

from datos import LOTES


def ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))     # no envía nada, solo detecta tu IP del WiFi
        return s.getsockname()[0]
    finally:
        s.close()


# BASE_URL desde variable de entorno (para producción HTTPS en PythonAnywhere)
# Si no está definida, usa IP local para desarrollo local
BASE_URL = os.getenv("BASE_URL", "").rstrip("/")

if BASE_URL:
    base = BASE_URL
    print(f"Usando BASE_URL: {base}")
else:
    ip = ip_local()
    base = f"http://{ip}:5000"
    print(f"BASE_URL no definida, usando IP local: {base}")

os.makedirs("qr", exist_ok=True)  # Crear carpeta qr/ si no existe
for codigo in LOTES:
    url = f"{base}/lote/{codigo}"
    qrcode.make(url).save(f"qr/{codigo}.png")
    print("QR creado:", url)
