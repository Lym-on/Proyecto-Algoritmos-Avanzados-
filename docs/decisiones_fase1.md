# Documento de Decisiones - Fase 1 (Avance 4): Splay Tree

## 1. Decisiones de Diseño

### 1.1 Implementación Top-Down con Nodo Cabecera (Header Node)
**Decisión:** Usar la variante top-down de Sleator & Tarjan con nodo centinela (`header`) en lugar de la versión bottom-up recursiva o con padre.

**Por qué:**
- **Iterativa por diseño:** Evita recursión y desbordamiento de pila en árboles profundos (O(n) en peor caso)
- **Una sola pasada:** No requiere subir de nuevo al árbol (bottom-up necesita dos pasadas: bajada + subida)
- **Natural para splay:** El nodo `header` actúa como separador limpio entre subárboles L (< key) y R (> key)
- **Compatible con contadores:** Fácil instrumentar `comparisons` y `rotations` en el bucle principal

### 1.2 Contadores de Instrumentación
**Decisión:** Mantener `comparisons`, `rotations`, `rehashes` como atributos de instancia del árbol (no del nodo).

**Por qué:**
- Simplifica la API: `tree.comparisons` accesible directamente
- Coherente con `BST` y `AVL` que usan el mismo patrón
- `rehashes` reservado para árboles autenticados (Merkle) — extendibilidad

### 1.3 Interfaz Común (insert, search, height, comparisons)
**Decisión:** Los tres árboles (BST, AVL, Splay) exponen exactamente la misma interfaz pública.

**Por qué:**
- Permite intercambio en caliente (`cadena.reconstruir_indice(tipo)`)
- Facilita benchmarks comparativos justos
- `generador.py` y `benchmark.py` son agnósticos al tipo de árbol

---

## 2. Cambios Respecto al Diseño Inicial

| Aspecto | Diseño Inicial | Implementación Final | Motivo |
|---------|----------------|---------------------|--------|
| Splay recursivo | Sí (bottom-up) | No (top-down iterativo) | Evitar RecursionError en n > 1000 |
| Nodo con padre | Sí | No (header node) | Menos memoria, código más simple |
| Rotaciones contadas | No | Sí (`rotations`) | Métrica para benchmark + validación |
| Pseudocódigo | Solo comentarios | Tabla formal + pseudocódigo completo | Trazabilidad código ↔ especificación |
| CLI | No previsto | `splay_cli.py` | Verificación reproducible desde JSON/generado |

---

## 3. Errores Conocidos / Limitaciones

| # | Descripción | Impacto | Workaround / Plan |
|---|-------------|---------|-------------------|
| 1 | `rehashes` siempre 0 en SplayTree básico | Ninguno (solo para árboles autenticados) | Se usa en `AuthenticatedTree` (Fase 2/3) |
| 2 | Altura puede crecer O(n) en secuencia adversa puntual | Correcto teóricamente (amortizado) | Documentado en tests (`test_amortized_sequence`) |
| 3 | `_splay` no valida `key` None en nodos internos | Bajo (claves son strings/ints, no None) | Header usa `Node(None)` solo como centinela |
| 4 | Inserción de clave existente actualiza valor pero no cuenta como rotación | Correcto (semántica de diccionario) | Tests verifican `test_insert_existing_key_updates_value` |

---

## 4. Pendientes (para Fases 2-3)

| Ítem | Descripción | Fase objetivo |
|------|-------------|---------------|
| Árbol autenticado Splay | `AuthenticatedSplayTree` con testigos Merkle + rehashes | Fase 2 |
| Integración en `cadena.py` | Verificar que `Cadena` usa `SplayTree` por defecto | Fase 2 |
| Benchmark comparativo | `benchmark.py` modo "splay vs avl vs bst" con CSV | Fase 3 |
| Análisis de potencial | Documentar Φ(T) = Σ log(size(subárbol)) | Fase 3 |
| Gráficos de rotaciones | Visualización paso a paso (opcional) | Fase 3 |

---

## 5. Dificultades Reales Encontradas

### 5.1 Top-Down vs Bottom-Up: Gestión del Header
**Problema:** En la versión top-down, el nodo `header` temporal rompe la estructura de árbol binario durante el bucle (L y R no son subárboles válidos hasta el reensamblaje final).

**Solución:** Entender que `header.right` = raíz del subárbol L (claves < key), `header.left` = raíz del subárbol R (claves > key). El reensamblaje (líneas 73-75) intercambia punteros atómicamente. Comentado en código.

### 5.2 Conteo Correcto de Comparaciones
**Problema:** En zig-zig/zag-zag se hacen **dos** comparaciones por iteración (key < t.key y key < t.left.key), pero en zig/zag simple solo una. El contador debía reflejar esto exactamente.

**Solución:** `self.comparisons += 1` antes de cada decisión de rama, y `+= 1` adicional dentro del `if key < t.left.key` / `if key > t.right.key`. Verificado con `test_rotations_counted` y `test_repeated_access_same_key` (2º acceso = 1 comparación).

### 5.3 Rotaciones en Inserción vs Búsqueda
**Problema:** La inserción llama a `_splay(key)` ANTES de crear el nodo nuevo. Si la clave ya existe, actualiza valor y retorna. Si no existe, crea nodo y lo enlaza. Las rotaciones ocurren solo en `_splay`, no en el enlace final.

**Solución:** Tests separan `test_rotations_counted` (durante insert de clave nueva que dispara zig-zig) de búsquedas puras.

### 5.4 Verificación Manual de Rotaciones
**Problema:** Difícil depurar visualmente qué rotación ocurre cuándo.

**Solución:** 
- Tests específicos por tipo: `test_zig_zig_no_height_increase`, `test_zig_zag_correct`, `test_zag_zig_correct`, `test_zag_zag_correct`
- CLI `splay_cli.py --demo` muestra log paso a paso
- Documento `docs/splay_ejemplo_manual.md` con diagramas ASCII

---

## 6. Verificación de Correctitud

| Comando | Qué verifica |
|---------|--------------|
| `python -m pytest tests/test_splay.py -v` | 25 tests: básicos, rotaciones, casos límite, adversariales |
| `python splay_cli.py --demo` | Instancia pequeña documentada, salida JSON reproducible |
| `python splay_cli.py --gen "n=1000 seed=42"` | Instancia aleatoria grande, verifica inorden ordenado |
| `python splay_cli.py --json ops.json` | Carga externa, útil para casos de prueba del docente |

---

## 7. Referencias

- Sleator, D. D., & Tarjan, R. E. (1985). *Self-Adjusting Binary Search Trees*. JACM 32(3), 652-686.
- Pseudocódigo adaptado de: *Data Structures and Algorithm Analysis* (Weiss), Cap. 12.
- Implementación de referencia: `trees/splay.py` líneas 36-98 (método `_splay` + `insert` + `search`).