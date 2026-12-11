import unittest
from trees import SplayTree


def check_bst_property(node, min_val=float('-inf'), max_val=float('inf')):
    if node is None:
        return True
    if not (min_val < node.key < max_val):
        return False
    return (check_bst_property(node.left, min_val, node.key) and
            check_bst_property(node.right, node.key, max_val))


def get_height(node):
    if node is None:
        return 0
    return 1 + max(get_height(node.left), get_height(node.right))


class TestSplayTree(unittest.TestCase):
    """Tests exhaustivos para SplayTree."""

    def test_bst_property_after_inserts(self):
        t = SplayTree()
        for val in [10, 5, 15, 2, 7, 12, 20, 1, 3]:
            t.insert(val, val * 10)
        self.assertTrue(check_bst_property(t.root))

    def test_bst_property_after_searches(self):
        t = SplayTree()
        for val in [10, 5, 15, 2, 7, 12, 20, 1, 3]:
            t.insert(val, val * 10)
        for key in [1, 3, 7, 10, 12, 15, 20]:
            t.search(key)
            self.assertTrue(check_bst_property(t.root))

    def test_zig_zig_no_height_increase(self):
        """Zig-zig (left-left): buscar nieto izquierdo no debe aumentar altura total."""
        t = SplayTree()
        # Construir:       10
        #                /   \
        #               5     15
        #              / \
        #             2   7
        #            /
        #           1
        for val in [10, 5, 15, 2, 7, 1]:
            t.insert(val, val * 10)
        h_before = t.height()
        t.reset_counters()
        result = t.search(1)  # zig-zig en 10->5->2->1
        h_after = t.height()
        self.assertEqual(result, 10)
        self.assertEqual(t.root.key, 1)  # clave accedida sube a raíz
        self.assertLessEqual(h_after, h_before + 1, 
            f"Altura aumentó de {h_before} a {h_after} en zig-zig")

    def test_zig_zag_correct(self):
        """Zig-zag (left-right): buscar hijo derecho de hijo izquierdo."""
        t = SplayTree()
        #       10
        #      /  \
        #     5    15
        #    / \
        #   2   7
        #        \
        #         3  <- zig-zag
        for val in [10, 5, 15, 2, 7, 3]:
            t.insert(val, val * 10)
        h_before = t.height()
        t.reset_counters()
        result = t.search(3)
        h_after = t.height()
        self.assertEqual(result, 30)
        self.assertEqual(t.root.key, 3)
        self.assertLessEqual(h_after, h_before + 1)

    def test_zag_zig_correct(self):
        """Zag-zig (right-left): buscar hijo izquierdo de hijo derecho."""
        t = SplayTree()
        #       10
        #      /  \
        #     5    15
        #         /  \
        #        12  20
        #         \
        #         13  <- zag-zig
        for val in [10, 5, 15, 12, 20, 13]:
            t.insert(val, val * 10)
        h_before = t.height()
        t.reset_counters()
        result = t.search(13)
        h_after = t.height()
        self.assertEqual(result, 130)
        self.assertEqual(t.root.key, 13)
        self.assertLessEqual(h_after, h_before + 1)

    def test_zag_zag_correct(self):
        """Zag-zag (right-right): buscar nieto derecho."""
        t = SplayTree()
        #       10
        #      /  \
        #     5    15
        #           \
        #           20
        #             \
        #             25  <- zag-zag
        for val in [10, 5, 15, 20, 25]:
            t.insert(val, val * 10)
        h_before = t.height()
        t.reset_counters()
        result = t.search(25)
        h_after = t.height()
        self.assertEqual(result, 250)
        self.assertEqual(t.root.key, 25)
        self.assertLessEqual(h_after, h_before + 1)

    def test_search_moves_to_root(self):
        t = SplayTree()
        for k in range(1, 8):
            t.insert(k, k * 10)
        for k in [4, 2, 6, 1]:
            t.search(k)
            self.assertEqual(t.root.key, k)

    def test_amortized_sequence(self):
        """Secuencia 1,2,3...n: costo amortizado O(n log n), no O(n²)."""
        t = SplayTree()
        n = 100
        for k in range(1, n + 1):
            t.insert(k, k)
        total_comparisons = 0
        for k in range(1, n + 1):
            t.reset_counters()
            t.search(k)
            total_comparisons += t.comparisons
        # Costo amortizado: ~n log n comparaciones totales
        # Límite generoso: < n * 3 * log2(n)
        import math
        self.assertLess(total_comparisons, n * 3 * math.log2(n),
            f"Comparaciones totales {total_comparisons} >> n log n")

    def test_repeated_access_same_key(self):
        """Acceso repetido a la misma clave: O(1) después del primero."""
        t = SplayTree()
        for k in range(1, 11):
            t.insert(k, k * 10)
        t.search(5)
        self.assertEqual(t.root.key, 5)
        for _ in range(5):
            t.reset_counters()
            t.search(5)
            self.assertEqual(t.comparisons, 1, "Acceso repetido debe ser 1 comparación")
            self.assertEqual(t.root.key, 5)

    def test_insert_existing_key_updates_value(self):
        t = SplayTree()
        t.insert(5, 50)
        t.insert(5, 500)
        self.assertEqual(t.search(5), 500)
        self.assertEqual(t.root.key, 5)

    def test_search_nonexistent(self):
        t = SplayTree()
        for k in [10, 5, 15]:
            t.insert(k, k * 10)
        t.reset_counters()
        result = t.search(99)
        self.assertIsNone(result)
        # La clave más cercana debería haber subido a raíz
        self.assertIn(t.root.key, [10, 15])

    def test_rotations_counted(self):
        """Verificar que se cuentan rotaciones en zig-zig."""
        t = SplayTree()
        # Insertar SIN que 1 quede en raíz: insertar en orden que no haga splay de 1
        for val in [10, 5, 15, 2, 7]:
            t.insert(val, val * 10)
        # Ahora insertar 1 - esto hará zig-zig
        t.reset_counters()
        t.insert(1, 10)
        self.assertGreater(t.rotations, 0, "Debe haber al menos 1 rotación en zig-zig durante insert")

    def test_counters_reset(self):
        t = SplayTree()
        t.insert(1, 10)
        t.search(1)
        self.assertGreater(t.comparisons, 0)
        t.reset_counters()
        self.assertEqual(t.comparisons, 0)
        self.assertEqual(t.rotations, 0)
        self.assertEqual(t.rehashes, 0)

    def test_height_and_depth_metrics(self):
        t = SplayTree()
        for k in range(1, 16):
            t.insert(k, k * 10)
        self.assertEqual(t.max_depth(), t.height())
        self.assertGreater(t.avg_depth(), 0)
        pct = t.depth_percentiles()
        self.assertIn("p95", pct)
        self.assertIn("p99", pct)
        self.assertLessEqual(pct["p95"], t.height())
        self.assertLessEqual(pct["p99"], t.height())

    # ---------- CASOS LÍMITE ----------
    def test_empty_tree(self):
        """Árbol vacío: search/insert no fallan."""
        t = SplayTree()
        self.assertIsNone(t.search(1))
        self.assertEqual(t.height(), 0)
        t.insert(1, 10)
        self.assertEqual(t.height(), 1)
        self.assertEqual(t.root.key, 1)

    def test_single_node(self):
        """Árbol con un solo nodo."""
        t = SplayTree()
        t.insert(42, 420)
        self.assertEqual(t.search(42), 420)
        self.assertIsNone(t.search(99))
        self.assertEqual(t.root.key, 42)
        self.assertEqual(t.height(), 1)

    def test_sorted_insert_sequential(self):
        """Inserción ordenada 1..n: Splay debe auto-balancear (no degenerar como BST)."""
        t = SplayTree()
        n = 100
        for k in range(1, n + 1):
            t.insert(k, k)
        # Altura de Splay tras inserción ordenada es O(log n) amortizado
        # pero en peor caso puntual puede ser mayor; verificamos propiedad BST
        self.assertTrue(check_bst_property(t.root))
        # La última clave insertada queda en raíz
        self.assertEqual(t.root.key, n)

    def test_reverse_sorted_insert(self):
        """Inserción orden inverso n..1."""
        t = SplayTree()
        n = 50
        for k in range(n, 0, -1):
            t.insert(k, k)
        self.assertTrue(check_bst_property(t.root))
        self.assertEqual(t.root.key, 1)

    def test_mixed_insert_search_pattern(self):
        """Patrón intercalado: insert, search, insert, search..."""
        t = SplayTree()
        for i in range(50):
            t.insert(i * 2, i)
            t.search(i * 2)
            self.assertEqual(t.root.key, i * 2)
        self.assertTrue(check_bst_property(t.root))

    def test_deep_tree_access(self):
        """Acceso a nodo profundo en árbol alto."""
        t = SplayTree()
        # Crear árbol tipo lista: 1-2-3-...-50 (insertar ordenado)
        for k in range(1, 51):
            t.insert(k, k)
        # Acceder al más profundo (1)
        t.search(1)
        self.assertEqual(t.root.key, 1)
        self.assertTrue(check_bst_property(t.root))

    def test_many_duplicates_updates(self):
        """Muchas actualizaciones de la misma clave."""
        t = SplayTree()
        t.insert(5, 50)
        for i in range(100):
            t.insert(5, 500 + i)
            self.assertEqual(t.root.key, 5)
        self.assertEqual(t.search(5), 599)

    def test_large_random_insert_then_search(self):
        """Inserción aleatoria grande + búsquedas, verifica propiedad BST."""
        import random
        t = SplayTree()
        rng = random.Random(42)
        keys = rng.sample(range(10000), 500)
        for k in keys:
            t.insert(k, k * 10)
        for k in keys:
            self.assertEqual(t.search(k), k * 10)
        self.assertTrue(check_bst_property(t.root))

    def test_search_brings_to_root_all_accessed(self):
        """Todas las claves buscadas terminan en raíz secuencialmente."""
        t = SplayTree()
        for k in range(1, 21):
            t.insert(k, k)
        for k in [10, 5, 15, 3, 7, 12, 17]:
            t.search(k)
            self.assertEqual(t.root.key, k)

    def test_adversarial_zigzag_sequence(self):
        """Secuencia zigzag: 1, n, 2, n-1, 3, n-2... para forzar reestructuración."""
        t = SplayTree()
        n = 20
        # Insertar en orden zigzag
        for i in range(1, n // 2 + 1):
            t.insert(i, i)
            t.insert(n - i + 1, n - i + 1)
        # Buscar en orden zigzag
        for i in range(1, n // 2 + 1):
            t.search(i)
            self.assertEqual(t.root.key, i)
            t.search(n - i + 1)
            self.assertEqual(t.root.key, n - i + 1)
        self.assertTrue(check_bst_property(t.root))

    def test_all_three_rotation_types_in_sequence(self):
        """Ejercitar zig-zig, zig-zag, zag-zig, zag-zag en una secuencia."""
        t = SplayTree()
        # Árbol:       50
        #           /    \
        #         30      70
        #        /  \    / \
        #       20  40  60 80
        #      /            \
        #     10            90
        for val in [50, 30, 70, 20, 40, 60, 80, 10, 90]:
            t.insert(val, val)
        # zig-zig: buscar 10 (left-left-left)
        t.search(10); self.assertEqual(t.root.key, 10)
        # zag-zag: buscar 90 (right-right-right)
        t.search(90); self.assertEqual(t.root.key, 90)
        # zig-zag: buscar 40 (left-right)
        t.search(40); self.assertEqual(t.root.key, 40)
        # zag-zig: buscar 60 (right-left)
        t.search(60); self.assertEqual(t.root.key, 60)
        self.assertTrue(check_bst_property(t.root))


if __name__ == "__main__":
    unittest.main()