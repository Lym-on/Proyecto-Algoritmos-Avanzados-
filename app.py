"""Explorador web de la cadena de trazabilidad (estilo explorador de Bitcoin)."""
import json
import os
import re
from datetime import datetime

from flask import Flask, abort, redirect, render_template, request, url_for
from markupsafe import Markup, escape

from cadena import ARBOLES, Cadena
from datos import LOTES, cargar_demo

# Configuración por variables de entorno
PRODUCCION = os.getenv("PRODUCCION", "0") == "1"
DEMO_HABILITADO = os.getenv("DEMO_HABILITADO", "0") == "1"
BASE_URL = os.getenv("BASE_URL", "").rstrip("/")

app = Flask(__name__)
cadena = Cadena()
cargar_demo(cadena)
_original = {}
POR_PAGINA = 15
ARBOLES_DISPONIBLES = list(ARBOLES.keys())


# ---------- filtros de plantilla ----------
@app.template_filter("hash_corto")
def hash_corto(h):
    return h if len(h) <= 16 else f"{h[:10]}…{h[-6:]}"


@app.template_filter("hash_html")
def hash_html(h):
    """Hash completo con los ceros iniciales (prueba de trabajo) resaltados."""
    ceros = len(h) - len(h.lstrip("0"))
    return Markup(f'<span class="zeros">{"0" * ceros}</span>{escape(h[ceros:])}')


@app.template_filter("fecha")
def fecha(ts):
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")


@app.template_filter("json_bonito")
def json_bonito(d):
    return json.dumps(d, indent=2, ensure_ascii=False)


# ---------- utilidades ----------
def estados():
    """Estado visual de cada bloque: ok, malo (alterado) o afectado (posterior a uno alterado)."""
    base = cadena.estado_bloques()
    primero = next((i for i, (ok, _) in enumerate(base) if not ok), None)
    salida = []
    for i, (ok, motivo) in enumerate(base):
        if not ok:
            nivel = "malo"
        elif primero is not None and i > primero:
            nivel, motivo = "afectado", f"Posterior al bloque #{primero}, que fue alterado."
        else:
            nivel = "ok"
        salida.append({"nivel": nivel, "motivo": motivo})
    return salida, primero


def producto(codigo):
    info = LOTES.get(codigo)
    return info["producto"] if info else codigo


def resumen():
    lotes = {b.lote for b in cadena.bloques}
    est, primero = estados()
    return {
        "bloques": len(cadena.bloques),
        "lotes": len(lotes),
        "dificultad": cadena.dificultad,
        "valida": primero is None,
        "primero_malo": primero,
        "arbol": cadena.tipo_arbol,
        "comparaciones": cadena.indice.comparisons,
        "arboles_disponibles": ARBOLES_DISPONIBLES,
        "produccion": PRODUCCION,
    }


app.jinja_env.globals.update(producto=producto)


# ---------- rutas ----------
@app.route("/")
def inicio():
    est, _ = estados()
    ultimos = [(b, est[b.index]) for b in reversed(cadena.bloques[-10:])]
    return render_template("inicio.html", r=resumen(), ultimos=ultimos, lotes=LOTES)


