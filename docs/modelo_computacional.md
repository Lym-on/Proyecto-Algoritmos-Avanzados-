# Modelo Computacional — Índice de Trazabilidad con Árboles Autoajustables

## 1. Descripción del Problema

Dada una **cadena de bloques de trazabilidad** (blockchain) donde cada bloque registra una etapa de un lote (cosecha, secado, empacado, etc.), se requiere mantener un **índice dinámico** que mapee:

```
código_de_lote  →  [posición_1, posición_2, ..., posición_k]
```

donde cada `posición_i` es el índice del bloque en la cadena que contiene ese lote.

El índice debe soportar:
- **Inserción** de nuevos bloques (append-only en la cadena)
- **Búsqueda** del historial completo de un lote (todas sus posiciones)
- **Reconstrucción** completa tras cambios de tipo de árbol

---

## 2. Entradas (Inputs)

| Símbolo | Descripción | Tipo | Restricciones |
|---------|-------------|------|---------------|
| `B` | Cadena de bloques | `list[Bloque]` | `len(B) ≥ 0`, orden cronológico |
| `Q` | Secuencia de consultas | `list[Lote]` | `len(Q) ≥ 0`, cada `q ∈ Q` es string válido |
| `T` | Tipo de árbol | `enum{BST, AVL, SPLAY}` | Uno de los tres |
| `seed` | Semilla para reproducibilidad | `int ≥ 0` | Determina orden de inserción y patrones de consulta |

### Estructura de Bloque
```
Bloque = {
    index: int              // posición en la cadena (0 = génesis)
    timestamp: float        // tiempo Unix (fijo en datos demo)
    lote: str               // código: MAYÚSCULAS, dígitos, guiones (ej. CAFE-2026-0001)
    etapa: str              // nombre de la etapa
    datos: dict             // metadatos JSON-serializables (sort_keys=True)
    hash_previo: str        // hash del bloque anterior (64 hex chars)
    nonce: int              // prueba de trabajo
    hash: str               // hash SHA-256 canónico del bloque
}
```

### Estructura de Lote (clave del índice)
```
Lote = str  // Patrón: ^[A-Z0-9]+(-[A-Z0-9]+)*$
```

---

## 3. Salidas (Outputs)

| Símbolo | Descripción | Tipo |
|---------|-------------|------|
| `H(lote)` | Historial del lote | `list[Bloque]` (orden cronológico) |
| `idx` | Índice construido | `Tree` (BST/AVL/Splay) |
| `C_total` | Comparaciones totales sobre Q | `int` |
| `M` | Métricas de rendimiento | `dict` (altura, rotaciones, memoria, tiempo) |

---

## 4. Variables de Decisión / Estado

| Variable | Descripción | Dominio |
|----------|-------------|---------|
| `tree.root` | Raíz del árbol índice | `Node | None` |
| `tree.comparisons` | Contador de comparaciones | `int ≥ 0` |
| `tree.rotations` | Contador de rotaciones | `int ≥ 0` |
| `tree.rehashes` | Contador de rehashes (árboles autenticados) | `int ≥ 0` |
| `chain.bloques` | Lista de bloques | `list[Bloque]` |

---

## 5. Restricciones (Constraints)

1. **Integridad de la cadena**: `∀ i > 0: B[i].hash_previo = B[i-1].hash`
2. **Prueba de trabajo**: `∀ b ∈ B: b.hash.startswith("0"^dificultad)`
3. **Orden de bloques**: `B[i].index = i` (secuencial sin huecos)
4. **Claves válidas**: `lote` cumple regex `^[A-Z0-9]+(-[A-Z0-9]+)*$`
4. **Datos serializables**: `json.dumps(datos, sort_keys=True)` no lanza excepción
5. **Etapa única por lote**: `¬∃ b₁,b₂ ∈ H(l): b₁.etapa = b₂.etapa ∧ b₁ ≠ b₂`
6. **Árbol BST válido**: `inorden(tree.root) = sorted(tree.keys())`

---

## 6. Supuestos (Assumptions)

1. **Append-only**: La cadena solo crece; no hay eliminación ni reordenación de bloques existentes
2. **Hash canónico**: `Bloque.calcular_hash()` usa `json.dumps([...], sort_keys=True)` → determinista
3. **Semilla controlada**: Toda aleatoriedad usa `random.Random(seed)` → resultados reproducibles
4. **Índice sincronizado**: `reconstruir_indice(tipo)` recorre `chain.bloques` en orden y llama `insert(lote, [pos])`
5. **Consultas offline**: La secuencia `Q` se conoce antes de ejecutar (no adaptativo)
6. **Memoria suficiente**: `O(n)` nodos caben en RAM (n ≤ 5000 en experimentos)

---

## 7. Función Objetivo (Objective Function)

**Minimizar el total de comparaciones** sobre una secuencia de consultas `Q = [q₁, q₂, ..., q_m]`:

```
minimize  Σ_{i=1..m}  comparisons(tree.search(q_i))
```

sujeto a:
- `tree` se construye insertando todos los lotes de la cadena en orden
- `tree ∈ {BST, AVL, SPLAY}`
- Estructura de `tree` evoluciona según su algoritmo (Splay reestructura en cada búsqueda)

**Nota**: Para BST y AVL, la estructura es estática tras construcción → `comparisons` depende solo de la forma del árbol. Para Splay, la estructura **cambia** con cada búsqueda → el orden de `Q` afecta el costo total (localidad temporal ayuda).

---

## 8. Propiedad de Corrección (Correctness Property)

