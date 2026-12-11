# WSGI config for PythonAnywhere
# Copia este archivo a /var/www/tu-usuario_pythonanywhere_com_wsgi.py
# y ajusta las rutas según tu usuario

import sys
import os

# Añade la ruta de tu proyecto al path
path = '/home/tu-usuario/Proyecto-Algoritmos-Avanzados'
if path not in sys.path:
    sys.path.insert(0, path)

# Variables de entorno para producción
os.environ['PRODUCCION'] = '1'
# BASE_URL debe configurarse en la pestaña "Web" -> "Environment variables" en PythonAnywhere
# ej: BASE_URL = https://tu-usuario.pythonanywhere.com

from app import app as application

# Para producción con un solo worker (requerido porque Splay modifica el árbol al buscar)
# En PythonAnywhere: Web -> "Worker processes" = 1