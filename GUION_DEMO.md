# Guion de Demostración — Predefensa

**Duración estimada:** 15-20 minutos  
**Público:** Jurado evaluador (docente + pares)  
**Formato:** Demo en vivo + explicación técnica + preguntas individuales

---

## 1. Preparación (2 min antes)

```bash
# Terminal 1: Servidor web
cd Proyecto-Algoritmos-Avanzados
source .venv/bin/activate
PRODUCCION=0 python app.py
# Abrir http://localhost:5000 en navegador

# Terminal 2: CLI Splay
python splay_cli.py --arbol splay --demo

# Terminal 3: Benchmark
python benchmark.py --modo piloto
```

**Verificar:**
- [ ] Web carga en `/` (dashboard con lotes, bloques, selector árbol)
- [ ] QR generados en `qr/` (ejecutar `python generar_qr.py` si no existen)
- [ ] Móvil conectado a misma red para probar `/escanear`
- [ ] Tests pasan: `python -m pytest tests/ -x -q` → 145 passed

---

## 2. Guion Paso a Paso (12-15 min)

### 2.1. Introducción (1 min)
> "Este proyecto evalúa **BST, AVL y Splay Tree** como índice `lote → posiciones` en una blockchain de trazabilidad de productos de Cusco. La técnica central es el **Splay Tree**, que mueve la clave accedida a la raíz mediante splaying, explotando localidad temporal."

### 2.2. Explorador Web — Dashboard (2 min)
**Acciones:**
1. Mostrar `/`: resumen (bloques, lotes, dificultad, árbol actual, comparaciones)
2. Señalar **selector de árbol** (BST/AVL/Splay) → cambiar a AVL → reconstruye índice
3. Click en lote **CAFE-2026-0001** → historial completo (Cosecha → Secado → Empacado → Transporte)
4. Click en bloque #0 → detalle: hash, hash recalculado, enlace previo

**Puntos clave a mencionar:**
- Índice intercambiable en caliente (`/arbol/<tipo>`)
- Verificación visual: badge verde "Historial verificado"
- Hash recalculado coincide → integridad OK

### 2.3. Escáner QR (2 min)
**Acciones:**
1. Ir a `/escanear` en navegador del móvil (misma red)
2. Permitir cámara → apuntar a QR de **CAFE-2026-0001** (generado con `python generar_qr.py`)
2b. **Alternativa:** escribir código manual en input → "Buscar"
3. Redirige automático a `/lote/CAFE-2026-0001`

**Puntos clave:**
- `html5-qrcode` vía CDN (cámara nativa, sin app)
- Fallback manual si no hay cámara
- **Seguridad:** extrae solo código lote, valida regex + existencia, **nunca redirige a URL arbitraria**

### 2.4. Demo de Alteración (2 min)
**Solo si `DEMO_HABILITADO=1` (desarrollo) o explicar en prod:**
1. En `/` → click "simular alteración de un bloque" (`/demo/alterar`)
2. Ir a `/bloque/1` → muestra **"Cadena alterada"**, hash recalculado ≠ hash almacenado
3. Ir a `/lote/CAFE-2026-0001` → **"La cadena fue alterada"**
4. Click "restaurar" (`/demo/restaurar`) → cadena íntegra de nuevo

**Puntos clave:**
- Demuestra inmutabilidad detectada por hash + enlace previo
- En producción (`PRODUCCION=1`) `/demo/*` retorna 404

### 2.5. Carga Instancia Docente (1 min)
1. En `/` → formulario "Cargar instancia externa"
2. Subir `instancia_docente.json` (ejemplo con operaciones insert/search)
3. Reconstruye cadena + reconstruye índice con árbol actual

### 2.6. CLI Splay Tree (1 min)
```bash
python splay_cli.py --arbol splay --demo
```
**Mostrar salida JSON:** log de inserciones (root cambia cada insert), búsquedas (root = clave buscada), inorden ordenado.

### 2.7. Benchmark (1 min)
```bash
python benchmark.py --modo piloto --analizar
```
**Mostrar:** `resultados/tablas_piloto.md` + gráficos `resultados/comp_*.png`
**Destacar:** 96 mediciones, verificación OK, reproducibilidad OK.

### 2.8. Cierre (1 min)
> "Resultados clave: Splay solo supera a AVL cuando entropía H(Q) < 2.5 bits (patrones rafaga/80/20 extremo). En uniforme/zipf, AVL gana. Tests: 145 passed. Despliegue listo en PythonAnywhere (single worker, HTTPS, aviso demo)."

