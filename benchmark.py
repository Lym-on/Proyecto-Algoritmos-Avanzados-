"""Experimentos: Splay vs AVL vs BST como índice de la cadena de trazabilidad.

Diseño experimental:
  - Tamaños: n_lotes ∈ {100, 1000, 5000} (modo completo) / {100, 500} (piloto)
  - Órdenes de inserción: aleatorio, ordenado
  - Patrones de consulta: uniforme, 80_20, zipf, rafaga
  - Repeticiones por configuración: 2 (piloto) / 5 (completo)
  - Métricas: comparaciones, tiempo, altura, memoria estimada, rotaciones
  - Semillas controladas: SEMILLA_BASE + repetición
  - Formato salida: CSV + metadata

Uso:
    python benchmark.py --modo piloto      # rápido (segundos), verifica el procedimiento
    python benchmark.py --modo completo    # experimento definitivo (varios minutos)
    python benchmark.py --analizar         # genera tablas y gráficos desde CSV
"""
import argparse
import csv
import math
import os
import platform
import sys
import time
import tracemalloc
from datetime import datetime

try:
    import matplotlib
    matplotlib.use('Agg')  # Sin GUI
    import matplotlib.pyplot as plt
    MATPLOTLIB_OK = True
except ImportError:
    MATPLOTLIB_OK = False

from cadena import ARBOLES
from generador import PATRONES, ORDENES, generar_cadena, generar_consultas

CONFIG = {
    "piloto":   {"tamanos": [100, 500],         "repeticiones": 2, "consultas": 2000},
    "completo": {"tamanos": [100, 1000, 5000],  "repeticiones": 5, "consultas": 10000},
}
ETAPAS_POR_LOTE = 3
SEMILLA_BASE = 2026
CAMPOS = ["modo", "n_lotes", "n_bloques", "orden", "patron", "arbol", "repeticion", "semilla",
          "consultas", "comps_construccion", "comps_totales", "comps_por_consulta",
          "altura_inicial", "altura_final", "t_construccion_ms", "t_consultas_ms",
          "t_verificacion_cadena_ms", "errores", "rotaciones_construccion", "rotaciones_consultas",
          "memoria_pico_kb"]
CARPETA = "resultados"


def medir(indice, consultas, referencia):
    """Mide solo las consultas; la verificación contra la referencia va aparte."""
    indice.comparisons = 0
    rotaciones_antes = getattr(indice, 'rotations', 0)
    tracemalloc.start()
    t0 = time.perf_counter()
    for lote in consultas:
        indice.search(lote)
    t = (time.perf_counter() - t0) * 1000
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    comps = indice.comparisons
    altura_final = indice.height()
    rotaciones_despues = getattr(indice, 'rotations', 0)
    rotaciones = rotaciones_despues - rotaciones_antes
    errores = sum(1 for lote in consultas if indice.search(lote) != referencia[lote])
    return comps, altura_final, t, errores, rotaciones, peak / 1024  # KB


def ejecutar(modo, verbose=True):
    cfg = CONFIG[modo]
    filas = []
    for n in cfg["tamanos"]:
        for orden in ORDENES:
            for rep in range(cfg["repeticiones"]):
                semilla = SEMILLA_BASE + rep
                cadena, lotes, referencia = generar_cadena(n, ETAPAS_POR_LOTE, semilla, orden)
                t0 = time.perf_counter()
                cadena_valida = cadena.es_valida()
                t_verif = (time.perf_counter() - t0) * 1000
                assert cadena_valida, "la cadena generada debe ser válida"
                estaticos = {}      # BST y AVL no cambian al buscar: se construyen una vez
                for patron in PATRONES:
                    consultas = generar_consultas(lotes, patron, cfg["consultas"], semilla)
                    for tipo in ARBOLES:
                        if tipo in estaticos:
                            indice, comps_b, t_b, h0, rot_b = estaticos[tipo]
                        else:
                            t0 = time.perf_counter()
                            indice = cadena.reconstruir_indice(tipo)
                            t_b = (time.perf_counter() - t0) * 1000
                            comps_b, h0 = indice.comparisons, indice.height()
                            rot_b = getattr(indice, 'rotations', 0)
                            if tipo != "splay":
                                estaticos[tipo] = (indice, comps_b, t_b, h0, rot_b)
                        comps, h1, t_q, errores, rot_q, mem_peak = medir(indice, consultas, referencia)
                        filas.append({
                            "modo": modo, "n_lotes": n, "n_bloques": len(cadena.bloques),
                            "orden": orden, "patron": patron, "arbol": tipo,
                            "repeticion": rep, "semilla": semilla, "consultas": len(consultas),
                            "comps_construccion": comps_b, "comps_totales": comps,
                            "comps_por_consulta": round(comps / len(consultas), 4),
                            "altura_inicial": h0, "altura_final": h1,
                            "t_construccion_ms": round(t_b, 3), "t_consultas_ms": round(t_q, 3),
                            "t_verificacion_cadena_ms": round(t_verif, 3), "errores": errores,
                            "rotaciones_construccion": rot_b, "rotaciones_consultas": rot_q,
                            "memoria_pico_kb": round(mem_peak, 2),
                        })
                if verbose:
                    print(f"  n={n:<5} orden={orden:<9} rep={rep} listo", flush=True)
    return filas


