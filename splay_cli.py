#!/usr/bin/env python3
"""CLI para SplayTree: carga JSON, genera instancia o ejecuta demo interactiva.

Uso:
    python splay_cli.py --json operaciones.json
    python splay_cli.py --gen n=100 seed=42
    python splay_cli.py --demo
"""
import argparse
import json
import random
import sys
from typing import Any

from trees import SplayTree


def run_operations(tree: SplayTree, ops: list[dict]) -> dict[str, Any]:
    """Ejecuta lista de operaciones y devuelve estado final + log."""
    log = []
    for op in ops:
        tipo = op.get("op")
        if tipo == "insert":
            key = op["key"]
            value = op.get("value", key)
            tree.insert(key, value)
            log.append(f"INSERT {key} -> root={tree.root.key}")
        elif tipo == "search":
            key = op["key"]
            result = tree.search(key)
            log.append(f"SEARCH {key} -> {result} (root={tree.root.key if tree.root else None})")
        else:
            log.append(f"UNKNOWN op: {op}")
    return {
        "root": tree.root.key if tree.root else None,
        "height": tree.height(),
        "size": count_nodes(tree.root),
        "comparisons": tree.comparisons,
        "rotations": tree.rotations,
        "inorder": inorder(tree.root),
        "log": log,
    }


def count_nodes(node) -> int:
    if node is None:
        return 0
    return 1 + count_nodes(node.left) + count_nodes(node.right)


def inorder(node) -> list:
    if node is None:
        return []
    return inorder(node.left) + [node.key] + inorder(node.right)


def generate_instance(n: int, seed: int) -> list[dict]:
    """Genera n inserciones aleatorias + búsquedas intercaladas."""
    rng = random.Random(seed)
    ops = []
    keys = [f"K{rng.randrange(1000):04d}" for _ in range(n)]
    for k in keys:
        ops.append({"op": "insert", "key": k})
    # 30% búsquedas
    for _ in range(n // 3):
        ops.append({"op": "search", "key": rng.choice(keys)})
    return ops


def demo_instance() -> list[dict]:
    """Instancia pequeña resuelta a mano (ver documentación)."""
    return [
        {"op": "insert", "key": 50},
        {"op": "insert", "key": 30},
        {"op": "insert", "key": 70},
        {"op": "insert", "key": 20},
        {"op": "insert", "key": 40},
        {"op": "insert", "key": 60},
        {"op": "insert", "key": 80},
        {"op": "search", "key": 20},   # zig-zig
        {"op": "search", "key": 40},   # zig-zag
        {"op": "search", "key": 60},   # zag-zig
        {"op": "search", "key": 80},   # zag-zag
    ]


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--json", metavar="ARCHIVO", help="Cargar operaciones desde JSON")
    ap.add_argument("--gen", metavar="N=SEED", help="Generar instancia: n=100 seed=42")
    ap.add_argument("--demo", action="store_true", help="Ejecutar demo pequeño documentado")
    ap.add_argument("--output", "-o", metavar="ARCHIVO", help="Guardar resultado en JSON")
    args = ap.parse_args()

    tree = SplayTree()
    ops = []

    if args.json:
        with open(args.json, encoding="utf-8") as f:
            data = json.load(f)
        ops = data if isinstance(data, list) else data.get("operaciones", [])
    elif args.gen:
        # parse "n=100 seed=42"
        params = dict(p.split("=") for p in args.gen.split())
        n = int(params.get("n", 100))
        seed = int(params.get("seed", 42))
        ops = generate_instance(n, seed)
    elif args.demo:
        ops = demo_instance()
    else:
        ap.print_help()
        sys.exit(1)

    result = run_operations(tree, ops)

    print(json.dumps(result, indent=2, ensure_ascii=False))

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\nResultado guardado en {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()