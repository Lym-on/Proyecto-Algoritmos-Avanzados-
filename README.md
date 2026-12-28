# Evaluación de Árboles de Búsqueda Autoajustables para Trazabilidad de Productos de Cusco

**IF456 Algoritmos Avanzados — 2026-II — UNSAAC**  
**Avance 11 — Predefensa**  
## 👥 Autores

| Nombre | Código |
|--------|--------|
| Ayte Noa, Alvaro Alonso | 234892 |
| Puma Sullcapuma Lym Kurth | 235394 |
| Quispe Chura Jhon Efrain | 215733 |
| Suca Hilare Gabriel Caleb | 234898 |

---

## Descripción

Este proyecto implementa y evalúa tres estructuras de datos —**BST** (línea base), **AVL** (balanceo estricto) y **Splay Tree** (autoajustable)— como índice `código de lote → [posiciones de sus bloques]` en una **blockchain educativa** de trazabilidad de productos de Cusco (café, papa, quinua).

La técnica central es el **Splay Tree**, cuya propiedad de mover la clave accedida a la raíz mediante *splaying* (rotaciones *zig-zig*, *zig-zag*, *zag-zig*, *zag-zag*) logra **costo amortizado O(log n)** y explota **localidad temporal** en patrones de consulta reales.

---

## Características Principales

- **3 árboles** con interfaz idéntica: `insert`, `search`, `height`, `comparisons`, `rotations`, `rehashes`
- **Blockchain de trazabilidad** con PoW, índice intercambiable (BST/AVL/Splay), validación completa (génesis, índice, enlace, hash, PoW)
- **Árbol de Merkle opcional**: testigos de inclusión O(log n)
- **Generador reproducible**: instancias y consultas por semilla (uniforme, 80/20, Zipf, ráfaga)
- **Benchmark automatizado**: piloto (96 configs) y completo (360 configs) → CSV + tablas MD + gráficos PNG
- **Explorador web Flask**: selector de árbol, escáner QR (cámara + input manual), carga instancia docente, demo alteración
- **Despliegue PythonAnywhere**: WSGI, single worker, HTTPS, variables de entorno
- **145 tests** (173 subtests) pasan: invariantes, corrección vs dict, casos límite, reproducibilidad

---

## Instalación Rápida

```bash
# Clonar
git clone https://github.com/Lym-on/Proyecto-Algoritmos-Avanzados-.git
cd Proyecto-Algoritmos-Avanzados-

# Entorno virtual (recomendado)
python3 -m venv .venv
source .venv/bin/activate

# Dependencias
pip install -r requirements.txt
# flask, qrcode[pil], matplotlib
```

---

## Uso Básico

### Benchmark
```bash
# Piloto rápido (~2 min)
python benchmark.py --modo piloto

# Experimento completo (~4 min)
python benchmark.py --modo completo

# Generar tablas MD y gráficos PNG desde CSV
python benchmark.py --modo completo --analizar
# Salida: resultados/tablas_completo.md + resultados/*.png
```

### Explorador Web
```bash
# Desarrollo local
python app.py
# Abrir http://localhost:5000

# Generar QR desarrollo (IP local)
python generar_qr.py

# Generar QR producción (PythonAnywhere)
BASE_URL=https://tu-usuario.pythonanywhere.com python generar_qr.py
```

### CLI Splay Tree
```bash
# Demo documentado (7 claves, 4 búsquedas con rotaciones)
python splay_cli.py --arbol splay --demo

# Generar instancia aleatoria
python splay_cli.py --arbol avl --gen "n=1000 seed=42"

# Cargar JSON externo (docente)
python splay_cli.py --arbol bst --cargar-instancia instancia.json
```

---

## Estructura del Proyecto

```
Proyecto-Algoritmos-Avanzados/
├── app.py                      # Flask web + escáner QR
├── benchmark.py                # Experimentos (piloto/completo, CSV, gráficos)
├── benchmark_transacciones.py  # Benchmark original (blockchain financiera)
├── blockchain.py               # Blockchain transaccional (original)
├── cadena.py                   # Blockchain trazabilidad + Merkle
├── datos.py                    # Lotes ejemplo (fechas fijas)
├── generar_qr.py               # QR con BASE_URL (HTTPS) o IP local
├── generador.py                # Instancias/consultas reproducibles
├── graficos.py                 # (placeholder)
├── main.py                     # Entry point benchmark original
├── splay_cli.py                # CLI carga JSON / genera / demo
├── wsgi.py                     # PythonAnywhere (single worker)
├── requirements.txt            # flask, qrcode[pil], matplotlib
├── trees/
│   ├── __init__.py             # Exports BST, AVL, SplayTree, ...
│   ├── node.py                 # Nodo genérico
│   ├── bst.py                  # BST simple
│   ├── avl.py                  # AVL con rotaciones
│   ├── splay.py                # Splay top-down + pseudocódigo
│   ├── baseline.py             # Baseline para benchmark original
│   ├── knuth_dp.py             # Optimal BST (Knuth DP)
│   ├── merkle.py               # Merkle tree
│   └── auth_tree.py            # Árboles autenticados
├── templates/                  # HTML (base, inicio, escanear, bloque, lote, ...)
├── tests/                      # 145 tests (ver abajo)
├── docs/                       # Documentación técnica (MD + LaTeX)
├── resultados/                 # CSV, PNG, MD generados por benchmark
└── qr/                         # PNGs generados por generar_qr.py
```

