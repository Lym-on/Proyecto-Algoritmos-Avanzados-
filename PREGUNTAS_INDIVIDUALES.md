# Preguntas Individuales para Defensa

**Proyecto:** Evaluación de Árboles de Búsqueda Autoajustables para Trazabilidad de Productos de Cusco  
**Integrante:** Alvaro Ayte (234892@unsaac.edu.pe) — **Autor único**  
**Fecha:** 2026-12-11

> **Instrucción:** Como autor único del proyecto, respondo todas las preguntas asignadas. Cada respuesta debe ser técnicamente precisa, concisa (1-2 min), y demostrar comprensión profunda.

---

## Preguntas Asignadas

### P1. Splay vs AVL — Umbral de Entropía
> **Pregunta:** "En sus resultados, Splay solo gana a AVL en patrón **rafaga** (entropía ~0.5-1.5 bits). ¿Cuál es el umbral empírico de entropía donde Splay deja de ser ventajoso y por qué?"

**Respuesta esperada:**
> "El umbral empírico observado es **H(Q) ≲ 2.5 bits**. Por debajo de este valor, Splay tiene menos comparaciones que AVL; por encima, AVL gana.
>
> **Por qué:** El método del potencial Φ(T) = Σ log₂ size(x) muestra que Splay reduce el potencial al mover claves frecuentes a la raíz. Cuando la entropía es baja (pocas claves muy frecuentes), el beneficio de tener esas claves en raíz (acceso O(1) amortizado) supera al overhead de las rotaciones. Cuando la entropía es alta (distribución uniforme o Zipf con α bajo), las claves son equiprobables → el splaying no concentra accesos, y el overhead de ~10-50 rotaciones/consulta en Python supera cualquier beneficio. En C++ el umbral se desplazaría a valores más altos porque rotaciones son ~20x más baratas."

---

### P2. Método del Potencial en Splay
> **Pregunta:** "Explique brevemente el método del potencial Φ(T) = Σ log₂ size(x) y cómo demuestra que el costo amortizado de Splay es O(log n)."

**Respuesta esperada:**
> "Definimos Φ(T) = Σₓ log₂ size(x) donde size(x) es el número de nodos en el subárbol con raíz en x.
>
> **Propiedades:** Φ ≥ 0, Φ = 0 solo si árbol vacío, Φ ≤ n log₂ n.
>
> **Access Lemma (Sleator & Tarjan):** Para una secuencia de m accesos, el costo real total C satisface:
> C ≤ m + 3 Σ log₂(n_i / s_i)
> donde n_i = tamaño del árbol al i-ésimo acceso, s_i = tamaño del subárbol de la clave accedida.
>
> **Corolario:** Si cada clave se accede al menos una vez, costo total = O((m + n) log n). Para m ≥ n: **O(m log n) amortizado por operación**.
>
> **Intuición:** Splay "paga" reduciendo Φ drásticamente en operaciones caras (zig-zig, zag-zag mueven nodos arriba). Operaciones baratas (clave ya en raíz) "ahorran" potencial para futuras operaciones caras."

---

### P3. Overhead Python vs C++
> **Pregunta:** "En sus gráficos, Splay tiene 2-10x más tiempo que AVL en patrón uniforme. ¿Cómo cambiaría esto en C++ y por qué?"

**Respuesta esperada:**
> "En Python, cada rotación crea nuevos objetos Node y reasigna referencias (~50 asignaciones de atributos por rotación). En C++, una rotación son ~3 asignaciones de punteros crudos (left/right/parent). El overhead relativo es **10-20x mayor en Python**.
>
> **Consecuencia:** En Python, el umbral de entropía donde Splay gana se desplaza hacia valores **más bajos** (H < 2.5 bits). En C++, las rotaciones son ~20x más baratas → el overhead relativo baja drásticamente → Splay sería competitivo en patrones con entropía más alta (ej. 80/20, Zipf α=1.1). Los resultados experimentales en Python **subestiman** la competitividad real de Splay en sistemas de producción."

---

### P4. Validación de Cadena — Limitación Último Bloque
> **Pregunta:** "Su validación `estado_bloques()` no detecta si se elimina el último bloque. ¿Por qué y cómo lo mitiga `ultimo_hash`?"

**Respuesta esperada:**
> "La validación `estado_bloques()` verifica, para cada bloque i: (1) índice correcto, (2) hash correcto, (3) PoW, (4) enlace con bloque i-1. Para el **último bloque** no hay bloque i+1 que lo referencie → no hay inconsistencia detectable internamente si se elimina.
>
> **Mitigación:** `ultimo_hash` expone el hash del último bloque como **referencia externa inmutable** (ej. publicado en log auditor, blockchain pública, papel, o almacenado offline). Si un auditor verifica la cadena y el hash final no coincide con la referencia guardada, detecta borrado/reminado del final.
>
> **Nota:** Esta es una limitación fundamental de cualquier blockchain append-only sin anclaje externo (checkpointing)."

---

### P5. Árbol de Merkle — Ventaja vs Recorrido Lineal
> **Pregunta:** "¿Qué ventaja tiene el testigo de Merkle sobre recorrer la cadena completa para verificar un bloque?"

**Respuesta esperada:**
> "Verificar un bloque recorriendo la cadena requiere **O(n)** hashes (seguir enlaces `hash_previo` desde el bloque hasta el génesis). Con árbol de Merkle, el testigo (witness) contiene solo los **log₂(n) hashes hermanos** en el camino hoja-raíz → verificación en **O(log n)** hashes.
>
> **Ejemplo:** n=1,000,000 bloques → lineal: 1,000,000 hashes; Merkle: ~20 hashes.
>
> **Uso:** Light clients (SPV en Bitcoin), auditorías rápidas, verificación de inclusión sin descargar toda la cadena. Mi implementación (`construir_merkle`, `prueba_merkle`, `verificar_merkle`) genera testigos completos y verifica en O(log n)."

