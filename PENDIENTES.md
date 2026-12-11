# Lista Final de Pendientes

**Proyecto:** Evaluación de Árboles de Búsqueda Autoajustables para Trazabilidad de Productos de Cusco  
**Fecha:** 2026-12-11  
**Estado:** Predefensa lista — pendientes para trabajo futuro / mejora continua

---

## Pendientes Técnicos (Prioridad Alta)

| # | Pendiente | Descripción | Esfuerzo | Bloqueante |
|---|-----------|-------------|----------|------------|
| 1 | **Implementación en C/Rust** | Reescribir benchmark en C/Rust para medir tiempos reales sin overhead Python (rotaciones ~20x más rápidas) | Medio | No |
| 2 | **Traces reales de consultas** | Obtener logs de producción de trazabilidad Cusco para validar patrones sintéticos vs reales | Alto | Sí (requiere datos externos) |
| 2 | **Añadir más árboles a benchmark** | Red-Black, Treap, B-tree, Skip-list, B+tree para comparación completa | Bajo | No |
| 4 | **Explorar α ∈ [0.5, 2.0] para Zipf** | Barrido sistemático de α para mapear frontera Splay/AVL | Bajo | No |
| 5 | **Probar n ∈ [10k, 100k, 1M]** | Ver crossover asintótico y límites de memoria/stack | Alto | No |
| 6 | **Consultas adaptativas** | q_i+1 = f(resultado q_i) para simular usuarios reales | Medio | No |

## Pendientes de Documentación (Prioridad Media)

| # | Pendiente | Descripción | Esfuerzo |
|---|-----------|-------------|----------|
| 7 | **Compilar LaTeX a PDF** | `pdflatex docs/informe.tex` → verificar referencias, tablas, figuras | Bajo |
| 8 | **README en inglés** | Traducción para visibilidad internacional | Bajo |
| 9 | **Diagramas de arquitectura** | Mermaid/PlantUML para flujo datos web + blockchain + índice | Medio |
| 10 | **Video demo (3 min)** | Grabación navegando web, escaneando QR, alterando, CLI | Medio |

## Pendientes de Validación (Prioridad Media)

| # | Pendiente | Descripción | Esfuerzo |
|---|-----------|-------------|----------|
| 11 | **Test de estrés concurrente** | Simular múltiples usuarios en `/escanear` y `/buscar` (locust/locustio) | Medio |
| 12 | **Benchmark en PythonAnywhere** | Medir latencia real en producción (single worker vs local) | Bajo |
| 13 | **Verificar memory leaks** | `tracemalloc` en runs largos (10k+ consultas) | Bajo |
| 14 | **Test de regresión visual** | Percy/Playwright para UI web (CSS, responsive) | Medio |

## Pendientes de Despliegue (Prioridad Baja)

| # | Pendiente | Descripción | Esfuerzo |
|---|-----------|-------------|----------|
| 15 | **Dockerfile + docker-compose** | Contenedor reproducible (Python 3.12, deps, gunicorn) | Medio |
| 16 | **CI/CD GitHub Actions** | Lint (ruff), tests, build LaTeX, deploy PythonAnywhere | Medio |
| 17 | **HTTPS local con mkcert** | `mkcert localhost` para probar QR en móvil sin warnings | Bajo |
| 16 | **Monitoreo (Prometheus/Grafana)** | Métricas `/metrics` (requests, latency, tree ops) | Medio |

## Pendientes de Investigación (Prioridad Baja / Futuro)

| # | Pendiente | Descripción |
|---|-----------|-------------|
| 17 | **Splay persistente (functional)** | Versión inmutable para concurrencia sin locks |
| 18 | **Splay con claves compuestas** | Índice (lote, etapa) → posición para consultas rango |
| 19 | **Análisis de sensibilidad SEMILLA_BASE** | ¿Cambian conclusiones con otras semillas base? |
| 20 | **Splay en GPU (CUDA)** | Paralelizar rotaciones? (probablemente no vale la pena) |
| 21 | **Paper académico** | Artículo para conferencia (CLEI, SBAC-PAD, etc.) |

---

## Resumen de Estado

| Categoría | Completados | En Progreso | Pendientes | Total |
|-----------|-------------|-------------|------------|-------|
| Técnicos | 0 | 0 | 6 | 6 |
| Documentación | 0 | 1 (LaTeX listo) | 4 | 5 |
| Validación | 0 | 0 | 4 | 4 |
| Despliegue | 0 | 0 | 4 | 4 |
| Investigación | 0 | 0 | 5 | 5 |
| **Total** | **0** | **1** | **23** | **24** |

---

## Próximos Pasos Inmediatos (Post-Predefensa)

1. **Compilar LaTeX:** `cd docs && pdflatex informe.tex && pdflatex informe.tex` (2 pasadas para referencias)
2. **Subir PDF a repo:** `git add docs/informe.pdf && git commit -m "docs: add compiled PDF"`
3. **Crear release v1.0-predefensa:** `git tag -a v1.0-predefensa -m "Predefensa completa"`
4. **Push final:** `git push origin avance-arboles-v2 --tags` (cuando credenciales estén listas)
5. **Preparar presentación:** 15 min demo + 5 min preguntas (ver `GUION_DEMO.md`)

---

## Notas de la Predefensa

- **Push pendiente:** `git push -u origin avance-arboles-v2` (requiere credenciales GitHub: `gh auth login` o token PAT)
- **Rama protegida:** `mejoras-algoritmos-Alvaro-Ayte` NO se toca (entrega actual)
- **Rama de trabajo:** `avance-arboles-v2` (9 commits adelante)
- **Comparación:** https://github.com/Lym-on/Proyecto-Algoritmos-Avanzados-/compare/mejoras-algoritmos-Alvaro-Ayte...avance-arboles-v2

---

## Contacto

**Autor:** Alvaro Ayte  
**Email:** 234892@unsaac.edu.pe  
**Repo:** https://github.com/Lym-on/Proyecto-Algoritmos-Avanzados-  
**Rama:** `avance-arboles-v2`  
**Curso:** IF456 Algoritmos Avanzados — 2026-II — UNSAAC