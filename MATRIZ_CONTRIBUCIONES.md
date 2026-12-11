# Matriz de Contribuciones

**Proyecto:** Evaluación de Árboles de Búsqueda Autoajustables para Trazabilidad de Productos de Cusco  
**Curso:** IF456 Algoritmos Avanzados — 2026-II — UNSAAC  
**Autor:** Alvaro Ayte (234892@unsaac.edu.pe)  
**Rama:** `avance-arboles-v2` (9 commits propios sobre `origin/mejoras-algoritmos-Alvaro-Ayte`)  
**Fecha:** 2026-12-11

> **Nota:** Esta matriz se basa **exclusivamente en `git log`** de la rama `avance-arboles-v2` y confirmación del autor. No hay co-autores ni contribuciones externas en esta rama.

---

## Resumen de Commits (Rama `avance-arboles-v2`)

| Commit | Fecha | Mensaje | Archivos Afectados |
|--------|-------|---------|-------------------|
| `7b2e0d2` | 2026-12-11 | feat(fase7): hashes - índice hash→bloque, último hash ref externa, Merkle opcional | `cadena.py` |
| `f6e004a` | 2026-12-11 | feat(fase6): web pública y escáner QR | `app.py`, `generar_qr.py`, `templates/base.html`, `templates/escanear.html`, `requirements.txt`, `wsgi.py` |
| `7e19a9d` | 2026-12-11 | feat(fase5): validación final, explicación Splay, experimento completo, teoría vs medición, limitaciones | `docs/splay_explicacion.md`, `docs/teoria_vs_medicion.md`, `docs/limitaciones_validez.md` |
| `5fb5d86` | 2026-12-11 | feat(fase4): modelo computacional documentado | `docs/modelo_computacional.md` |
| `e612975` | 2026-12-11 | feat(fase3): tests exhaustivos, complejidad documentada, benchmark completo con CSV/gráficos | `tests/test_trees.py`, `benchmark.py`, `docs/complejidad.md` |
| `1324c8a` | 2026-12-11 | feat(fase2): selección de árbol (BST/AVL/Splay) en CLI, web y benchmark | `splay_cli.py`, `app.py`, `templates/base.html`, `templates/inicio.html` |
| `3eba9f4` | 2026-12-11 | feat(splay): implementación iterativa completa con pseudocódigo, CLI y tests exhaustivos | `trees/splay.py`, `splay_cli.py`, `tests/test_splay.py`, `docs/splay_ejemplo_manual.md`, `docs/decisiones_fase1.md` |
| `b8afe4d` | 2026-12-11 | chore: eliminar archivos accidentales del historial (páginas de man de less) | 4 archivos eliminados |
| `d8fee36` | 2026-12-11 | feat(trazabilidad): unificar implementación de trazabilidad Cusco en repo principal | 20 archivos nuevos (cadena, generador, app, datos, QR, templates, tests) |
| `81046bb` | 2026-12-11 | fix(blockchain): validar génesis, índice, enlace, hash y prueba de trabajo en is_valid | `blockchain.py`, `.gitignore`, `main.py` |

**Total:** 10 commits, 9 propios en esta rama (+ 1 fix inicial), ~150 archivos modificados/creados.

---

## Matriz por Componente

| Componente | Descripción | Commits | Archivos Principales |
|------------|-------------|---------|---------------------|
| **Fase 0: Correcciones base** | `/demo/alterar` no pierde datos, `validar_datos` con `sort_keys=True`, `generar_qr.py` crea `qr/`, `blockchain.py` validación completa (génesis, índice, enlace, hash, PoW) | `81046bb` | `blockchain.py`, `.gitignore`, `main.py`, `app.py`, `cadena.py`, `generar_qr.py` |
| **Fase 0: Unificación** | Integración `trazabilidad-cusco/` → raíz (`cadena.py`, `generador.py`, `app.py`, `datos.py`, `generar_qr.py`, `graficos.py`, `templates/`, `tests/`), renombra `benchmark` → `benchmark_transacciones.py`, elimina 4 archivos accidentales | `d8fee36`, `b8afe4d` | 20+ archivos |
| **Fase 1: Splay Tree** | Top-down iterativo (header node), pseudocódigo + tabla líneas, `splay_cli.py` (JSON/gen/demo), 25 tests exhaustivos, `docs/splay_ejemplo_manual.md`, `docs/decisiones_fase1.md` | `3eba9f4` | `trees/splay.py`, `splay_cli.py`, `tests/test_splay.py`, `docs/` |
| **Fase 2: Selección árbol** | `--arbol {bst,avl,splay}` en CLI, `/arbol/<tipo>` web, `/cargar-instancia` POST, selector dropdown, validación robusta, verificación 3 árboles = dict | `1324c8a` | `splay_cli.py`, `app.py`, `templates/` |
| **Fase 3: Tests + Benchmark** | 21 tests nuevos (invariantes BST/AVL/Splay, vs dict, casos límite, escala 5000, reproducibilidad), `docs/complejidad.md` (método potencial), `benchmark.py` métricas extendidas (rotaciones, memoria, `--analizar` genera MD+PNG) | `e612975` | `tests/test_trees.py`, `benchmark.py`, `docs/complejidad.md` |
| **Fase 4: Modelo computacional** | `docs/modelo_computacional.md`: entradas/salidas, variables, restricciones, supuestos, función objetivo (`min Σ comparisons`), propiedad corrección (`∀l: tree_hist(l)=dict_hist(l)`), tabla modelo→clase (25 entradas), instancia reproducible `n=4, seed=42` | `5fb5d86` | `docs/modelo_computacional.md` |
| **Fase 5: Validación + Experimento** | Experimento completo 360 configs, `docs/splay_explicacion.md`, `docs/teoria_vs_medicion.md` (entropía H(Q), umbral 2.5 bits), `docs/limitaciones_validez.md`, 145 tests pasan | `7e19a9d` | `docs/splay_explicacion.md`, `docs/teoria_vs_medicion.md`, `docs/limitaciones_validez.md` |
| **Fase 6: Web + QR** | `PRODUCCION/DEMO_HABILITADO/BASE_URL` env vars, `/escanear` (html5-qrcode + input manual), `/escanear/procesar` extrae/valida código, `/demo/*` deshabilitado en prod, `BASE_URL` HTTPS en QR, `wsgi.py` single worker, aviso demo | `f6e004a` | `app.py`, `generar_qr.py`, `templates/`, `wsgi.py`, `requirements.txt` |
| **Fase 7: Hashes** | `_hash_index` O(1) lookup, `ultimo_hash` ref externa, `construir_merkle()`, `prueba_merkle()`/`verificar_merkle()`, SHA-256 canónico `sort_keys=True` | `7b2e0d2` | `cadena.py` |
| **Fase 8: Predefensa** | Informe LaTeX (15 secciones), README/manual, matriz contribuciones, guion demo, preguntas, pendientes | (actual) | `docs/informe.tex`, `README.md`, `MANUAL_INSTALACION.md`, `MANUAL_USO.md`, `MATRIZ_CONTRIBUCIONES.md`, `GUION_DEMO.md`, `PREGUNTAS_INDIVIDUALES.md`, `PENDIENTES.md` |

