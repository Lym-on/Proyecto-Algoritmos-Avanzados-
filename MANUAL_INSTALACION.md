# Manual de Instalación

## Requisitos Previos
- Python 3.10+ (probado en 3.12)
- pip y venv
- Git (opcional, para clonar)

## Pasos

### 1. Clonar el Repositorio
```bash
git clone https://github.com/Lym-on/Proyecto-Algoritmos-Avanzados-.git
cd Proyecto-Algoritmos-Avanzados-
```

### 2. Crear Entorno Virtual (Recomendado)
```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows
```

### 3. Instalar Dependencias
```bash
pip install -r requirements.txt
```

**Contenido de `requirements.txt`:**
```
flask
qrcode[pil]
matplotlib
```

### 4. Verificar Instalación
```bash
# Tests rápidos
python -m pytest tests/test_trees.py::TestTrees::test_bst -v
python -m pytest tests/test_splay.py::TestSplayTree::test_splay_moves_key_to_root -v

# Benchmark piloto
python benchmark.py --modo piloto

# Web local
python app.py
# Abrir http://localhost:5000
```

---

## Solución de Problemas

| Problema | Solución |
|----------|----------|
| `ModuleNotFoundError: flask` | `pip install flask` |
| `ModuleNotFoundError: qrcode` | `pip install qrcode[pil]` |
| `ModuleNotFoundError: matplotlib` | `pip install matplotlib` |
| Error de permisos en `qr/` | `mkdir -p qr && chmod 755 qr` |
| Puerto 5000 ocupado | `lsof -ti:5000 | xargs kill -9` o cambiar puerto en `app.py` |

---

## Entorno de Desarrollo vs Producción

| Variable | Desarrollo | Producción (PythonAnywhere) |
|----------|------------|----------------------------|
| `PRODUCCION` | `0` (default) | `1` |
| `BASE_URL` | IP local `http://IP:5000` | `https://usuario.pythonanywhere.com` |
| `DEMO_HABILITADO` | `0` (default) | `0` (o `1` si se desea demo) |
| Workers | 1 (Flask dev) | **1** (crítico para Splay) |

---

## Verificación Rápida Post-Instalación

```bash
# 1. Tests pasan
python -m pytest tests/ -x -q
# 145 passed, 173 subtests passed

# 2. Benchmark piloto
python benchmark.py --modo piloto
# "Verificación de corrección y coherencia: OK"
# "Reproducibilidad: OK"

# 3. Web levanta
python app.py
# * Running on http://127.0.0.1:5000

# 4. QR genera PNGs
python generar_qr.py
# QR creado: http://IP:5000/lote/CAFE-2026-0001
# ls qr/*.png  # 3 archivos
```