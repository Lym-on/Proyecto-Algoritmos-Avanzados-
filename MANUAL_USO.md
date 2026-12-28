# Manual de Uso

## Visión General

Este sistema implementa un **explorador de trazabilidad** para productos de Cusco (café, papa, quinua) sobre una blockchain educativa. El índice `lote → [posiciones]` puede usar **BST**, **AVL** o **Splay Tree** (técnica central).

---

## 1. Benchmark (Línea de Comandos)

### Modos
```bash
# Piloto: rápido, verifica procedimiento
python benchmark.py --modo piloto
# Tamaños: 100, 500 | Reps: 2 | Consultas: 2000 | 96 mediciones

# Completo: experimento definitivo
python benchmark.py --modo completo
# Tamaños: 100, 1000, 5000 | Reps: 5 | Consultas: 10000 | 360 mediciones

# Análisis: genera tablas MD + gráficos PNG desde CSV existente
python benchmark.py --modo completo --analizar
```

### Salidas
- `resultados/crudo_{piloto|completo}.csv` — 19 columnas (modo, n_lotes, orden, patrón, árbol, repetición, semilla, consultas, comps, altura, tiempo, rotaciones, memoria, errores)
- `resultados/entorno_{piloto|completo}.txt` — metadata (fecha, Python, SO, CPU, config)
- `resultados/tablas_{piloto|completo}.md` — tabla resumen promediada por réplicas
- `resultados/comp_{patrón}_{orden}_{modo}.png` — comparaciones vs n_lotes (log-log)
- `resultados/altura_{patrón}_{orden}_{modo}.png` — altura vs n_lotes (log-log)

### Verificación Automática
- **Corrección**: 0 errores vs referencia `dict`, cota AVL, BST degenerado
- **Reproducibilidad**: misma semilla → misma huella (comparaciones, altura, rotaciones)

---

## 2. Explorador Web (Flask)

### Iniciar
```bash
python app.py
# * Running on http://127.0.0.1:5000
# * Running on http://192.168.x.x:5000
```

### Rutas Principales

| Ruta | Descripción |
|------|-------------|
| `/` | Dashboard: resumen, últimos 10 bloques, lista de lotes, formulario carga instancia |
| `/cadena` | Lista paginada (15/bloque) con estado visual (OK/Alterado/Afectado) |
| `/bloque/<n>` | Detalle: hash, hash recalculado, enlace previo, datos, timestamp |
| `/lote/<codigo>` | Historial completo del lote con verificación de integridad |
| `/buscar?q=...` | Redirige: nº bloque → `/bloque/n`, hash → `/bloque/n`, lote → `/lote/CODIGO` |
| `/arbol/<tipo>` | Cambia índice (bst/avl/splay) y reconstruye en caliente |
| `/cargar-instancia` | POST multipart JSON (docente): reconstruye cadena desde operaciones |
| `/escanear` | Página escáner QR (cámara) + input manual |
| `/escanear/procesar` | POST JSON `{codigo}` → extrae, valida, redirige a `/lote/<codigo>` |
| `/demo/alterar` | Altera bloque 1 (solo si `DEMO_HABILITADO=1`) |
| `/demo/restaurar` | Restaura bloque 1 original |

### Selector de Árbol
Barra superior: dropdown **BST / AVL / Splay** → envía GET a `/arbol/<tipo>` → reconstruye índice → redirige a `/`.

### Cargar Instancia (Docente)
```json
// instancia.json
{
  "operaciones": [
    {"op": "insert", "key": "LOTE-001", "value": {"lugar": "Quillabamba"}},
    {"op": "insert", "key": "LOTE-002", "value": {"lugar": "Chinchero"}},
    {"op": "search", "key": "LOTE-001"}
  ]
}
```
Subir en formulario `/` → botón "Cargar y reconstruir" → reconstruye cadena y reconstruye índice con árbol actual.

---

## 3. Escáner QR (`/escanear`)

### Funcionamiento
1. Abrir `/escanear` en móvil
2. Permitir acceso a cámara
3. Apuntar a QR del lote (generado por `generar_qr.py`)
4. O escribir código manualmente en input
5. Click "Buscar" → valida formato + existencia → redirige a `/lote/<codigo>`

### API `/escanear/procesar`
```bash
# Código directo
curl -X POST /escanear/procesar -H "Content-Type: application/json" -d '{"codigo": "CAFE-2026-0001"}'
# {"ok": true, "redirect": "/lote/CAFE-2026-0001"}

# URL completa (desde QR)
curl -X POST /escanear/procesar -H "Content-Type: application/json" -d '{"codigo": "https://dominio.com/lote/CAFE-2026-0001"}'
# {"ok": true, "redirect": "/lote/CAFE-2026-0001"}

# Inválido
curl -X POST /escanear/procesar -H "Content-Type: application/json" -d '{"codigo": "INVALIDO"}'
# {"ok": false, "error": "Lote INVALIDO no encontrado en la cadena"}
```