---

## Tests

```bash
# Todos los tests
python -m pytest tests/ -v

# Solo árboles
python -m pytest tests/test_trees.py tests/test_splay.py -v

# Solo web
python -m pytest tests/test_web.py -v

# Solo benchmark/generador
python -m pytest tests/test_experimento.py tests/test_workloads.py -v
```

**145 tests pasan (173 subtests):**
- `test_trees.py`: BST/AVL/Splay vs dict, invariantes, casos límite
- `test_splay.py`: 25 tests (rotaciones, casos límite, adversariales)
- `test_cadena.py`: Blockchain validación, alteración, Merkle
- `test_validacion.py`: ErrorValidacion en entradas
- `test_experimento.py`: Generador + benchmark piloto
- `test_web.py`: Flask routes, XSS escape, demo alterar
- `test_workloads.py`: Patrones consulta (uniforme, 80/20, Zipf, rafaga)
- `test_knuth.py`: Optimal BST Knuth DP
- `test_merkle.py`: Merkle tree + testigos

---

## Despliegue en PythonAnywhere

1. Subir repo a `/home/tu-usuario/Proyecto-Algoritmos-Avanzados`
2. Virtualenv: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
3. Web → Add new web app → Manual config → Python 3.12
4. WSGI file: copiar `wsgi.py` a `/var/www/tu-usuario_pythonanywhere_com_wsgi.py` (ajustar `path`)
5. Environment variables (pestaña Web):
   ```
   PRODUCCION=1
   BASE_URL=https://tu-usuario.pythonanywhere.com
   # DEMO_HABILITADO=1  # opcional, para activar /demo/*
   ```
6. **Worker processes = 1** (crítico: Splay modifica árbol en búsquedas)
7. Reload web app

---

## Documentación Técnica

| Archivo | Descripción |
|---------|-------------|
| `docs/informe.tex` | Informe LaTeX completo (15 secciones) |
| `docs/modelo_computacional.md` | Modelo: entradas/salidas, función objetivo, corrección, tabla modelo→clase |
| `docs/complejidad.md` | Análisis O(log n) vs O(n), método del potencial para Splay |
| `docs/splay_explicacion.md` | Funcionamiento, requisitos, limitaciones, cuándo conviene |
| `docs/teoria_vs_medicion.md` | Contraste teoría vs experimentos con entropía |
| `docs/limitaciones_validez.md` | Amenazas a validez, variables no controladas, sesgos |
| `docs/decisiones_fase1.md` | Top-down vs bottom-up, contadores, interfaz común, dificultades |
| `docs/splay_ejemplo_manual.md` | Instancia 7 claves resuelta a mano con diagramas ASCII |
| `resultados/tablas_completo.md` | Tabla resumen modo completo (360 configs) |
| `resultados/*.png` | Gráficos log-log (comparaciones vs n, altura vs n) |

---

## Resultados Clave (Modo Completo, 360 Configs)

| Patrón | Splay vs AVL | Comentario |
|--------|--------------|------------|
| **Ráfaga** | **5-7 vs 6-9 comps** | **Splay gana** (localidad extrema) |
| 80/20 (n=100) | 7.7 vs 5.7 | AVL gana |
| 80/20 (n≥1000) | 12-14 vs 9-12 | AVL gana |
| Zipf | 7-13 vs 6-11 | AVL gana |
| Uniforme | 10-22 vs 6-12 | AVL gana ampliamente |
| Ordenado uniforme | BST 2498, AVL 11, Splay 22 | BST degenera |

**Umbral entropía:** Splay < AVL ⇔ H(Q) ≲ 2.5 bits.

---

## Licencia

Proyecto educativo — IF456 Algoritmos Avanzados (UNSAAC, 2026-II).  
Datos ficticios — demostración únicamente.