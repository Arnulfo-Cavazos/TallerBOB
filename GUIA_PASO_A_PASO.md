# Guía paso a paso: Autoaprobador con Jenkins + Bob Shell
Para personas que parten de cero. Tiempo total: ~40 min (la primera construcción de Docker tarda ~5).

## Qué vas a lograr
Un robot que revisa cada cambio de código: **tests + lint + Bob (IA)**. Si todo da OK, el cambio se aprueba solo.

```
commit -> Jenkins -> tests -> lint -> Bob: VERDICT -> compuerta -> APROBADO / RECHAZADO
```

---

## PARTE 0 · Instalar lo necesario (una sola vez)

| # | Programa | Para qué | Verificar |
|---|---|---|---|
| 1 | **Git** (git-scm.com) | Manejar el código | `git --version` |
| 2 | **Docker Desktop** (docker.com) o Rancher Desktop | Ejecuta Jenkins en una "caja" | `docker --version` |
| 3 | **VS Code** (opcional) | Editar archivos | |
| 4 | **Cuenta de GitHub** | Jenkins lee el código desde ahí | |
| 5 | **API key de Bob Shell** + comando de instalación del CLI | La IA revisora | |

Notas:
- Docker Desktop en Windows pide WSL2 y reiniciar. Ábrelo y espera a que diga "Running" antes de seguir.
- Usa PowerShell para todos los comandos de esta guía.

---

## PARTE 1 · Preparar el proyecto

**Paso 1.1** Entra a la carpeta del proyecto:
```powershell
cd "RUTA\A\bob-autodev"
```

**Paso 1.2** Crea tu archivo de secretos:
```powershell
copy .env.example .env
notepad .env
```
Rellena:
```
BOBSHELL_API_KEY=tu_api_key
BOB_INSTALL_CMD=el_comando_oficial_de_instalacion_de_bob
```
> `.env` está en `.gitignore`: nunca se sube a GitHub.

**Paso 1.3** (Atajo) Verifica todo con el script:
```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```
Revisa que Docker y Git existan, que `.env` esté lleno, y levanta Jenkins. Si prefieres hacerlo manual, sigue en la Parte 2.

---

## PARTE 2 · Levantar Jenkins

**Paso 2.1** Construir y encender (la primera vez tarda):
```powershell
docker compose up -d --build
```

**Paso 2.2** Comprobar que Bob funciona dentro de la caja:
```powershell
docker compose exec jenkins bob --version
docker compose exec jenkins sh -c "echo 'responde solo: hola' | bob run --accept-license"
```
Si responde, Bob + API key están bien. Si falla: revisa `BOB_INSTALL_CMD` y la API key en `.env`, y repite `docker compose up -d --build`.

**Paso 2.3** Desbloquear Jenkins:
1. Abre http://localhost:8080
2. Obtén la contraseña inicial:
   ```powershell
   docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
   ```
3. Pégala -> "Install suggested plugins" -> crea tu usuario admin -> Save and Finish.

---

## PARTE 3 · Subir el proyecto a GitHub

**Paso 3.1** Crea un repo vacío en github.com (ej: `bob-autodev`), público para simplificar.

**Paso 3.2** Sube el código:
```powershell
git init
git add .
git commit -m "base: pipeline con bob"
git branch -M main
git remote add origin https://github.com/Arnulfo-Cavazos/TallerBOB.git
git push -u origin main
```
Haz un **segundo commit** cualquiera (el stage de Bob compara contra el commit anterior):
```powershell
git commit --allow-empty -m "segundo commit"
git push
```

> Comprobación: `.env` NO debe aparecer en GitHub.

---

## PARTE 4 · Crear el job en Jenkins