**Seguridad:** Solo extrae código de lote (`/lote/<codigo>`), valida regex `^[A-Z0-9]+(-[A-Z0-9]+)*$` y existencia en cadena. **Nunca redirige a URL arbitraria.**

---

## 4. Generación de QR

### Desarrollo Local
```bash
python generar_qr.py
# Usa IP local: http://192.168.x.x:5000/lote/CODIGO
# Crea qr/CAFE-2026-0001.png, etc.
```

### Producción (PythonAnywhere)
```bash
BASE_URL=https://tu-usuario.pythonanywhere.com python generar_qr.py
# Usa BASE_URL HTTPS: https://tu-usuario.pythonanywhere.com/lote/CODIGO
```

### Parámetros
- `BASE_URL` (env var): URL base pública (HTTPS en prod). Si no definida, usa IP local HTTP.
- Carpeta `qr/` creada automáticamente (`os.makedirs("qr", exist_ok=True)`).

---

## 5. CLI Splay Tree (`splay_cli.py`)

### Opciones
```bash
# Demo documentado (7 claves, 4 búsquedas con rotaciones)
python splay_cli.py --arbol splay --demo

# Generar instancia aleatoria
python splay_cli.py --arbol avl --gen "n=1000 seed=42"

# Cargar JSON externo (docente)
python splay_cli.py --arbol bst --cargar-instancia instancia.json

# Guardar resultado JSON
python splay_cli.py --arbol splay --demo -o resultado.json
```

### Formato JSON Entrada
```json
{
  "operaciones": [
    {"op": "insert", "key": "LOTE-001", "value": {"lugar": "Quillabamba"}},
    {"op": "search", "key": "LOTE-001"}
  ]
}
```

### Salida JSON
```json
{
  "root": "LOTE-002",
  "height": 2,
  "size": 2,
  "comparisons": 6,
  "rotations": 1,
  "inorder": ["LOTE-001", "LOTE-002"],
  "log": [
    "INSERT LOTE-001 -> root=LOTE-001",
    "INSERT LOTE-002 -> root=LOTE-002",
    "SEARCH LOTE-001 -> data1 (root=LOTE-001)"
  ]
}
```

---

## 6. Generación de Instancias (Módulo `generador`)

### Funciones
```python
from generador import generar_cadena, generar_consultas, nombres_lotes

# Cadena + referencia dict
cadena, lotes, referencia = generar_cadena(
    n_lotes=100,
    etapas_por_lote=3,
    semilla=42,
    orden="aleatorio",      # o "ordenado"
    tipo_arbol="splay"      # bst, avl, splay
)

# Consultas
consultas = generar_consultas(lotes, "rafaga", 5000, semilla=42)
# Patrones: "uniforme", "80_20", "zipf", "rafaga"
```

### Parámetros
- `n_lotes`: ≥ 1
- `etapas_por_lote`: 1 a 7 (Cosecha, Secado, Selección, Lavado, Empacado, Transporte, Venta)
- `semilla`: entero ≥ 0 (reproducible)
- `orden`: "aleatorio" (shuffle) o "ordenado" (inserción secuencial)
- `patron`: "uniforme", "80_20", "zipf", "rafaga"

---

## 7. Variables de Entorno

| Variable | Valor Default | Descripción |
|----------|---------------|-------------|
| `PRODUCCION` | `0` | `1` = modo producción (deshabilita `/demo/*`, muestra aviso demo) |
| `DEMO_HABILITADO` | `0` | `1` = habilita `/demo/*` en producción |
| `BASE_URL` | `""` | URL pública HTTPS para QR (ej. `https://usuario.pythonanywhere.com`) |

### Ejemplo PythonAnywhere
```bash
# En pestaña Web → Environment variables
PRODUCCION=1
BASE_URL=https://tu-usuario.pythonanywhere.com
# DEMO_HABILITADO=1  # opcional
```

---

## 8. Demostración de Alteración (`/demo/*`)

### Solo Desarrollo / `DEMO_HABILITADO=1`
```bash
# Alterar bloque 1 (cambia fecha a 1999-01-01)
curl /demo/alterar
# Redirige a /bloque/1 → muestra "Cadena alterada", "Hash recalculado"

# Ver efecto en lote
curl /lote/CAFE-2026-0001
# Muestra "La cadena fue alterada"

# Restaurar original
curl /demo/restaurar
# Redirige a / → cadena íntegra
```