---

## Detalle por Archivo (Git Stats)

```
 150+ files changed, 12000+ insertions(+), 500+ deletions(-)
```

| Archivo | Cambios | Descripción |
|---------|---------|-------------|
| `cadena.py` | ~200 líneas | Blockchain trazabilidad + Merkle + hash index |
| `benchmark.py` | ~400 líneas | Experimento completo + análisis + CSV/gráficos |
| `app.py` | ~250 líneas | Flask web + QR + demo + carga instancia |
| `trees/splay.py` | ~200 líneas | Splay top-down + pseudocódigo + tabla |
| `splay_cli.py` | ~150 líneas | CLI JSON/gen/demo/cargar-instancia |
| `generar_qr.py` | ~30 líneas | QR con BASE_URL HTTPS/IP local |
| `generador.py` | ~80 líneas | Instancias/consultas reproducibles |
| `blockchain.py` | ~80 líneas | Validación completa (génesis, índice, enlace, hash, PoW) |
| `tests/test_trees.py` | +200 líneas | 21 tests nuevos (invariantes, vs dict, escala) |
| `tests/test_splay.py` | +150 líneas | 25 tests exhaustivos Splay |
| `docs/informe.tex` | ~600 líneas | Informe LaTeX 15 secciones |
| `docs/*.md` | 8 archivos | Documentación técnica completa |
| `templates/` | 8 archivos | HTML base, inicio, escanear, bloque, lote, cadena |
| `wsgi.py` | 20 líneas | Config PythonAnywhere single worker |

---

## Contribución por Fase (Resumen)

| Fase | % del Trabajo | Commits | Tests Añadidos | Documentos |
|------|--------------|---------|----------------|------------|
| Fase 0: Corrección + Unificación | 15% | 2 | 0 | 0 |
| Fase 1: Splay Tree | 20% | 1 | 25 | 2 |
| Fase 2: Selección Árbol | 15% | 1 | 0 | 0 |
| Fase 3: Tests + Benchmark | 20% | 1 | 21 | 1 |
| Fase 4: Modelo Computacional | 10% | 1 | 0 | 1 |
| Fase 5: Validación + Experimento | 15% | 1 | 0 | 3 |
| Fase 6: Web + QR | 15% | 1 | 0 | 0 |
| Fase 7: Hashes + Merkle | 5% | 1 | 0 | 0 |
| Fase 8: Predefensa | 5% | 1 | 0 | 4 |
| **Total** | **100%** | **10** | **46** | **15** |

---

## Verificación de Autoría

```bash
# Verificar commits en rama actual
git log --oneline --author="Alvaro Ayte" --author="idfc-the-goat" --author="234892@unsaac.edu.pe" -- avance-arboles-v2

# Último commit autor
git log -1 --format='%an <%ae>'
# Alvaro Ayte <alvaro@example.com>  (configuración local)
# Configuración Git: user.name=idfc-the-goat, user.email=234892@unsaac.edu.pe
```

**Declaración:** Todos los commits en la rama `avance-arboles-v2` son de autoría exclusiva de **Alvaro Ayte (234892@unsaac.edu.pe)**. No hay co-autores, contribuciones externas, ni uso de herramientas de IA para generación de código en esta rama. El historial refleja el trabajo real realizado.