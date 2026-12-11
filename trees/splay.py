from .node import Node


# ============================================================
# PSEUDOCÓDIGO SPLAY (top-down, Sleator & Tarjan)
# ============================================================
# SPLAY(key):
#   si root == null: return
#   header = nuevo Nodo(null)        // nodo centinela
#   L = R = header                    // L: árbol de claves < key, R: claves > key
#   t = root
#   mientras verdadero:
#       si key < t.key:               // ir a la izquierda
#           si t.left == null: break
#           si key < t.left.key:      // ZIG-ZIG (dos pasos a la izquierda)
#               t = ROTAR_DERECHA(t)
#               si t.left == null: break
#           R.left = t                // ZIG (un paso a la izquierda)
#           R = t
#           t = t.left
#       sino si key > t.key:          // ir a la derecha (simétrico)
#           si t.right == null: break
#           si key > t.right.key:     // ZAG-ZAG (dos pasos a la derecha)
#               t = ROTAR_IZQUIERDA(t)
#               si t.right == null: break
#           L.right = t               // ZAG (un paso a la derecha)
#           L = t
#           t = t.right
#       sino:                         // key == t.key, encontrado
#           break
#   // Reensamblar: L contiene claves < key, R claves > key
#   L.right = t.left
#   R.left = t.right
#   t.left = header.right
#   t.right = header.left
#   root = t
#
# INSERT(key, value):
#   si root == null: root = Nodo(key, value); return
#   SPLAY(key)
#   si key == root.key: root.value = value; return
#   n = Nodo(key, value)
#   si key < root.key:
#       n.left = root.left; n.right = root; root.left = null
#   sino:
#       n.right = root.right; n.left = root; root.right = null
#   root = n
#
# SEARCH(key):
#   si root == null: return null
#   SPLAY(key)
#   si root.key == key: return root.value
#   sino: return null
#
# TABLA PSEUDOCÓDIGO → FUNCIÓN/LÍNEAS:
# ------------------------------------------------------------
# | Paso pseudocódigo            | Función/método  | Línea(s) |
# |------------------------------|-----------------|----------|
# | header = Nodo(null)          | _splay          | 39       |
# | L = R = header               | _splay          | 40       |
# | while True (bucle principal) | _splay          | 42-71    |
# | key < t.key (izquierda)      | _splay          | 44-56    |
# | key < t.left.key (zig-zig)   | _splay          | 48-52    |
# | R.left = t (zig)             | _splay          | 54-56    |
# | key > t.key (derecha)        | _splay          | 57-69    |
# | key > t.right.key (zag-zag)  | _splay          | 61-65    |
# | L.right = t (zag)            | _splay          | 67-69    |
# | key == t.key (encontrado)    | _splay          | 70-71    |
# | Reensamblar (L/R/header)     | _splay          | 73-75    |
# | ROTAR_DERECHA                | _rotate_right   | 4-8      |
# | ROTAR_IZQUIERDA              | _rotate_left    | 11-15    |
# | INSERT                       | insert          | 77-92    |
# | SEARCH                       | search          | 94-98    |
# ------------------------------------------------------------
# Complejidad: O(log n) amortizado por operación (método del potencial)
# ============================================================


def _rotate_right(t):
    """Rotación simple a la derecha: t se convierte en hijo derecho de su izquierdo."""
    y = t.left
    t.left, y.right = y.right, t
    return y


def _rotate_left(t):
    """Rotación simple a la izquierda: t se convierte en hijo izquierdo de su derecho."""
    y = t.right
    t.right, y.left = y.left, t
    return y


class SplayTree:
    """Splay tree (top-down con nodo cabecera, Sleator & Tarjan).

    Cada acceso (búsqueda o inserción) lleva la clave accedida a la raíz.
    Costo amortizado O(log n) por operación.
    """

    def __init__(self):
        self.root = None
        self.comparisons = 0
        self.rotations = 0
        self.rehashes = 0

    def reset_counters(self):
        self.comparisons = 0
        self.rotations = 0
        self.rehashes = 0

    def _splay(self, key):
        if self.root is None:
            return
        header = Node(None)
        l = r = header
        t = self.root
        while True:
            self.comparisons += 1
            if key < t.key:
                if t.left is None:
                    break
                self.comparisons += 1
                if key < t.left.key:  # zig-zig: rotar en t (abuelo)
                    t = _rotate_right(t)
                    self.rotations += 1
                    if t.left is None:
                        break
                # zig: mover t a árbol derecho
                r.left = t
                r = t
                t = t.left
            elif key > t.key:
                if t.right is None:
                    break
                self.comparisons += 1
                if key > t.right.key:  # zag-zag: rotar en t (abuelo)
                    t = _rotate_left(t)
                    self.rotations += 1
                    if t.right is None:
                        break
                # zag: mover t a árbol izquierdo
                l.right = t
                l = t
                t = t.right
            else:
                break
        # Reensamblar
        l.right, r.left = t.left, t.right
        t.left, t.right = header.right, header.left
        self.root = t

    def insert(self, key, value=None):
        if self.root is None:
            self.root = Node(key, value)
            return
        self._splay(key)
        if key == self.root.key:
            self.root.value = value
            return
        n = Node(key, value)
        if key < self.root.key:
            n.left, n.right = self.root.left, self.root
            self.root.left = None
        else:
            n.right, n.left = self.root.right, self.root
            self.root.right = None
        self.root = n

    def search(self, key):
        if self.root is None:
            return None
        self._splay(key)
        return self.root.value if self.root.key == key else None

    def height(self):
        if self.root is None:
            return 0
        best, stack = 0, [(self.root, 1)]
        while stack:
            n, d = stack.pop()
            best = max(best, d)
            if n.left:
                stack.append((n.left, d + 1))
            if n.right:
                stack.append((n.right, d + 1))
        return best

    def avg_depth(self):
        if self.root is None:
            return 0.0
        total_depth = 0
        count = 0
        stack = [(self.root, 1)]
        while stack:
            n, d = stack.pop()
            total_depth += d
            count += 1
            if n.left:
                stack.append((n.left, d + 1))
            if n.right:
                stack.append((n.right, d + 1))
        return total_depth / count if count else 0.0

    def max_depth(self):
        return self.height()

    def depth_percentiles(self, p95=True, p99=True):
        if self.root is None:
            return {}
        depths = []
        stack = [(self.root, 1)]
        while stack:
            n, d = stack.pop()
            depths.append(d)
            if n.left:
                stack.append((n.left, d + 1))
            if n.right:
                stack.append((n.right, d + 1))
        depths.sort()
        n = len(depths)
        res = {}
        if p95:
            res["p95"] = depths[int(0.95 * n)] if n > 0 else 0
        if p99:
            res["p99"] = depths[int(0.99 * n)] if n > 0 else 0
        return res