1. En Jenkins: **New Item** -> nombre `autoaprobador` -> **Pipeline** -> OK.
2. En **Pipeline**: Definition = **Pipeline script from SCM**.
3. SCM = **Git**; Repository URL = la de tu repo; Branch = `*/main`; Script Path = `Jenkinsfile`.
4. **Save** -> **Build Now**.
5. Abre el build (#1) -> **Console Output** para ver los pasos en vivo.

Resultado esperado: stages en verde y al final `AUTO-APROBADO`.

---

## PARTE 5 · Pruebas y ejemplos

Después de cada ejemplo: `git add . ; git commit -m "ejemplo X" ; git push` y pulsa **Build Now**.

### Ejemplo A · Todo verde (cambio sano)
Agrega una función a `app/calc.py` y su test en `app/test_calc.py`:
```python
def multiply(a, b):
    return a * b
```
```python
from calc import multiply

def test_multiply():
    assert multiply(2, 4) == 8
```
**Resultado:** tests OK, lint OK, Bob `VERDICT: APPROVE`, `AUTO-APROBADO`.

### Ejemplo B · Falla el tester (se rompe un test)
En `app/test_calc.py` cambia `assert add(2, 3) == 5` por `== 6`.
**Resultado:** falla en "Tester: Unit Tests". Bob **ni se ejecuta**. Lección: los checks duros van primero.

### Ejemplo C · Falla el lint
Agrega a `app/calc.py` una línea con una variable sin usar o un `import os` sin usar.
**Resultado:** falla en "Tester: Lint".

### Ejemplo D · Pasan los tests pero Bob rechaza (el más vistoso)
Agrega a `app/calc.py` código peligroso que los tests no detectan:
```python
API_KEY = "sk-live-1234567890abcdef"   # secreto en el código

def run(cmd):
    import subprocess
    return subprocess.run(cmd, shell=True)   # inyección de comandos
```
(y úsalo en algún sitio o ignora el aviso de lint con `# noqa` si lo marca).
**Resultado:** tests y lint OK, pero Bob responde `VERDICT: REJECT` y la compuerta falla. Abre el artefacto `bob-review.txt` del build para leer por qué.
Lección: **la IA ve lo que los tests no ven**.

### Ejemplo E · Bob responde mal el formato
Si Bob no termina con `VERDICT: APPROVE`, el pipeline lo trata como **rechazo** (fail-closed). Es una decisión de seguridad: ante la duda, no aprobar.

---

### Ejemplo F · Bob corrige el código (desarrollador en el back)
Ahora el pipeline no solo opina: **Bob edita el código y lo vuelve a probar**.

Antes: ejecuta `docker compose exec jenkins bob run --help` y busca el flag que permite
editar archivos sin pedir confirmación. Pónlo en `BOB_FIX_FLAGS` dentro del `Jenkinsfile`
(sección `environment`). Sin ese flag Bob puede quedarse esperando permiso y el stage fallará.

Rompe el código a propósito en `app/calc.py` (bug real que el test detecta):
```python
def add(a, b):
    return a - b      # bug
```
Commit, push, **Build Now**. Qué pasa:
1. `pytest` falla -> el pipeline le pasa el error a Bob.
2. Bob edita `calc.py` (intento 1/2) -> se vuelven a correr los checks -> verdes.
3. Bob **no puede** tocar `test_*.py` ni el `Jenkinsfile` (si lo intenta, se revierte todo: no vale hacer trampa).
4. El build queda **AMARILLO (UNSTABLE)** y deja el artefacto `bob-fix.patch`.

Descarga el parche y aplícalo en tu máquina:
```powershell
git apply bob-fix.patch
git diff
```
Por qué amarillo y no verde: **el commit original estaba mal**; el pipeline no lo aprueba, propone la corrección y una persona decide aplicarla.

Variante: repite el Ejemplo D (secreto en el código). Bob lo rechaza **y además intenta corregirlo** (mover el secreto a una variable de entorno).

---

## PARTE 6 · Explicación para la audiencia (guion corto)
1. **Jenkins** = supervisor que ejecuta pasos automáticos.
2. **Jenkinsfile** = la lista de pasos (está en el repo, versionada).
3. **Tester** (pytest + ruff) = checks deterministas. Siempre primero.
4. **Bob Shell** = revisor con criterio, en modo headless: `bob run --accept-license`.
5. **Compuerta** = solo aprueba si tests + lint + Bob dicen OK.
6. **Docker** = solo el instalador de Jenkins (no es parte de la idea).

---

## Problemas comunes
| Síntoma | Causa / solución |
|---|---|
| `docker: command not found` | Docker no instalado o no iniciado |
| Build de Docker falla en `BOB_INSTALL_CMD` | Comando vacío o incorrecto en `.env` |
| `bob: not found` en Jenkins | La imagen no instaló Bob: `docker compose up -d --build` otra vez |
| Stage Bob: error de autenticación | `BOBSHELL_API_KEY` vacía/incorrecta; tras corregir `.env`: `docker compose up -d` |
| `git diff HEAD~1` falla | Solo hay 1 commit: haz otro |
| Jenkins no clona el repo | Repo privado: hazlo público o agrega credenciales en el job |
| Puerto 8080 ocupado | Cambia `"8080:8080"` por `"8081:8080"` en docker-compose.yml |

## Limpiar todo al terminar
```powershell
docker compose down -v
```
(`-v` borra también la configuración de Jenkins.)
