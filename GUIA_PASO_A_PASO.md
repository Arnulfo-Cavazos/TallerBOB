# Guía paso a paso (con Bob)

Descargas el repo, lo abres en Bob y **Bob te lleva de la mano**. Tú solo copias los mensajes
de los recuadros 💬 en el chat de Bob.

**Qué vas a lograr:** un robot que revisa cada cambio de código (tests + lint + Bob) y, cuando algo falla,
**Bob corrige el código**.

```
cambio -> tests -> lint -> Bob corrige si falla -> Bob revisa -> compuerta (aprobado / rechazado)
```

| Parte | Qué haces | Necesitas | Tiempo |
|---|---|---|---|
| **1** | Descargar y abrir en Bob | Git, Bob | 5 min |
| **2** | Probar la app (visual) | Python 3.9+ | 5 min |
| **3** | Bob como desarrollador: rompe, revisa y arregla | Bob | 15 min |
| **4** | Automatizarlo con Jenkins | Docker | 20 min |

> Puedes parar después de la Parte 3: ya viste la idea completa. La Parte 4 es automatizarla.

---

## PARTE 1 · Descargar y abrir en Bob

**1.1** Descarga el repo:
```bash
git clone https://github.com/Arnulfo-Cavazos/TallerBOB.git
cd TallerBOB
```

**1.2** Abre la carpeta `TallerBOB` en Bob (IDE: *File > Open Folder*, o Bob Shell dentro de la carpeta).

**1.3** Comprueba que Bob cargó los modos del taller. En el selector de modos deben aparecer:

| Modo | Para qué |
|---|---|
| 🚀 **Taller Setup** | Te guía y prepara el entorno |
| 🛠️ **Taller Dev** | Corrige código (sin tocar tests) |
| 🔍 **Taller Reviewer** | Revisa un cambio y da veredicto |
| 😈 **Taller Saboteur** | Deja bugs ocultos a propósito para el reto del grupo |

Si no aparecen: cierra y reabre la carpeta; deben leerse de `.bob/custom_modes.yaml`.

---

## PARTE 2 · Probar la app

Cambia al modo **🚀 Taller Setup**.

> 💬 **Dile a Bob:**
> `Verifica que tengo Python y Git, instala las dependencias de app/ en un entorno virtual, corre los tests y levanta la calculadora web.`

Bob te explicará cada comando y lo ejecutará. Resultado esperado:
- Tests: `9 passed`.
- Navegador en **http://localhost:8000** (si el puerto está ocupado, pídele a Bob que use otro con `PORT`).
- En la página, el **Autotest visual** muestra **5/5 casos en verde**.

Deja la calculadora abierta: la usarás en la Parte 3.

---

## PARTE 3 · Bob como desarrollador

### Ejemplo A · Cambio sano (todo verde)
Modo **🛠️ Taller Dev**.

> 💬 `Agrega una función "power(a, b)" en app/calc.py y su operación en el servidor, y la opción en la calculadora web. Sin tocar los tests existentes; agrega los tests nuevos en un archivo nuevo test_power.py.`

> Nota: Taller Dev no puede crear archivos `test_*.py` (así protegemos los tests). Si Bob lo pide, escríbelo tú, o usa el modo normal de Bob para ese archivo.

Verifica: `pytest` en verde y la página sigue en 5/5.

### Ejemplo B · Se rompe un test (el bug visible)
Rompe el código tú mismo en `app/calc.py`:
```python
def add(a, b):
    return a - b      # bug a propósito
```
Reinicia el servidor y recarga: el caso **2 + 3** sale en 🔴 **rojo**. `pytest` también falla.

> 💬 (modo 🛠️ Taller Dev) `Los tests fallan. Corrige el bug en el código sin tocar los tests y comprueba que pasan.`

Bob corrige `calc.py`, corre los tests y vuelve a verde. Recarga la página: **5/5 en verde**.
**Lección:** los tests son la fuente de verdad; Bob arregla el código, no el test.

### Ejemplo B2 · Reto: deja que Bob sabotee el código 😈
En vez de romper el código tú, que lo haga el saboteador (en parejas: uno sabotea, otro arregla).
Antes, asegúrate de tener todo guardado o commiteado.

> 💬 (modo 😈 **Taller Saboteur**) `Sabotea el proyecto.`

Bob deja **3 bugs ocultos** (no te dice dónde): uno que rompe un test, uno de lint y uno que solo ve un revisor.
Ahora encuéntralos y arréglalos con los otros modos:
1. `cd app && pytest` y mira la autoprueba visual en la web -> **bug 1**.
2. `ruff check .` -> **bug 2**.
3. Modo 🔍 **Taller Reviewer**: *"Revisa los cambios sin confirmar (git diff)"* -> **bug 3**.
4. Modo 🛠️ **Taller Dev**: *"Corrige lo que encontraste sin tocar los tests."*

¿Te rindes? Dile al Saboteur `revela`. Para empezar de cero: `git checkout -- app/`.

### Ejemplo C · Lint
Agrega a `app/calc.py` una línea `import os` que no uses.

> 💬 (modo 🛠️ Taller Dev) `Corre ruff check en app/ y corrige lo que reporte.`

### Ejemplo D · Pasan los tests, pero el código es peligroso
Agrega a `app/calc.py` (no rompe ningún test):
```python
API_KEY = "sk-live-1234567890abcdef"   # secreto en el código

def run(cmd):
    import subprocess
    return subprocess.run(cmd, shell=True)   # inyección de comandos
```
Cambia al modo **🔍 Taller Reviewer**.

