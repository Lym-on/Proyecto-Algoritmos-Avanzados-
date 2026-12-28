# Limitaciones, Variables No Controladas y Amenazas a la Validez

## 1. Limitaciones del Diseño Experimental

### 1.1 Alcance del Problema (Trazabilidad Cusco)
- **Dominio específico**: Índice `lote → [posiciones]` en blockchain append-only
- **No generaliza a**: diccionarios con eliminaciones, actualizaciones arbitrarias, consultas de rango, o join
- **Tamaños probados**: n ∈ {100, 1000, 5000} lotes (300-15000 bloques). No se probó n > 10000

### 1.2 Implementación en Python
| Aspecto | Limitación | Impacto |
|---------|------------|---------|
| **Overhead de objetos** | Cada nodo = objeto Python + dict `__dict__` | Tiempos absolutos no comparables con C/C++/Rust |
| **GIL (Global Interpreter Lock)** | Un solo hilo real | No evalúa concurrencia |
| **GC no determinista** | `tracemalloc` + GC pueden afectar memoria pico | Métricas de memoria solo orientativas |
| **Rotaciones = asignaciones** | Crean nuevos objetos, no mutan in-place | Overhead de rotaciones inflado vs lenguajes de sistema |

### 1.3 Patrones de Consulta Sintéticos
- **Uniforme, 80/20, Zipf, Rafaga** son modelos teóricos, no traces reales de trazabilidad
- **Entropía controlada** artificialmente; datos reales pueden tener patrones mixtos
- **No hay consultas adaptativas** (donde q_i+1 depende de resultado de q_i)

### 1.4 Parámetros Fijos
| Parámetro | Valor | Justificación |
|-----------|-------|---------------|
| `ETAPAS_POR_LOTE` | 3 | Fijo en experimentos; real varía por producto |
| `SEMILLA_BASE` | 2026 | Arbitraria; resultados dependen de esta semilla |
| `ZIPF_S` | 1.1 | Valor típico; α ∈ [0.5, 2.0] no explorado exhaustivamente |
| `FRACCION_CALIENTE` | 0.2 | 80/20 clásico; real puede ser 90/10 o 99/1 |
| `DIFICULTAD` | 0 (experimentos) / 2 (demo) | PoW desactivado en benchmarks para aislar árbol |

---

## 2. Variables No Controladas

| Variable | Por qué no se controló | Efecto Potencial |
|----------|------------------------|------------------|
| **Versión Python** | 3.12.3 fija en entorno | Diferentes versiones cambian dict hash, GC |
| **Hardware CPU** | No reportado (plataforma genérica) | Tiempos absolutos no portables |
| **Caché L1/L2/L3** | No controlado | Afecta tiempo real; comparaciones no |
| **Estado GC** | `tracemalloc` + GC automático | Pico memoria variable entre réplicas |
| **Orden de claves en dict** | Python 3.7+ preserva inserción | Afecta `json.dumps(sort_keys=True)` determinismo |
| **Semilla de `random`** | `random.Random(f"cadena-{semilla}")` | Determinista por diseño, pero implementación interna opaca |

---

## 3. Amenazas a la Validez

### 3.1 Validez Interna (¿Mide lo que dice medir?)

| Amenaza | Descripción | Mitigación |
|---------|-------------|------------|
| **Confusión comparaciones vs tiempo** | Paper usa comparaciones como proxy de costo; Python time incluye overhead | Reportar ambas; análisis principal en comparaciones (invariante) |
| **Efecto de calentamiento (warm-up)** | Primera corrida incluye importación, JIT, caché frío | Piloto descarta primera medición; 5 repeticiones en completo |
| **Sesgo de semilla** | `SEMILLA_BASE=2026` única; resultados dependen de esta elección | 5 repeticiones con semillas consecutivas (2026..2030) |
| **Métrica de rotaciones en Splay** | Cuenta rotaciones simples; zig-zig = 2, zig-zag = 2 | Consistente con Sleator & Tarjan |
| **Verificación de corrección solo al final** | `verificar()` comprueba errores tras todas las consultas | Índice Splay muta durante consultas; error detectado al final |

### 3.2 Validez Externa (¿Generaliza a otros contextos?)