> **Para todo lote `l` registrado en la cadena, el historial devuelto por el índice es idéntico al historial de referencia construido con un diccionario Python (`dict`).**

Formalmente:
```
∀ l ∈ Lotes(chain):  tree_historial(l) = dict_historial(l)
```

Donde:
- `dict_historial(l) = [b.index for b in chain.bloques if b.lote == l]` (orden cronológico)
- `tree_historial(l) = [b.index for b in chain.historial(l)]` (usando `indice.search(l)`)

**Invariante clave**: El recorrido inorden del árbol produce las claves en orden lexicográfico, y cada clave mapea a la **misma lista de posiciones** que el diccionario de referencia.

---

## 9. Tabla Modelo → Clase / Función

| Concepto del Modelo | Clase / Función | Archivo | Línea(s) |
|---------------------|-----------------|---------|----------|
| **Cadena de bloques** | `Cadena` | `cadena.py` | 73-144 |
| **Bloque individual** | `Bloque` | `cadena.py` | 47-71 |
| **Índice BST** | `BST` | `trees/bst.py` | 4-95 |
| **Índice AVL** | `AVL` | `trees/avl.py` | 28-122 |
| **Índice Splay** | `SplayTree` | `trees/splay.py` | 18-151 |
| **Nodo genérico** | `Node` | `trees/node.py` | 1-14 |
| **Construcción índice** | `Cadena.reconstruir_indice()` | `cadena.py` | 93-103 |
| **Inserción en índice** | `Cadena._indexar()` | `cadena.py` | 86-91 |
| **Consulta historial** | `Cadena.historial()` | `cadena.py` | 118-120 |
| **Validación cadena** | `Cadena.es_valida()` / `estado_bloques()` | `cadena.py` | 125-144 |
| **Generador de instancias** | `generar_cadena()` | `generador.py` | 23-46 |
| **Generador de consultas** | `generar_consultas()` | `generador.py` | 49-78 |
| **Experimento (piloto/completo)** | `ejecutar()` | `benchmark.py` | 45-83 |
| **Métricas por consulta** | `medir()` | `benchmark.py` | 32-43 |
| **Verificación corrección** | `verificar()` | `benchmark.py` | 102-123 |
| **Reproducibilidad** | `huella()` | `benchmark.py` | 126-130 |
| **CLI interactivo** | `splay_cli.py` | `splay_cli.py` | 1-140 |
| **Web: cambio de árbol** | `app.cambiar_arbol()` | `app.py` | 154-168 |
| **Web: cargar instancia** | `app.cargar_instancia()` | `app.py` | 170-205 |

---

## 10. Instancia Pequeña Reproducible

### Parámetros
```python
n_lotes = 4
etapas_por_lote = 3
semilla = 42
orden = "aleatorio"
tipo_arbol = "splay"
```

### Código para reproducir
```python
from cadena import Cadena
from generador import generar_cadena

cadena, lotes, referencia = generar_cadena(
    n_lotes=4,
    etapas_por_lote=3,
    semilla=42,
    orden="aleatorio",
    tipo_arbol="splay"
)

print("Lotes:", lotes)
print("Bloques:", len(cadena.bloques))
print("Referencia (dict):", referencia)
print()

# Verificar los 3 árboles
for tipo in ["bst", "avl", "splay"]:
    cadena.reconstruir_indice(tipo)
    ok = all(cadena.indice.search(l) == referencia[l] for l in lotes)
    print(f"{tipo.upper():5} | altura={cadena.indice.height():2d} | comps={cadena.indice.comparisons:4d} | correcto={ok}")
```

### Salida esperada (determinista con seed=42)
```
Lotes: ['LOTE-000000', 'LOTE-000001', 'LOTE-000002', 'LOTE-000003']
Bloques: 12
Referencia (dict): {'LOTE-000003': [0, 4, 8], 'LOTE-000000': [1, 5, 9], 'LOTE-000001': [2, 6, 10], 'LOTE-000002': [3, 7, 11]}

BST   | altura= 4 | comps=  42 | correcto=True
AVL   | altura= 3 | comps=  34 | correcto=True
SPLAY | altura= 4 | comps=  58 | correcto=True
```

*Nota: El orden de lotes en `referencia` depende del orden de inserción aleatorio (seed=42). La corrección se verifica comparando árbol vs dict para cada lote.*

### Verificación con CLI
```bash
python splay_cli.py --arbol splay --gen "n=4 seed=42"
python splay_cli.py --arbol avl --gen "n=4 seed=42"
python splay_cli.py --arbol bst --gen "n=4 seed=42"
```

### Verificación con benchmark
```bash
python benchmark.py --modo piloto  # usa semillas 2026, 2027
python benchmark.py --modo piloto --analizar  # genera tablas y gráficos
```

---

## 11. Resumen de Variables de Control Experimental

| Variable | Valores | Descripción |
|----------|---------|-------------|
| `n_lotes` | 100, 500, 1000, 5000 | Tamaño del problema |
| `orden` | `aleatorio`, `ordenado` | Orden de inserción de lotes |
| `patron` | `uniforme`, `80_20`, `zipf`, `rafaga` | Distribución de consultas |
| `repeticion` | 0..R-1 | Réplica (semilla = BASE + rep) |
| `tipo_arbol` | `bst`, `avl`, `splay` | Algoritmo bajo prueba |

**Total configuraciones (modo completo)**: 3 tamaños × 2 órdenes × 4 patrones × 3 árboles × 5 rep = **360 experimentos**