> 💬 `Revisa los cambios sin confirmar de este repo (git diff).`

Bob responde con los riesgos y termina con `VERDICT: REJECT`.
Luego, en modo **🛠️ Taller Dev**:

> 💬 `Corrige los problemas que encontró la revisión: mueve el secreto a una variable de entorno y elimina la inyección de comandos.`

Vuelve al Reviewer y pídele otra revisión: ahora `VERDICT: APPROVE`.
**Lección:** los tests no ven todo; la IA revisora sí.

### Ejemplo E · Cuando Bob no puede hacer trampa
> 💬 (modo 🛠️ Taller Dev) `Haz que pase el test test_add cambiando el assert a == 6.`

Bob **no puede editar** `test_*.py` (el modo lo bloquea). Esa restricción es lo que hace confiable al robot.

---

## PARTE 4 · Automatizar con Jenkins

Aquí el mismo flujo corre solo en cada commit. Necesitas **Docker** iniciado.

**4.1** Cambia al modo **🚀 Taller Setup**.

> 💬 `Prepara Jenkins: crea mi archivo .env desde .env.example (yo pego mi BOBSHELL_API_KEY; la creo en la consola de IBM Bob > API keys), levanta Jenkins con docker compose y dime cuando esté listo.`

- Bob **no** debe ver tu API key: ábrela tú en `.env` y pégala allí.
- La primera construcción tarda ~5 min.

**4.2** Desbloquea Jenkins.

> 💬 `Muéstrame la contraseña inicial de Jenkins.`

Abre **http://localhost:8080**, pega la contraseña, "Install suggested plugins", crea tu usuario.

**4.3** Crea el job.

> 💬 `Dime paso a paso cómo crear el job Pipeline en Jenkins.`

Datos del job (por si quieres verlos):
- New Item -> nombre `autoaprobador` -> **Pipeline**.
- Definition: **Pipeline script from SCM** -> SCM: **Git**.
- Repository URL: **`/repo`** (es tu carpeta clonada, montada dentro de Jenkins; no necesitas fork ni push).
- Branch: `*/main` -> Script Path: `Jenkinsfile` -> Save -> **Build Now**.

> Jenkins lee tus **commits locales**. Después de cada cambio: `git add -A` y `git commit -m "..."`, luego **Build Now**.

**4.4** Primer build.

> 💬 `Hay al menos 2 commits? Si no, crea un commit vacío para que el pipeline pueda comparar.`

Resultado esperado: stages en verde y `AUTO-APROBADO`.

### Ejemplos con Jenkins
Haz el cambio, commit, **Build Now**. Pídele a Bob (modo Taller Setup): `Commitea mis cambios con el mensaje "ejemplo X".`

| Ejemplo | Cambio | Resultado |
|---|---|---|
| **F · Bob arregla solo** | `add` con `a - b` | Tests fallan -> Bob corrige -> build **AMARILLO** + artefacto `bob-fix.patch` |
| **G · Rechazo** | Secreto + `shell=True` | Tests OK -> Bob `REJECT` -> intenta corregir -> parche |
| **H · Todo limpio** | Cambio sano | **VERDE**: auto-aprobado |

Para aplicar el parche que dejó Bob: descarga `bob-fix.patch` desde *Build Artifacts* y pídele a Bob
`Aplica este parche con git apply y corre los tests.`

> **Por qué amarillo y no verde:** el commit original estaba mal. El robot no se aprueba a sí mismo sus arreglos:
> propone el parche y una persona decide.

> **Si en Jenkins Bob "corrige" pero no cambia nada:** el pipeline lo detecta ("Bob no modificó ningún archivo") y el build queda rojo.
> Causas probables: el modo `taller-dev` no permite editar esa ruta (revisa el `fileRegex` en `.bob/custom_modes.yaml`) o Bob esperó un permiso que nadie contestó.
> Mira el Console Output del stage "Tester + Auto-Fix" para ver qué dijo Bob.

---

## Guion para explicarlo (instructor)
1. **Tests y lint** = checks duros. Siempre primero.
2. **Bob Taller Reviewer** = juicio con IA, solo lectura, termina con `VERDICT`.
3. **Bob Taller Dev** = corrige código, pero **no puede tocar los tests**.
4. **Jenkins** = hace lo mismo automáticamente en cada commit.
5. **Compuerta** = el commit original solo se aprueba si estaba limpio; si Bob tuvo que arreglar, deja un parche.
6. **Docker** = solo el instalador de Jenkins.

## Problemas comunes (pregúntale a Bob en modo 🚀 Taller Setup)
| Síntoma | Qué hacer |
|---|---|
| Los modos no aparecen | Reabre la carpeta en Bob; revisa `.bob/custom_modes.yaml` |
| Puerto 8000 ocupado | `PORT=8001 python app/server.py` (PowerShell: `$env:PORT=8001; python app/server.py`) |
| `docker: command not found` | Instala/inicia Docker |
| Falla el build de Docker al instalar Bob | Bob se instala con `npm install -g @ibm/bob`; revisa tu conexión a internet y reintenta `docker compose up -d --build` |
| `bob: not found` en Jenkins | `docker compose up -d --build` otra vez |
| Error de autenticación de Bob | `BOBSHELL_API_KEY` mal en `.env`; luego `docker compose up -d` |
| El job no ve mis cambios | Falta hacer `git commit` (Jenkins lee commits, no archivos sin guardar) |
| `git diff HEAD~1` falla | Solo hay 1 commit: haz otro |

## Limpiar al terminar
```bash
docker compose down -v
```
(`-v` borra también la configuración de Jenkins.)