---

### P6. Splay Top-Down vs Bottom-Up
> **Pregunta:** "¿Por qué implementó Splay top-down con nodo cabecera (header node) en lugar de bottom-up recursivo?"

**Respuesta esperada:**
> "Tres razones principales:
> 1. **Iterativo por diseño:** Evita `RecursionError` en Python (límite ~1000 frames). Bottom-up necesita pila explícita o recursión para subir al árbol.
> 2. **Una sola pasada:** Bottom-up necesita dos pasadas (bajada + subida). Top-down hace splaying mientras baja.
> 3. **Header node simplifica reensamblaje:** Durante el bucle, `L` acumula claves < key, `R` claves > key. Al final, `L.right = t.left`, `R.left = t.right`, `t.left = header.right`, `t.right = header.left`. Código más limpio y menos punteros rotos.
>
> El pseudocódigo tabulado en `trees/splay.py:14-60` mapea cada caso (zig-zig, zig-zag, zag-zig, zag-zag) a líneas exactas del código."

---

### P7. Índice Hash → Bloque (_hash_index)
> **Pregunta:** "¿Por qué mantiene `_hash_index` separado del índice por lote (BST/AVL/Splay)?"

**Respuesta esperada:**
> "Son **dimensiones de consulta ortogonales**:
> - **Índice por lote** (`lote → [posiciones]`): consultas de negocio → "¿qué etapas tiene este lote?".
> - **Índice por hash** (`hash_del_bloque → índice`): verificación de integridad → "¿existe un bloque con este hash?".
>
> Mezclarlos complicaría ambos: el índice por lote necesita listas de posiciones (múltiples bloques por lote), el índice por hash es 1-a-1. Además, `_hash_index` permite `buscar_por_hash(hash)` en **O(1)** vs O(n) recorrido lineal, crucial para verificación puntual de integridad y testigos Merkle."

---

### P8. Single Worker en PythonAnywhere
> **Pregunta:** "¿Por qué es obligatorio `Worker processes = 1` en PythonAnywhere para este proyecto?"

**Respuesta esperada:**
> "Splay Tree **modifica su estructura interna en cada `search()`** (mueve nodo accedido a raíz mediante rotaciones). Con múltiples workers:
> - Cada worker tiene su **propia copia del árbol en memoria** (procesos separados, no hilos).
> - Búsquedas en worker A mueven claves a raíz en su copia → worker B no ve ese cambio.
> - Se **pierde la localidad temporal** entre workers → Splay degrada a BST sin reestructuración compartida.
>
> **Solución:** `Worker processes = 1` garantiza **un solo árbol compartido** en memoria. Trade-off: no escala horizontalmente, pero es correcto para Splay. En producción real se usaría Redis/shared memory o arquitectura single-threaded (Node.js, Go)."

---

### P9. BASE_URL en Generación de QR
> **Pregunta:** "¿Por qué `BASE_URL` como variable de entorno y no hardcodeada?"

**Respuesta esperada:**
> "Permite **mismo código en desarrollo y producción**:
> - **Desarrollo:** `BASE_URL` no definida → `generar_qr.py` detecta IP local → `http://192.168.x.x:5000/lote/...` (HTTP, LAN).
> - **Producción:** `BASE_URL=https://usuario.pythonanywhere.com` → QR apunta a `https://usuario.pythonanywhere.com/lote/...` (HTTPS, público).
>
> **Beneficios:** Sin rebuild de imágenes al cambiar entorno; mismo `generar_qr.py` sirve para ambos; QR en producción usa HTTPS (requerido por navegadores móviles para cámara). Si hardcodeara `localhost`, los QR de producción fallarían en móviles externos."

---

### P9. Validación de Datos — sort_keys=True
> **Pregunta:** "¿Por qué `validar_datos` exige `json.dumps(datos, sort_keys=True)`?"

**Respuesta esperada:**
> "Para **serialización canónica determinista**: dos dicts con mismas claves en distinto orden producen **exactamente el mismo string JSON** → mismo hash SHA-256.
>
> Sin `sort_keys=True`, el orden de inserción (preservado en Python 3.7+) afectaría la serialización → mismo contenido lógico → distinto hash → **falla verificación de integridad** (hash recalculado ≠ hash almacenado).
>
> **Ejemplo:** `{"a":1, "b":2}` vs `{"b":2, "a":1}` → sin sort_keys → hashes distintos; con sort_keys → mismo hash canónico."

---

### P10. Demo Deshabilitado en Producción
> **Pregunta:** "¿Qué riesgo evita deshabilitar `/demo/*` en producción (`PRODUCCION=1`)?"

**Respuesta esperada:**
> "Evita que **usuarios externos alteren la cadena de demostración**. `/demo/alterar` modifica datos del bloque 1 (cambia fecha a 1999-01-01) → rompe integridad → bloque 1 marcado como "alterado", bloques posteriores como "afectados".
>
> **Riesgos si queda habilitado:**
> - Usuario malintencionado rompe la demo para todos.
> - Confusión: "la cadena está corrupta" cuando es alteración intencional.
> - En producción real, alteración = ataque; en demo = feature educativa.
>
> **Control:** `PRODUCCION=1` + `DEMO_HABILITADO=0` (default) → 404 en `/demo/*`. Solo `DEMO_HABILITADO=1` lo reactiva (solo para clase controlada)."