# Análisis de Complejidad: BST, AVL, Splay Tree

## Resumen de Complejidades

| Operación | BST (promedio) | BST (peor caso) | AVL (peor caso) | Splay (amortizado) | Splay (peor caso) |
|-----------|----------------|-----------------|-----------------|--------------------|-------------------|
| **Búsqueda** | O(log n) | O(n) | O(log n) | O(log n) | O(n) |
| **Inserción** | O(log n) | O(n) | O(log n) | O(log n) | O(n) |
| **Espacio** | O(n) | O(n) | O(n) | O(n) | O(n) |

---

## 1. BST (Binary Search Tree)

### Promedio: O(log n)
- Claves insertadas en orden aleatorio → árbol aproximadamente balanceado
- Altura esperada ≈ 1.39 log₂ n

### Peor caso: O(n)
- Inserción ordenada (creciente/decreciente) → lista enlazada
- Altura = n, cada operación recorre n nodos

### Espacio: O(n)
- Un nodo por clave, punteros izquierdo/derecho

---

## 2. AVL (Adelson-Velsky & Landis)

### Peor caso: O(log n) garantizado
- Invariante: |altura(izq) - altura(der)| ≤ 1 en **todo** nodo
- Rotaciones simples/dobles tras cada inserción restauran balance
- Altura máxima ≤ 1.44 log₂(n + 2) - 1 ≈ 1.44 log₂ n

### Inserción: O(log n)
- Bajada recursiva O(log n) + rotaciones O(1) por nivel
- Máximo 2 rotaciones por inserción

### Espacio: O(n)
- Campo extra `height` por nodo (1 entero)

---

## 3. Splay Tree (Sleator & Tarjan, 1985)

### Peor caso (operación individual): O(n)
- Una sola búsqueda/inserción puede costar O(n) si el árbol es una lista
- Ejemplo: insertar 1..n ordenado, luego buscar 1 → zig-zig repetido

### Amortizado: O(log n) por operación
- **Cualquier secuencia de m operaciones** cuesta O(m log n) total
- Operaciones "caras" (O(n)) se compensan con muchas "baratas" (O(1))
- La clave accedida sube a la raíz → accesos futuros a la misma clave son O(1)

---

## Justificación del Amortizado O(log n): Método del Potencial

### Definición de Potencial Φ(T)
Para un árbol T con n nodos, definimos:
```
Φ(T) = Σ  log₂( size(x) )   para todo nodo x en T
```
donde `size(x)` = número de nodos en el subárbol con raíz en x (incluyendo x).

**Propiedades:**
- Φ(T) ≥ 0 siempre (tamaños ≥ 1 → log ≥ 0)
- Φ(T) = 0 solo si árbol vacío
- Φ(T) ≤ n log₂ n (máximo cuando árbol es una lista)

### Costo Amortizado
Para una operación con costo real `c` y cambio de potencial `ΔΦ = Φ(T') - Φ(T)`:
```
costo_amortizado = c + ΔΦ
```

### Análisis de Casos en Splay

#### Zig (rotación simple, 1 nivel)
- Costo real: 1 rotación + 2 comparaciones = O(1)
- Cambio de potencial: ΔΦ ≤ 1 + 3 log₂(size(p)) - 3 log₂(size(x)) (acotado)
- Amortizado: O(log n)

#### Zig-Zig (doble rotación misma dirección)
- Nodos involucrados: x (nieto), p (padre), g (abuelo)
- Tamaños: size(x) ≤ size(p) ≤ size(g)
- **Lema clave:** ΔΦ ≤ 3[log₂(size(g)) - log₂(size(x))] - 2
- Costo real: 2 rotaciones
- Amortizado: 2 + ΔΦ ≤ 3 log₂(size(g)/size(x)) ≤ 3 log₂ n

#### Zig-Zag (rotaciones direcciones opuestas)
- Análogo a zig-zig, mismo límite
- Amortizado: ≤ 3 log₂ n

### Teorema del Acceso (Access Lemma)
Para cualquier secuencia de m accesos en un árbol Splay con n nodos:
```
Costo_total ≤ m + Σ 3 log₂(n_i / s_i)
```
donde `n_i` = tamaño del árbol al i-ésimo acceso, `s_i` = tamaño del subárbol de la clave accedida.

**Corolario:** Si cada clave se accede al menos una vez, costo total = O((m + n) log n).
Para m ≥ n: **O(m log n) amortizado por operación**.

### Intuición
- El potencial Φ mide "desorden" del árbol: lista = potencial máximo, balanceado = mínimo
- Splay **reduce el potencial** al mover claves accedidas hacia la raíz
- Operaciones caras (mucha reestructuración) **pagan** reduciendo Φ drásticamente
- Operaciones baratas (clave ya en raíz) **ahorran** potencial para futuras operaciones caras

---

## Comparación Práctica (n = 100, 300 bloques, 2000 consultas)

| Métrica | BST | AVL | Splay |
|---------|-----|-----|-------|
| Altura (inserción ordenada) | 100 | 7 | 100 |
| Comparaciones/búsqueda (uniforme) | 50 | 7 | 15 |
| Comparaciones/búsqueda (80/20) | 50 | 7 | 5* |
| Rotaciones totales | 0 | 200 | 300 |

*Splay explota localidad temporal: 80% consultas a 20% claves → esas claves quedan en raíz.

---

## Conclusión

| Escenario | Recomendado |
|-----------|-------------|
| Inserciones aleatorias, sin patrón conocido | AVL (garantía O(log n)) |
| Consultas con fuerte localidad temporal (80/20, Zipf) | **Splay** (amortizado óptimo) |
| Simplicidad, solo inserciones, sin búsquedas repetidas | BST |
| Necesidad de cota estricta en tiempo real | AVL |
| Accesos offline conocidos de antemano | Optimal BST (Knuth DP) |

---

## Referencias

1. Sleator, D. D., & Tarjan, R. E. (1985). *Self-Adjusting Binary Search Trees*. JACM 32(3), 652-686.
2. Cormen, T. H., et al. (2009). *Introduction to Algorithms*, 3rd ed. Cap. 13 (AVL) y 17 (Análisis amortizado).
3. Weiss, M. A. (2013). *Data Structures and Algorithm Analysis in C++*, 4th ed. Cap. 4 (Splay trees).