---

## 3. Preguntas Tipo Defensa (Preparadas)

### Preguntas Generales (para todos)
1. **¿Por qué Splay no usa recursión?** → Límite Python (~1000), top-down iterativo con header node evita stack overflow.
2. **¿Qué garantiza que los 3 árboles devuelvan mismo historial?** → Propiedad BST (inorden = claves ordenadas) + reconstrucción en orden cronológico insertando cada bloque.
3. **¿Por qué un solo worker en PythonAnywhere?** → Splay modifica árbol en cada `search`; múltiples workers tendrían copias independientes → se pierde localidad temporal.
4. **¿Qué valida `ultimo_hash`?** → Detecta borrado/reminado del último bloque (limitación conocida: validación interna no lo detecta).
5. **¿Por qué `sort_keys=True` en hash?** → Serialización canónica determinista: mismo dict → mismo hash sin importar orden de inserción.

---

## 4. Preguntas Individuales (Asignadas)

> **Instrucción:** Cada integrante responde **solo su pregunta asignada**. Tiempo: 1-2 min c/u.

### Integrante 1: Alvaro Ayte (Autor único - responde todas)

**P1. Splay vs AVL — Umbral de Entropía**
> "En sus resultados, Splay solo gana a AVL en patrón **rafaga** (entropía ~0.5-1.5 bits). ¿Cuál es el umbral empírico de entropía donde Splay deja de ser ventajoso y por qué?"
> **Respuesta esperada:** H(Q) ≲ 2.5 bits. Explicación: Splay compensa overhead rotaciones solo cuando pocas claves son muy frecuentes (entropía baja). Entropía alta = claves equiprobables → splaying no ayuda, solo overhead.

**P2. Método del Potencial en Splay**
> "Explique brevemente el método del potencial Φ(T) = Σ log₂ size(x) y cómo demuestra que el costo amortizado de Splay es O(log n)."
> **Respuesta esperada:** Φ mide "desorden". Splay reduce Φ al mover clave a raíz. Access Lemma: costo total ≤ m + 3 Σ log(n_i/s_i). Para m ≥ n: O(m log n) amortizado.

**P3. Overhead Python vs C++**
> "En sus gráficos, Splay tiene 2-10x más tiempo que AVL en patrón uniforme. ¿Cómo cambiaría esto en C++ y por qué?"
> **Respuesta esperada:** En Python cada rotación crea objetos (~50 asignaciones); en C++ son 3 asignaciones de punteros. Overhead 10-20x menor → umbral entropía se desplaza a valores más altos (Splay competitivo en más patrones).

**P4. Validación de Cadena — Limitación Último Bloque**
> "Su validación `estado_bloques()` no detecta si se elimina el último bloque. ¿Por qué y cómo lo mitiga `ultimo_hash`?"
> **Respuesta esperada:** No hay bloque siguiente que enlace al último → no hay inconsistencia detectable internamente. `ultimo_hash` expone hash final como referencia externa (log auditor, blockchain pública, papel) para detectar borrado/reminado.

**P5. Árbol de Merkle — Ventaja vs Recorrido Lineal**
> "¿Qué ventaja tiene el testigo de Merkle sobre recorrer la cadena completa para verificar un bloque?"
> **Respuesta esperada:** Verificación O(log n) hashes vs O(n) recorriendo enlaces `hash_previo`. Útil en light clients o cadenas grandes (1M+ bloques). Testigo = log₂(n) hashes hermanos.

---

## 5. Checklist Post-Demo

- [ ] Jurado vio: web, QR, alteración, CLI, benchmark, docs
- [ ] Preguntas individuales respondidas con claridad técnica
- [ ] Se mencionó: umbral entropía 2.5 bits, single worker, método potencial, último hash, Merkle O(log n)
- [ ] Se mostró: GitHub repo, rama `avance-arboles-v2`, 145 tests pasan
- [ ] Se entregó: README, manuales, informe LaTeX, matriz contribuciones, pendientes

---

## 6. Plan B (Si Falla Algo)

| Fallo | Plan B |
|-------|--------|
| Web no levanta | Mostrar screenshots en `docs/` + explicar arquitectura |
| QR no escanea | Usar input manual en `/escanear` |
| Benchmark tarda mucho | Mostrar `resultados/tablas_completo.md` ya generado |
| CLI falla | Mostrar `docs/splay_ejemplo_manual.md` (resuelto a mano) |
| Tests fallan | `python -m pytest tests/test_splay.py::TestSplayTree::test_splay_moves_key_to_root -v` (test clave) |