def guardar(filas, modo):
    os.makedirs(CARPETA, exist_ok=True)
    ruta = os.path.join(CARPETA, f"crudo_{modo}.csv")
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows(filas)
    with open(os.path.join(CARPETA, f"entorno_{modo}.txt"), "w", encoding="utf-8") as f:
        f.write(f"fecha: {datetime.now().isoformat(timespec='seconds')}\n")
        f.write(f"python: {sys.version.split()[0]}\nsistema: {platform.platform()}\n")
        f.write(f"procesador: {platform.processor() or 'desconocido'}\n")
        f.write(f"configuracion: {CONFIG[modo]}\netapas_por_lote: {ETAPAS_POR_LOTE}\n")
        f.write(f"semilla_base: {SEMILLA_BASE}\n")
    return ruta


def verificar(filas):
    """Comprobaciones de corrección y coherencia. Devuelve lista de fallos."""
    fallos = []
    if any(f["errores"] != 0 for f in filas):
        fallos.append("hay consultas cuyo resultado no coincide con la referencia")
    if any(f["comps_por_consulta"] <= 0 for f in filas):
        fallos.append("comparaciones por consulta <= 0")
    for f in filas:
        if f["n_bloques"] != f["n_lotes"] * ETAPAS_POR_LOTE:
            fallos.append("número de bloques incoherente")
            break
    for f in filas:
        if f["arbol"] == "avl":
            cota = 1.4405 * math.log2(f["n_lotes"] + 2)
            if f["altura_inicial"] > cota + 1e-9:
                fallos.append(f"AVL supera la cota teórica de altura ({f['altura_inicial']} > {cota:.2f})")
                break
    for f in filas:
        if f["arbol"] == "bst" and f["orden"] == "ordenado" and f["altura_inicial"] != f["n_lotes"]:
            fallos.append("BST con inserción ordenada debería degenerar en lista (altura = n)")
            break
    return fallos


def huella(filas):
    """Columnas deterministas (no dependen del reloj) para comprobar reproducibilidad."""
    return [(f["n_lotes"], f["orden"], f["patron"], f["arbol"], f["repeticion"],
             f["comps_construccion"], f["comps_totales"], f["altura_inicial"], f["altura_final"])
            for f in filas]


