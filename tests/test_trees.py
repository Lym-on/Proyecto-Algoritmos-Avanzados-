import random
import unittest

from blockchain import build_chain
from trees import AVL, BST, SplayTree


def inorder_keys(node):
    """Recorrido inorden iterativo: devuelve lista de claves ordenadas."""
    result, stack, curr = [], [], node
    while stack or curr:
        while curr:
            stack.append(curr)
            curr = curr.left
        curr = stack.pop()
        result.append(curr.key)
        curr = curr.right
    return result


def check_bst_property(node, min_val=float('-inf'), max_val=float('inf')):
    """Verifica propiedad BST recursivamente."""
    if node is None:
        return True
    if not (min_val < node.key < max_val):
        return False
    return (check_bst_property(node.left, min_val, node.key) and
            check_bst_property(node.right, node.key, max_val))


def check_avl_balance(node):
    """Verifica invariante de balance AVL: |alt(izq) - alt(der)| <= 1 para todos los nodos."""
    if node is None:
        return True, 0
    left_ok, left_h = check_avl_balance(node.left)
    right_ok, right_h = check_avl_balance(node.right)
    balanced = abs(left_h - right_h) <= 1
    return left_ok and right_ok and balanced, 1 + max(left_h, right_h)


class TestTrees(unittest.TestCase):
    ARBOLES = [BST, AVL, SplayTree]
    SEEDS = [1, 2, 42, 2026, 999]

    def check(self, cls):
        rng = random.Random(1)
        keys = rng.sample(range(10_000), 500)
        t = cls()
        for k in keys:
            t.insert(k, k * 2)
        for k in keys:
            self.assertEqual(t.search(k), k * 2)
        self.assertIsNone(t.search(-1))

    def test_bst(self):
        self.check(BST)

    def test_avl(self):
        self.check(AVL)

    def test_splay(self):
        self.check(SplayTree)

    def test_avl_balanced_on_sorted_input(self):
        t = AVL()
        for k in range(1024):
            t.insert(k)
        self.assertLessEqual(t.height(), 12)

    def test_splay_moves_key_to_root(self):
        t = SplayTree()
        for k in range(100):
            t.insert(k)
        t.search(42)
        self.assertEqual(t.root.key, 42)

    # ---------- INVARIANTES ----------
    def test_bst_property_after_random_inserts(self):
        """Árbol BST mantiene propiedad de orden tras inserciones aleatorias."""
        for cls in self.ARBOLES:
            for seed in self.SEEDS:
                with self.subTest(arbol=cls.__name__, seed=seed):
                    rng = random.Random(seed)
                    t = cls()
                    keys = rng.sample(range(10_000), 500)
                    for k in keys:
                        t.insert(k, k * 2)
                    self.assertTrue(check_bst_property(t.root),
                        f"{cls.__name__} viola propiedad BST con seed {seed}")

    def test_bst_property_after_searches(self):
        """Propiedad BST se mantiene tras búsquedas (splay no rompe orden)."""
        for cls in self.ARBOLES:
            for seed in self.SEEDS:
                with self.subTest(arbol=cls.__name__, seed=seed):
                    rng = random.Random(seed)
                    t = cls()
                    keys = rng.sample(range(1000), 200)
                    for k in keys:
                        t.insert(k, k * 2)
                    # Búsquedas intercaladas
                    for _ in range(100):
                        t.search(rng.choice(keys))
                    self.assertTrue(check_bst_property(t.root))

    def test_avl_balance_invariant(self):
        """Árbol AVL mantiene factor de balance |h_izq - h_der| <= 1 en todos los nodos."""
        for seed in self.SEEDS:
            rng = random.Random(seed)
            t = AVL()
            keys = rng.sample(range(10_000), 500)
            for k in keys:
                t.insert(k, k * 2)
            ok, _ = check_avl_balance(t.root)
            self.assertTrue(ok, f"AVL desbalanceado con seed {seed}")

    def test_avl_balance_sorted_input(self):
        """AVL se mantiene balanceado incluso con inserción ordenada (peor caso para BST)."""
        t = AVL()
        for k in range(1000):
            t.insert(k, k)
        ok, _ = check_avl_balance(t.root)
        self.assertTrue(ok)
        self.assertLessEqual(t.height(), 12)  # log2(1000) ~ 10, cota 1.44*log2(n+2)

    def test_splay_accessed_key_at_root(self):
        """Tras search/insert, la clave accedida sube a la raíz (propiedad splay)."""
        t = SplayTree()
        for k in range(1, 51):
            t.insert(k, k)
        for k in [10, 25, 40, 5, 30]:
            t.search(k)
            self.assertEqual(t.root.key, k, f"Clave {k} no subió a raíz tras search")

    def test_splay_inserted_key_at_root(self):
        """Clave recién insertada queda en la raíz."""
        t = SplayTree()
        for k in [50, 30, 70, 20, 40]:
            t.insert(k, k)
            self.assertEqual(t.root.key, k)

    # ---------- TESTS CONTRA REFERENCIA dict ----------
    def test_random_operations_against_dict(self):
        """Operaciones aleatorias mixtas: árbol vs dict (oráculo)."""
        for cls in self.ARBOLES:
            for seed in self.SEEDS:
                with self.subTest(arbol=cls.__name__, seed=seed):
                    rng = random.Random(seed)
                    t = cls()
                    ref = {}
                    for _ in range(500):
                        op = rng.choice(['insert', 'search'])
                        key = rng.randrange(200)
                        if op == 'insert':
                            t.insert(key, key * 10)
                            ref[key] = key * 10
                        else:
                            self.assertEqual(t.search(key), ref.get(key))
                    # Verificar inorden = claves ordenadas del dict
                    self.assertEqual(inorder_keys(t.root), sorted(ref.keys()))

    def test_insert_then_search_all_against_dict(self):
        """Inserción masiva seguida de búsquedas exhaustivas contra dict."""
        for cls in self.ARBOLES:
            for seed in self.SEEDS:
                with self.subTest(arbol=cls.__name__, seed=seed):
                    rng = random.Random(seed)
                    t = cls()
                    ref = {}
                    keys = [rng.randrange(1000) for _ in range(300)]
                    for k in keys:
                        t.insert(k, k * 10)
                        ref[k] = k * 10
                    for k in list(ref.keys()) + [-1, 9999, 500]:
                        self.assertEqual(t.search(k), ref.get(k),
                            f"Mismatch en {cls.__name__} seed {seed} key {k}")
                    self.assertEqual(inorder_keys(t.root), sorted(ref.keys()))

    def test_duplicate_keys_update_value(self):
        """Clave duplicada actualiza valor (semántica de diccionario)."""
        for cls in self.ARBOLES:
            with self.subTest(arbol=cls.__name__):
                t = cls()
                t.insert(5, 50)
                t.insert(5, 500)
                self.assertEqual(t.search(5), 500)
                self.assertEqual(inorder_keys(t.root), [5])

    # ---------- CASOS LÍMITE ----------
    def test_empty_tree(self):
        for cls in self.ARBOLES:
            with self.subTest(arbol=cls.__name__):
                t = cls()
                self.assertIsNone(t.search(1))
                self.assertEqual(t.height(), 0)
                self.assertEqual(inorder_keys(t.root), [])

    def test_single_node(self):
        for cls in self.ARBOLES:
            with self.subTest(arbol=cls.__name__):
                t = cls()
                t.insert(42, 420)
                self.assertEqual(t.search(42), 420)
                self.assertIsNone(t.search(99))
                self.assertEqual(t.height(), 1)
                self.assertEqual(inorder_keys(t.root), [42])

    def test_sorted_insertion_bst_degenerates(self):
        """BST se degrada a lista con inserción ordenada (altura = n)."""
        t = BST()
        for k in range(100):
            t.insert(k, k)
        self.assertEqual(t.height(), 100)

    def test_sorted_insertion_avl_balanced(self):
        """AVL se mantiene balanceado con inserción ordenada."""
        t = AVL()
        for k in range(100):
            t.insert(k, k)
        self.assertLessEqual(t.height(), 8)  # log2(100) < 7, cota 1.44*log2(102) ~ 10

    def test_reverse_sorted_insertion(self):
        """Inserción orden inverso: BST degenera, AVL balanceado, Splay funciona."""
        for cls in self.ARBOLES:
            with self.subTest(arbol=cls.__name__):
                t = cls()
                for k in range(100, 0, -1):
                    t.insert(k, k)
                self.assertEqual(inorder_keys(t.root), list(range(1, 101)))

    def test_large_scale_random(self):
        """Escala: 5000 operaciones aleatorias con semilla fija."""
        for cls in self.ARBOLES:
            for seed in [1, 42]:
                with self.subTest(arbol=cls.__name__, seed=seed):
                    rng = random.Random(seed)
                    t = cls()
                    ref = {}
                    for _ in range(5000):
                        op = rng.choice(['insert', 'search'])
                        key = rng.randrange(10000)
                        if op == 'insert':
                            t.insert(key, key * 10)
                            ref[key] = key * 10
                        else:
                            self.assertEqual(t.search(key), ref.get(key))
                    self.assertEqual(inorder_keys(t.root), sorted(ref.keys()))

    def test_adversarial_zigzag_insert(self):
        """Patrón zigzag: 1, n, 2, n-1, 3, n-2... fuerza reestructuración."""
        for cls in self.ARBOLES:
            with self.subTest(arbol=cls.__name__):
                t = cls()
                n = 100
                for i in range(1, n // 2 + 1):
                    t.insert(i, i)
                    t.insert(n - i + 1, n - i + 1)
                self.assertEqual(inorder_keys(t.root), list(range(1, n + 1)))
                self.assertTrue(check_bst_property(t.root))

    # ---------- REPRODUCIBILIDAD CON SEMILLA ----------
    def test_same_seed_same_tree_structure(self):
        """Misma semilla produce misma estructura de árbol (inorden idéntico)."""
        for cls in self.ARBOLES:
            for seed in self.SEEDS:
                with self.subTest(arbol=cls.__name__, seed=seed):
                    rng1 = random.Random(seed)
                    t1 = cls()
                    for _ in range(200):
                        t1.insert(rng1.randrange(1000), 1)
                    rng2 = random.Random(seed)
                    t2 = cls()
                    for _ in range(200):
                        t2.insert(rng2.randrange(1000), 1)
                    self.assertEqual(inorder_keys(t1.root), inorder_keys(t2.root))

    def test_different_seeds_different_structures(self):
        """Semillas distintas producen estructuras distintas (con alta probabilidad)."""
        t1, t2 = BST(), BST()
        rng1, rng2 = random.Random(1), random.Random(2)
        for _ in range(200):
            t1.insert(rng1.randrange(1000), 1)
            t2.insert(rng2.randrange(1000), 1)
        # Inorden puede coincidir por casualidad, pero estructura (altura) probablemente difiere
        self.assertNotEqual(t1.height(), t2.height())


class TestBlockchain(unittest.TestCase):
    def test_valid_and_tamper(self):
        bc = build_chain(n_blocks=5, tx_per_block=3, seed=1)
        self.assertTrue(bc.is_valid())
        bc.chain[2].transactions[0]["amount"] += 1
        self.assertFalse(bc.is_valid())

    def test_reproducible_transactions(self):
        a = build_chain(3, 3, seed=7)
        b = build_chain(3, 3, seed=7)
        self.assertEqual(
            [t["id"] for blk in a.chain for t in blk.transactions],
            [t["id"] for blk in b.chain for t in blk.transactions],
        )


if __name__ == "__main__":
    unittest.main()