@app.route("/cadena")
def ver_cadena():
    pagina = max(1, request.args.get("pagina", 1, type=int))
    est, _ = estados()
    todos = [(b, est[b.index]) for b in reversed(cadena.bloques)]
    total_pag = max(1, -(-len(todos) // POR_PAGINA))
    pagina = min(pagina, total_pag)
    corte = todos[(pagina - 1) * POR_PAGINA: pagina * POR_PAGINA]
    return render_template("cadena.html", r=resumen(), filas=corte, pagina=pagina, total_pag=total_pag)


@app.route("/buscar")
def buscar():
    q = request.args.get("q", "").strip()
    if q.isdigit():
        return redirect(url_for("ver_bloque", n=int(q)))
    if re.fullmatch(r"[0-9a-fA-F]{8,64}", q):
        for b in cadena.bloques:
            if b.hash.startswith(q.lower()):
                return redirect(url_for("ver_bloque", n=b.index))
    return redirect(url_for("ver_lote", codigo=q.upper()))


@app.route("/bloque/<int:n>")
def ver_bloque(n):
    if not 0 <= n < len(cadena.bloques):
        return render_template("no_encontrado.html", r=resumen(), que=f"bloque #{n}"), 404
    est, _ = estados()
    b = cadena.bloques[n]
    return render_template(
        "bloque.html", r=resumen(), b=b, e=est[n],
        recalculado=b.calcular_hash(),
        hay_siguiente=n + 1 < len(cadena.bloques),
    )


@app.route("/lote/<codigo>")
def ver_lote(codigo):
    etapas = cadena.historial(codigo)
    if not etapas:
        return render_template("no_encontrado.html", r=resumen(), que=f"lote «{codigo}»"), 404
    est, _ = estados()
    filas = [(b, est[b.index]) for b in etapas]
    ok = all(e["nivel"] == "ok" for _, e in filas) and resumen()["valida"]
    return render_template("lote.html", r=resumen(), codigo=codigo, nombre=producto(codigo),
                           filas=filas, ok=ok)


# ---------- solo para la demostración en clase ----------
def _demo_requerido():
    """Verifica que demo esté habilitado; en producción requiere DEMO_HABILITADO=1."""
    if PRODUCCION and not DEMO_HABILITADO:
        abort(404, description="Ruta de demostración deshabilitada en producción")


@app.route("/demo/alterar")
def alterar():
    _demo_requerido()
    bloque = cadena.bloques[1]
    # Guardar original solo si no existe para no perderlo en llamadas repetidas
    if 1 not in _original:
        _original[1] = dict(bloque.datos)
    bloque.datos["fecha"] = "1999-01-01"      # trampa
    return redirect(url_for("ver_bloque", n=1))


@app.route("/demo/restaurar")
def restaurar():
    _demo_requerido()
    if 1 in _original:
        cadena.bloques[1].datos.clear()
        cadena.bloques[1].datos.update(_original.pop(1))
    return redirect(url_for("inicio"))


# ---------- cambio de árbol de índice ----------
@app.route("/arbol/<tipo>")
def cambiar_arbol(tipo):
    """Cambia el tipo de árbol del índice y reconstruye el índice."""
    if tipo not in ARBOLES:
        return render_template("no_encontrado.html", r=resumen(),
                               que=f"tipo de árbol «{tipo}». Opciones: {ARBOLES_DISPONIBLES}"), 400
    try:
        cadena.reconstruir_indice(tipo)
    except Exception as e:
        return render_template("no_encontrado.html", r=resumen(),
                               que=f"error reconstruyendo índice: {e}"), 500
    return redirect(url_for("inicio"))


# ---------- cargar instancia externa (docente) ----------
@app.route("/cargar-instancia", methods=["POST"])
def cargar_instancia():
    """Carga una instancia JSON propuesta por el docente."""
    if "archivo" not in request.files:
        return render_template("no_encontrado.html", r=resumen(),
                               que="no se envió archivo"), 400
    f = request.files["archivo"]
    if f.filename == "":
        return render_template("no_encontrado.html", r=resumen(),
                               que="archivo vacío"), 400
    try:
        import json
        data = json.load(f.stream)
        if isinstance(data, list):
            ops = data
        elif isinstance(data, dict) and "operaciones" in data:
            ops = data["operaciones"]
        else:
            raise ValueError("JSON debe ser lista o dict con clave 'operaciones'")
        # Validar operaciones
        for i, op in enumerate(ops):
            if not isinstance(op, dict) or "op" not in op:
                raise ValueError(f"Operación {i}: debe ser dict con 'op'")
            if op["op"] not in ("insert", "search"):
                raise ValueError(f"Operación {i}: op debe ser 'insert' o 'search'")
            if "key" not in op:
                raise ValueError(f"Operación {i}: falta 'key'")
        # Recrear cadena y aplicar operaciones
        global cadena
        cadena = Cadena(dificultad=0, tipo_arbol=cadena.tipo_arbol)
        for op in ops:
            if op["op"] == "insert":
                cadena.registrar(op["key"], "Carga", op.get("value", {}))
            elif op["op"] == "search":
                cadena.historial(op["key"])
    except (json.JSONDecodeError, ValueError, KeyError) as e:
        return render_template("no_encontrado.html", r=resumen(),
                               que=f"instancia inválida: {e}"), 400
    return redirect(url_for("inicio"))


# ---------- escanear QR ----------
@app.route("/escanear")
def escanear():
    """Página para escanear código QR o ingresar código manualmente."""
    return render_template("escanear.html", r=resumen(), base_url=BASE_URL)


@app.route("/escanear/procesar", methods=["POST"])
def escanear_procesar():
    """Procesa el código escaneado (vía JSON) y redirige a /lote/<codigo>."""
    data = request.get_json(silent=True) or {}
    raw = (data.get("codigo") or request.form.get("codigo") or "").strip()
    if not raw:
        return {"ok": False, "error": "Código vacío"}, 400
    # Extraer solo el código de lote de una URL completa si viene del QR
    # Formatos esperados: "https://.../lote/CAFE-2026-0001" o "CAFE-2026-0001"
    codigo = raw
    if "/lote/" in raw:
        try:
            codigo = raw.split("/lote/")[-1].split("?")[0].split("#")[0]
        except Exception:
            pass
    codigo = codigo.upper().strip()
    # Validar formato básico
    if not re.fullmatch(r"[A-Z0-9]+(-[A-Z0-9]+)*", codigo):
        return {"ok": False, "error": "Formato de código inválido"}, 400
    # Verificar que existe en la cadena
    if not cadena.existe(codigo):
        return {"ok": False, "error": f"Lote {codigo} no encontrado en la cadena"}, 404
    return {"ok": True, "redirect": url_for("ver_lote", codigo=codigo)}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
