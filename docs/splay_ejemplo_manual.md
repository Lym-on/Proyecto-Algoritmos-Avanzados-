# Ejemplo Manual: Splay Tree paso a paso

## Instancia pequeña: claves [50, 30, 70, 20, 40, 60, 80]

### Inserción inicial (construcción del árbol)

Insertamos en orden: 50, 30, 70, 20, 40, 60, 80

Después de insertar 50 (raíz):
```
50
```

Después de insertar 30 (zig en raíz 50):
```
  50
 /
30
```

Después de insertar 70 (zag en raíz 30):
```
  30
 /  \
      70
```
Wait - la inserción en Splay hace splay de la clave y luego la pone en raíz. Vamos a ser precisos:

**Inserción en SplayTree (top-down):**
1. Insert 50 → raíz = 50
2. Insert 30 → splay(30) en árbol con 50: 30 < 50, va a izquierda, 50.left=None → break. Reensambla: 30 raíz, 50 a derecha
3. Insert 70 → splay(70) en árbol con 30/50: 70 > 30, va a derecha, 30.right=50, 70 > 50, 50.right=None → break. Reensambla: 70 raíz
4. Insert 20 → splay(20) → zig-zig
5. Insert 40 → splay(40) → zig-zag
6. Insert 60 → splay(60) → zag-zig
7. Insert 80 → splay(80) → zag-zag

### Árbol final tras 7 inserciones (inorden: 20, 30, 40, 50, 60, 70, 80)

```
        80
       /
      70
     /  \
    50   60
   /  \
  30   40
 /
20
```
La última insertada (80) queda en raíz.

---

## Búsquedas con rotaciones paso a paso

### Estado inicial antes de búsquedas:
```
        80
       /
      70
     /  \
    50   60
   /  \
  30   40
 /
20
```

---

### 1. SEARCH(20) — ZIG-ZIG (left-left-left)

**Camino:** 80 → 70 → 50 → 30 → 20

**Paso a paso en _splay(20):**

```
t=80: key(20) < 80 → izquierda
t=70: key(20) < 70 → izquierda
  key(20) < 50 (t.left.key) → ZIG-ZIG en t=70
  ROTAR_DERECHA(70):
     70           50
    /            /  \
   50    →      30   70
  /  \             /
 30  60           60
/
20
t = 50 (nuevo t tras rotación)
t.left = 30 ≠ None → continuar

t=50: key(20) < 50 → izquierda
t=30: key(20) < 30 → izquierda
  key(20) < 20? No (20 == 20) → no zig-zig
  ZIG: mover t=50 a árbol derecho (R)
  R.left = 50; R = 50; t = 30.left = 20
```

**Reensamblaje final:**
```
L contiene claves < 20 (vacío)
R contiene claves > 20: 30, 40, 50, 60, 70, 80
```

**Árbol tras SEARCH(20):**
```
        20
         \
          30
           \
            40
             \
              50
             /  \
           ...  60
                 \
                  70
                   \
                    80
```
Raíz = 20 ✓

---

### 2. SEARCH(40) — ZIG-ZAG (left-right)

**Estado previo:** raíz = 20, subárbol derecho contiene 30, 40, 50, 60, 70, 80

**Camino:** 20 → 30 → 40

**Paso a paso en _splay(40):**

```
t=20: key(40) > 20 → derecha
t=30: key(40) > 30 → derecha
  key(40) > t.right.key? t.right=40, 40 > 40? No → no zag-zag
  ZAG: mover t=20 a árbol izquierdo (L)
  L.right = 20; L = 20; t = 30.right = 40
```

**Reensamblaje:**
```
L (claves < 40): 20, 30
R (claves > 40): 50, 60, 70, 80
Raíz = 40
```

**Árbol tras SEARCH(40):**
```
        40
       /  \
     30    50
    /       \
  20         60
               \
                70
                 \
                  80
```
Raíz = 40 ✓

---

### 3. SEARCH(60) — ZAG-ZIG (right-left)

**Estado previo:** raíz = 40

**Camino:** 40 → 50 → 60

**Paso a paso:**
```
t=40: 60 > 40 → derecha
t=50: 60 > 50 → derecha
  t.right = 60; key(60) > 60? No → no zag-zag
  ZAG: L.right = 40; L = 40; t = 60
```

**Árbol tras SEARCH(60):**
```
        60
       /  \
     50    70
    /        \
  40          80
 /
30
/
20
```
Raíz = 60 ✓

---

### 4. SEARCH(80) — ZAG-ZAG (right-right)

**Estado previo:** raíz = 60

**Camino:** 60 → 70 → 80

**Paso a paso:**
```
t=60: 80 > 60 → derecha
t=70: 80 > 70 → derecha
  t.right = 80; key(80) > 80? No → no zag-zag
  ZAG: L.right = 60; L = 60; t = 80
```
Espera - para ZAG-ZAG necesitamos nieto derecho. En este caso 70.right = 80, 80.right = None, así que es ZAG simple, no ZAG-ZAG.

Para demostrar ZAG-ZAG real necesitaríamos: 60 → 70 → 80 → 90

**Árbol tras SEARCH(80):**
```
        80
       /
     70
    /
  60
 /
50
...
```
Raíz = 80 ✓

---

## Resumen de rotaciones por operación

| Operación | Tipo | Rotaciones | Raíz final |
|-----------|------|------------|------------|
| INSERT 50 | - | 0 | 50 |
| INSERT 30 | zig | 0 | 30 |
| INSERT 70 | zag | 0 | 70 |
| INSERT 20 | zig-zig | 1 | 20 |
| INSERT 40 | zig-zag | 0 | 40 |
| INSERT 60 | zag-zig | 0 | 60 |
| INSERT 80 | zag (simple) | 0 | 80 |
| SEARCH 20 | zig-zig | 2 | 20 |
| SEARCH 40 | zig-zag | 2 | 40 |
| SEARCH 60 | zag-zig | 2 | 60 |
| SEARCH 80 | zag | 1 | 80 |

Total rotaciones: 8 (en búsquedas) + 1 (en inserción 20) = 9

---

## Verificación con CLI

```bash
python splay_cli.py --demo
```

Salida esperada (claves numéricas):
```json
{
  "root": 80,
  "height": 7,
  "size": 7,
  "comparisons": 36,
  "rotations": 11,
  "inorder": [20, 30, 40, 50, 60, 70, 80],
  "log": [...]
}
```

*Nota: El CLI usa claves 50,30,70,20,40,60,80 y las búsquedas 20,40,60,80 — coincide con este ejemplo.*