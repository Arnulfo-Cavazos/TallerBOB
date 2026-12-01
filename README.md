# Taller: Autoaprobador con Jenkins + Bob Shell

Un pipeline que revisa cada cambio con **tests + lint + Bob**, y cuando algo falla,
**Bob corrige el código** y deja un parche.

```
commit -> Jenkins -> tests -> lint -> Bob corrige si falla -> Bob revisa -> compuerta
```

## Inicio rápido (con Bob ya instalado)

```bash
git clone https://github.com/Arnulfo-Cavazos/TallerBOB.git
cd TallerBOB
```

1. **Abre la carpeta en Bob** (IDE o Bob Shell). Los modos del taller cargan solos desde `.bob/custom_modes.yaml`.
2. **Cambia al modo `🚀 Taller Setup`** y escribe:
   > Configura el taller siguiendo la guía.
3. Bob verifica Git y Docker, te pide **tu** `BOBSHELL_API_KEY` (pégala tú en `.env`, nunca en el chat), levanta Jenkins y te guía hasta el primer build verde.

> Requisitos previos: Bob, Git y Docker (iniciado). Todo lo demás lo hace el modo Taller Setup.

## La app de ejemplo (con visual)

Una calculadora web en `app/`, sin dependencias externas. Solo necesitas Python 3.9+:

```bash
python app/server.py          # abre http://localhost:8000
# si el 8000 esta ocupado:  PORT=8001 python app/server.py   (PowerShell: $env:PORT=8001; python app/server.py)
```

La página tiene la calculadora y un **autotest visual**: 5 casos que salen en verde (OK) o rojo (FALLA).

**Prueba rápida del taller:**
1. Abre la página: 5/5 en verde.
2. En `app/calc.py` cambia `return a + b` por `return a - b` y reinicia el servidor.
3. Recarga: el caso `2 + 3` sale en rojo.
4. Pide a Bob (modo `🛠️ Taller Dev`): *"corrige el bug de calc.py sin tocar los tests"*. Reinicia y vuelve a verde.

Tests y lint (para verlo igual que el pipeline):
```bash
cd app
pip install -r requirements.txt
pytest
ruff check .
```

## Dos niveles

| Nivel | Necesitas | Qué practicas |
|---|---|---|
| **1. Sin Jenkins** | Solo Bob | Abre `app/`, usa el modo `🛠️ Taller Dev` para corregir bugs y `🔍 Taller Reviewer` para revisar cambios. Ejecuta `cd app && pip install -r requirements.txt && pytest`. |
| **2. Con Jenkins** | Bob + Docker | El pipeline completo: `.\setup.ps1`, luego la [guía paso a paso](GUIA_PASO_A_PASO.md). |

Empieza por el nivel 1 para entender la idea; el nivel 2 es automatizarla.

## Qué hay en el repo
| Archivo | Para qué |
|---|---|
| `.bob/custom_modes.yaml` | 3 modos: Taller Setup, Taller Dev (auto-fix), Taller Reviewer |
| `Jenkinsfile` | El pipeline (tests, lint, auto-fix, revisión, compuerta) |
| `app/` | Mini app con tests para practicar |
| `docker-compose.yml`, `jenkins/` | Jenkins en Docker (solo es el instalador) |
| `setup.ps1` | Atajo de instalación en Windows |
| `GUIA_PASO_A_PASO.md` | Pasos detallados y ejemplos A-F |

## Seguridad
- Tu API key vive solo en `.env` (ignorado por git). Nunca la subas ni la pegues en un chat.
- Los modos de Bob limitan qué archivos puede editar cada uno; `Taller Dev` no puede tocar los tests.