def analizar_csv(modo="completo"):
    """Genera tablas Markdown y gráficos PNG desde los CSV crudos."""
    if not MATPLOTLIB_OK:
        print("matplotlib no disponible; solo generando tablas Markdown")
    ruta_csv = os.path.join(CARPETA, f"crudo_{modo}.csv")
    if not os.path.exists(ruta_csv):
        print(f"No existe {ruta_csv}. Ejecuta primero: python benchmark.py --modo {modo}")
        return
    filas = []
    with open(ruta_csv, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Convertir tipos
            for k in ["n_lotes", "n_bloques", "repeticion", "semilla", "consultas",
                      "comps_construccion", "comps_totales", "altura_inicial", "altura_final",
                      "errores", "rotaciones_construccion", "rotaciones_consultas"]:
                row[k] = int(row[k])
            for k in ["comps_por_consulta", "t_construccion_ms", "t_consultas_ms",
                      "t_verificacion_cadena_ms", "memoria_pico_kb"]:
                row[k] = float(row[k])
            filas.append(row)
    # Agrupar por (n_lotes, orden, patron, arbol) y promediar repeticiones
    from collections import defaultdict
    grupos = defaultdict(list)
    for f in filas:
        key = (f["n_lotes"], f["orden"], f["patron"], f["arbol"])
        grupos[key].append(f)
    # Tabla resumen Markdown
    md_path = os.path.join(CARPETA, f"tablas_{modo}.md")
    with open(md_path, "w", encoding="utf-8") as md:
        md.write(f"# Resultados experimentales — modo {modo}\n\n")
        md.write(f"Generado: {datetime.now().isoformat(timespec='seconds')}\n\n")
        md.write("| n_lotes | orden | patrón | árbol | comps/cons | altura | t_cons(ms) | rot/cons | mem(KB) |\n")
        md.write("|--------:|:-----:|:------:|:-----:|-----------:|-------:|-----------:|---------:|--------:|\n")
        for key in sorted(grupos.keys()):
            n, orden, patron, arbol = key
            vals = grupos[key]
            comps_prom = sum(v["comps_por_consulta"] for v in vals) / len(vals)
            altura_prom = sum(v["altura_final"] for v in vals) / len(vals)
            t_cons_prom = sum(v["t_consultas_ms"] for v in vals) / len(vals)
            rot_prom = sum(v["rotaciones_consultas"] for v in vals) / len(vals)
            mem_prom = sum(v["memoria_pico_kb"] for v in vals) / len(vals)
            md.write(f"| {n} | {orden} | {patron} | {arbol} | {comps_prom:.2f} | {altura_prom:.1f} | {t_cons_prom:.2f} | {rot_prom:.2f} | {mem_prom:.1f} |\n")
        print(f"Tabla Markdown guardada en {md_path}")
    # Gráficos si matplotlib disponible
    if MATPLOTLIB_OK:
        # Gráfico 1: comparaciones por consulta vs n_lotes (patrón uniforme, orden aleatorio)
        for patron in PATRONES:
            for orden in ORDENES:
                data = {arbol: [] for arbol in ARBOLES}
                for (n, o, p, arbol), vals in grupos.items():
                    if o == orden and p == patron:
                        comps_prom = sum(v["comps_por_consulta"] for v in vals) / len(vals)
                        data[arbol].append((n, comps_prom))
                if any(data.values()):
                    plt.figure(figsize=(8, 5))
                    for arbol in ARBOLES:
                        if data[arbol]:
                            xs, ys = zip(*sorted(data[arbol]))
                            plt.plot(xs, ys, marker='o', label=arbol.upper())
                    plt.xscale('log')
                    plt.yscale('log')
                    plt.xlabel('n_lotes (escala log)')
                    plt.ylabel('Comparaciones por consulta (escala log)')
                    plt.title(f'Patrón {patron} — orden {orden}')
                    plt.legend()
                    plt.grid(True, which='both', ls='--', alpha=0.5)
                    plt.tight_layout()
                    plt.savefig(os.path.join(CARPETA, f"comp_{patron}_{orden}_{modo}.png"), dpi=150)
                    plt.close()
        # Gráfico 2: altura vs n_lotes
        for patron in PATRONES:
            for orden in ORDENES:
                data = {arbol: [] for arbol in ARBOLES}
                for (n, o, p, arbol), vals in grupos.items():
                    if o == orden and p == patron:
                        altura_prom = sum(v["altura_final"] for v in vals) / len(vals)
                        data[arbol].append((n, altura_prom))
                if any(data.values()):
                    plt.figure(figsize=(8, 5))
                    for arbol in ARBOLES:
                        if data[arbol]:
                            xs, ys = zip(*sorted(data[arbol]))
                            plt.plot(xs, ys, marker='s', label=arbol.upper())
                    plt.xscale('log')
                    plt.xlabel('n_lotes (escala log)')
                    plt.ylabel('Altura final')
                    plt.title(f'Altura — patrón {patron}, orden {orden}')
                    plt.legend()
                    plt.grid(True, which='both', ls='--', alpha=0.5)
                    plt.tight_layout()
                    plt.savefig(os.path.join(CARPETA, f"altura_{patron}_{orden}_{modo}.png"), dpi=150)
                    plt.close()
        print(f"Gráficos guardados en {CARPETA}/")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--modo", choices=list(CONFIG), default="piloto", help="Modo de ejecución")
    ap.add_argument("--analizar", action="store_true", help="Generar tablas y gráficos desde CSV existentes")
    args = ap.parse_args()
    if args.analizar:
        analizar_csv(args.modo)
        return
    print(f"Modo {args.modo}: {CONFIG[args.modo]}")
    t0 = time.perf_counter()
    filas = ejecutar(args.modo)
    ruta = guardar(filas, args.modo)
    print(f"{len(filas)} mediciones guardadas en {ruta} ({time.perf_counter() - t0:.1f} s)")
    fallos = verificar(filas)
    print("Verificación de corrección y coherencia:", "OK" if not fallos else "FALLÓ")
    for f in fallos:
        print("  -", f)
    if args.modo == "piloto":
        print("Repitiendo el piloto para comprobar reproducibilidad...")
        repetido = ejecutar("piloto", verbose=False)
        igual = huella(filas) == huella(repetido)
        print("Reproducibilidad (mismas semillas -> mismas métricas):", "OK" if igual else "FALLÓ")
        if not igual:
            fallos.append("no reproducible")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