**Nota:** En producción (`PRODUCCION=1`) `/demo/*` retorna 404 salvo `DEMO_HABILITADO=1`.

---

## 9. Árbol de Merkle (Opcional)

### Uso Programático
```python
from cadena import Cadena

c = Cadena(dificultad=0)
c.registrar("LOTE-001", "Cosecha", {"lugar": "Quillabamba"})
c.registrar("LOTE-002", "Cosecha", {"lugar": "Chinchero"})

# Raíz Merkle + árbol completo
raiz, arbol = c.construir_merkle()
# raiz: str (hash raíz)
# arbol: list[list[str]] (niveles desde hojas a raíz)

# Testigo para bloque 1
prueba = c.prueba_merkle(1)
# [(hash_hermano, es_izquierdo), ...]

# Verificar
c.verificar_merkle(bloque1.hash, prueba, raiz)  # True
```

### Estructura Árbol
- Hojas: hashes de bloques
- Internos: `SHA256(left || right)`
- Raíz: compromiso criptográfico de toda la cadena
- Testigo: O(log n) hashes hermanos para verificar inclusión

---

## 10. Estructura de Datos Clave

### Bloque
```python
Bloque(
    index=0,
    timestamp=1234567890.0,
    lote="CAFE-2026-0001",
    etapa="Cosecha",
    datos={"lugar": "Quillabamba"},
    hash_previo="0",
    nonce=12345,
    hash="a1b2c3..."  # SHA-256 canónico (sort_keys=True)
)
```

### Índice por Lote
```python
# BST / AVL / SplayTree
indice.search("CAFE-2026-0001")  # [0, 3, 7]  (posiciones en cadena)
indice.insert("LOTE-003", [10])
```

### Índice Hash → Bloque
```python
c._hash_index["a1b2c3..."]  # 0 (índice O(1))
c.buscar_por_hash("a1b2c3...")  # Bloque object
c.ultimo_hash  # "f1e2d3..." (referencia externa)
```

---

## 11. Patrones de Consulta (Benchmark)

| Patrón | Descripción | Parámetros |
|--------|-------------|------------|
| `uniforme` | Equiprobable | — |
| `80_20` | 20% claves → 80% consultas | `FRACCION_CALIENTE=0.2`, `PROB_CALIENTE=0.8` |
| `zipf` | Ley Zipf | `ZIPF_S=1.1` (α) |
| `rafaga` | Localidad temporal | `TAM_RAFAGA=10`, `PROB_REPETIR=0.9` |

---

## 12. Validación y Errores

### Excepción `ErrorValidacion`
```python
from cadena import Cadena, ErrorValidacion

try:
    c = Cadena(dificultad=6)  # Inválido (>5)
except ErrorValidacion as e:
    print(e)  # "La dificultad debe ser un entero entre 0 y 5."
```

### Casos Validados
- Lote: regex `^[A-Z0-9]+(-[A-Z0-9]+)*$`, ≤ 60 chars
- Etapa: texto no vacío, ≤ 60 chars
- Datos: dict con claves str, serializable JSON (`sort_keys=True`)
- Dificultad: int 0-5
- Tipo árbol: "bst", "avl", "splay"
- Etapa duplicada en mismo lote → rechazo

---

## 13. Referencia Rápida: Tests

```bash
# Todos
python -m pytest tests/ -v

# Por módulo
python -m pytest tests/test_trees.py -v        # BST/AVL/Splay vs dict
python -m pytest tests/test_splay.py -v        # 25 tests Splay
python -m pytest tests/test_cadena.py -v       # Blockchain + Merkle
python -m pytest tests/test_web.py -v          # Flask + demo + escanear
python -m pytest tests/test_experimento.py -v  # Generador + benchmark
python -m pytest tests/test_workloads.py -v    # Patrones consulta
python -m pytest tests/test_validacion.py -v   # ErrorValidacion
python -m pytest tests/test_knuth.py -v        # Optimal BST
python -m pytest tests/test_merkle.py -v       # Merkle tree
```

---

## 14. Solución de Problemas Comunes

| Síntoma | Causa | Solución |
|---------|-------|----------|
| `/escanear` no abre cámara | HTTPS requerido en móvil | Usar `https://` o `localhost` (no IP) |
| QR no redirige | Código inválido | Verificar regex `^[A-Z0-9]+(-[A-Z0-9]+)*$` |
| `/demo/alterar` 404 | Producción sin demo | `DEMO_HABILITADO=1` |
| Splay lento en uniforme | Overhead rotaciones Python | Esperado; usar AVL en uniforme |
| Memoria alta en benchmark | `tracemalloc` overhead | Métrica orientativa, no absoluta |
| Tests fallan en CI | Semilla diferente | Verificar `SEMILLA_BASE=2026` fija |