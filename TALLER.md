# Taller: Autoaprobador con Jenkins + Bob Shell

## Idea en una frase
Cada commit pasa por un **tester** (pytest + ruff = checks deterministas) y por **Bob Shell**
(revision con IA, headless). Si ambos dicen OK, el cambio se **auto-aprueba**; si no, el pipeline falla.

```
commit -> Jenkins -> [pytest] -> [ruff] -> [Bob: VERDICT] -> Gate -> aprobado / rechazado
```

## Piezas (y su equivalente en el repo de referencia jrtorres/bob-cicd-lab3758)
| Pieza | Aqui | Repo de referencia |
|---|---|---|
| Jenkins | docker-compose (local) | Jenkins en OpenShift |
| Agente con Bob | imagen Jenkins con `bob` instalado | pod con contenedor `bob` |
| API key | variable `BOBSHELL_API_KEY` (.env) | Secret K8s `bob-cli-credentials` |
| Llamada a Bob | `askBob()` -> `cat prompt \| bob run --accept-license` | igual |
| Tester | stages pytest + ruff | Maven + Checkstyle/Hadolint/etc. |
| Decision | linea final `VERDICT:` + stage Gate | linea `DEPLOYMENT RECOMMENDATION:` |

## Prerrequisitos
- Docker (ya tienes 27.5), Git
- API key de Bob Shell y el comando oficial de instalacion del CLI (doc de IBM Bob)
- Cuenta de GitHub (Jenkins lee el repo desde ahi)

## Pasos
1. **Configura secretos**: `copy .env.example .env` y llena `BOBSHELL_API_KEY` y `BOB_INSTALL_CMD`.
2. **Levanta Jenkins**: `docker compose up -d --build` (primera vez ~3-5 min).
3. **Verifica Bob dentro del contenedor**: `docker compose exec jenkins bob --version`
   y una prueba: `docker compose exec jenkins sh -c "echo 'di hola' | bob run --accept-license"`.
4. **Desbloquea Jenkins**: abre http://localhost:8080, password con
   `docker compose logs jenkins | findstr /i password` (o `docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword`).
   Elige "Select plugins to install" -> ninguno extra (ya vienen de plugins.txt) o "Install suggested".
5. **Sube este proyecto a GitHub** (`git init`, commit, push). Necesita al menos 2 commits para que `git diff HEAD~1` funcione.
6. **Crea el job**: New Item -> Pipeline -> "Pipeline script from SCM" -> Git -> tu URL -> rama `main` -> Script Path `Jenkinsfile` -> Build Now.
7. **Demo verde**: cambia algo inocuo en `app/calc.py` + test, commit, push, Build Now -> Gate aprueba.
8. **Demo roja (la mas vistosa)**:
   - (a) rompe un test -> el tester falla antes de llegar a Bob.
   - (b) deja un secreto o `eval(input())` en el codigo con tests pasando -> Bob responde `VERDICT: REJECT` y el Gate falla.
9. **Automatiza** (opcional): Build Triggers -> "Poll SCM" `H/2 * * * *`, o webhook de GitHub con ngrok.

## Conceptos clave a explicar en el taller
- **Checks deterministas vs. IA**: el tester es la red de seguridad; Bob aporta juicio. Nunca aprobar solo por Bob.
- **Contrato de salida**: se obliga a Bob a terminar con `VERDICT: APPROVE|REJECT`; si no cumple -> se trata como REJECT (fail-closed).
- **Headless**: `bob run` + `--accept-license` + `BOBSHELL_API_KEY`, prompt por stdin.
- **Seguridad**: la API key nunca en el repo; en produccion usar Jenkins Credentials o un Secret.

## Siguientes pasos
- Modos custom de Bob en `.bob/custom_modes.yaml` (como el repo de referencia) para revisores especializados (seguridad, tests, lint).
- Analisis de fallos de tests con Bob (stage `post { failure }`).
- Agente efimero (Docker/Kubernetes) en vez de `agent any`.