| Amenaza | Descripción | Alcance |
|---------|-------------|---------|
| **Solo trazabilidad Cusco** | Lotes, etapas, blockchain append-only | No aplica a: DB relacionales, índices secundarios, OLAP |
| **Tamaños pequeños** | n ≤ 5000 | Comportamiento en n=1M+ desconocido (profundidad recursión, memoria) |
| **Solo 3 árboles** | BST, AVL, Splay | Falta: Red-Black, Treap, B-tree, Skip-list, Optimal BST |
| **Python only** | Overhead alto, GIL | C/C++/Rust/Go tendrían ratios distintos (rotaciones más baratas) |
| **Patrones sintéticos** | No traces reales de trazabilidad | Validez ecológica limitada |

### 3.3 Validez de Construcción (¿Operacionaliza bien los constructos?)

| Constructo | Operacionalización | Riesgo |
|------------|-------------------|--------|
| "Costo de búsqueda" | `comparisons` (int) | ✅ Bien definido, invariante |
| "Localidad temporal" | Parámetros `rafaga` / `80_20` | ⚠️ Modelo simplificado |
| "Balance del árbol" | `height()`, `check_avl_balance()` | ✅ Verificado en tests |
| "Reproducibilidad" | `huella()` columnas deterministas | ✅ Verificado en test y piloto |

---

## 4. Sesgos Conocidos en Resultados

### 4.1 Sesgo a Favor de AVL
- AVL no hace rotaciones en búsquedas → overhead 0 en consultas
- Splay hace rotaciones en **cada** búsqueda → overhead visible en Python
- En C++ con punteros, rotaciones son ~3 asignaciones vs ~50 en Python

### 4.2 Sesgo Contra Splay en Patrones Uniformes
- Uniforme = entropía máxima = peor caso para splaying
- Datos reales de trazabilidad **tienen localidad** (lotes recientes consultados más seguido)
- Experimento no incluye patrón "reciente" (últimos 10 lotes = 80% consultas)

### 4.3 Sesgo de Tamaño
- n=5000 es pequeño para ver ventaja asintótica de Splay (amortizado brilla en secuencias largas)
- Secuencia de 10000 consultas: Splay total comps = O(m log n) ≈ 10000·12 = 120k
- AVL total comps = m·log n ≈ 10000·12 = 120k (similar en uniforme)
- Diferencia real emerge en m >> n con localidad

---

## 5. Recomendaciones para Trabajos Futuros

| Mejora | Prioridad | Esfuerzo |
|--------|-----------|----------|
| Implementar en C/Rust para medir tiempos reales sin overhead Python | Alta | Medio |
| Traces reales de consultas de trazabilidad (logs de producción) | Alta | Alto (requiere datos) |
| Añadir Red-Black, Treap, B-tree, Skip-list a benchmark | Media | Bajo |
| Explorar α ∈ [0.5, 2.0] para Zipf sistemáticamente | Media | Bajo |
| Probar n ∈ [10k, 100k, 1M] para ver crossover asintótico | Media | Alto (memoria) |
| Consultas adaptativas (q_i+1 = f(resultado q_i)) | Baja | Medio |
| Análisis de sensibilidad a SEMILLA_BASE | Baja | Bajo |

---

## 6. Declaración de Validez Final

> **Los resultados experimentales son válidos para el alcance definido**: comparación de BST, AVL y Splay como índice `lote→posiciones` en blockchain de trazabilidad con patrones sintéticos controlados, implementados en Python 3.12, para n ≤ 5000.
>
> **No son válidos para**: inferir rendimiento absoluto en producción, generalizar a otros dominios/languages, o decidir arquitectura sin validar con traces reales.
>
> **La conclusión principal robusta**: **Splay solo supera a AVL cuando la entropía de consultas H(Q) < 2.5 bits** (patrones rafaga/80_20 extremos). En todos los demás casos (uniforme, zipf, 80/20 con n grande), AVL es superior en comparaciones y tiempo.

---

## 7. Checklist de Validez (Autoevaluación)

| Criterio | Cumple | Evidencia |
|----------|--------|-----------|
| Variables controladas (semilla, orden, patrón, tamaño) | ✅ | `generador.py`, `benchmark.py` |
| Réplicas múltiples (5 en completo) | ✅ | `repeticiones: 5` |
| Verificación de corrección automática | ✅ | `verificar()` en benchmark |
| Reproducibilidad determinista | ✅ | `huella()` + test `same_seed_same_sequence` |
| Métricas invariantes de máquina (comparaciones) | ✅ | Análisis principal usa comps |
| Reportar tanto comparaciones como tiempo | ✅ | CSV incluye ambos |
| Documentar limitaciones explícitamente | ✅ | Este documento |
| Código y datos disponibles | ✅ | Repo GitHub + CSV/gráficos generados |