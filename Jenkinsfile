// Pipeline "auto-aprobador + auto-corrector".
//  1. El tester (pytest + ruff) corre los checks duros.
//  2. Si fallan, Bob EDITA el codigo para arreglarlo (hasta MAX_FIX_ATTEMPTS intentos).
//  3. Bob revisa el cambio y emite un veredicto (APPROVE / REJECT).
//  4. Compuerta:
//       - limpio a la primera + APPROVE      -> SUCCESS (auto-aprobado)
//       - Bob tuvo que arreglar y quedo verde -> UNSTABLE + parche bob-fix.patch
//       - no se pudo arreglar / REJECT sin arreglo -> FAILURE
//     El commit original NUNCA se aprueba si necesito arreglos: el humano aplica el parche.

// ---------- Helpers ----------

// Llama a Bob en modo headless; el prompt va por stdin desde un archivo.
// extraFlags: flags adicionales de `bob run` (ej. los que permiten editar archivos
// sin pedir confirmacion: verificalos con `bob run --help` y ponlos en BOB_FIX_FLAGS).
def askBob(String prompt, String extraFlags = '') {
    writeFile file: 'bob-prompt.txt', text: prompt
    def out = sh(
        script: "cat bob-prompt.txt | bob run ${extraFlags} --accept-license",
        returnStdout: true
    ).trim()
    sh 'rm -f bob-prompt.txt'
    return out
}

// Corre pytest + ruff. Guarda la salida en checks.log. Devuelve true si todo paso.
def runChecks() {
    def rc = sh(returnStatus: true, script: '''
        cd app
        [ -d .venv ] || python3 -m venv .venv
        . .venv/bin/activate
        pip install -q -r requirements.txt
        ( pytest --junitxml=results.xml && ruff check . ) > ../checks.log 2>&1
    ''')
    sh 'cat checks.log'
    return rc == 0
}

// Archivos que Bob NO puede tocar (si los toca, se revierte todo: seria hacer trampa).
def touchedProtected() {
    def changed = sh(script: 'git diff --name-only', returnStdout: true).trim().readLines()
    return changed.findAll { it =~ /(^|\/)test_.*\.py$|(^|\/)Jenkinsfile$|\.env/ }
}

// Pide a Bob que corrija el codigo editando archivos. Devuelve true si el cambio es valido.
def bobFix(String problem) {
    def prompt = """Eres un desarrollador backend senior. Corrige el codigo EDITANDO directamente
los archivos del directorio app/ para resolver el siguiente problema.
Reglas estrictas:
- NO modifiques archivos de test (test_*.py), ni el Jenkinsfile, ni .env.
- Cambios minimos; no refactorices lo que no hace falta.
- Al terminar, resume en 5 lineas que cambiaste y por que.

PROBLEMA:
${problem}
"""
    echo askBob(prompt, "--mode taller-dev ${env.BOB_FIX_FLAGS ?: ''}")
    def bad = touchedProtected()
    if (bad) {
        echo "Bob toco archivos protegidos ${bad}. Se revierte todo."
        sh 'git checkout -- .'
        return false
    }
    return true
}

// ---------- Pipeline ----------

pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 30, unit: 'MINUTES')
    }

    environment {
        BOB_ACCEPT_LICENSE = 'true'
        // BOBSHELL_API_KEY llega por el entorno del contenedor (docker-compose / .env)
        // En produccion: usar credentials('bobshell-api-key') de Jenkins.
        HOME = "${WORKSPACE}"
        MAX_FIX_ATTEMPTS = '2'
        // Flags de `bob run` que permiten editar archivos sin confirmacion (ver `bob run --help`)
        BOB_FIX_FLAGS = ''
        BOB_FIXED = 'false'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log --oneline -5'
            }
        }

        stage('Tester + Auto-Fix') {
            steps {
                script {
                    def ok = runChecks()
                    def attempt = 0
                    def max = env.MAX_FIX_ATTEMPTS as int

                    while (!ok && attempt < max) {
                        attempt++
                        echo "== Checks fallaron. Bob intenta corregir (intento ${attempt}/${max}) =="
                        def log = readFile('checks.log').take(6000)
                        if (!bobFix("Los checks (pytest/ruff) fallan con esta salida:\n${log}")) {
                            break
                        }
                        env.BOB_FIXED = 'true'
                        ok = runChecks()
                    }
                    if (!ok) {
                        sh 'git diff > bob-fix-failed.patch || true'
                        archiveArtifacts artifacts: 'bob-fix-failed.patch', allowEmptyArchive: true
                        error 'Los checks siguen fallando; Bob no pudo corregir.'
                    }
                }
            }
            post {
                always { junit allowEmptyResults: true, testResults: 'app/results.xml' }
            }
        }

        stage('Bob: Review') {
            steps {
                script {
                    // Revisa el estado actual del codigo (ya con los arreglos de Bob, si hubo)
                    def diff = sh(
                        script: 'git diff HEAD~1 || git show HEAD',
                        returnStdout: true
                    ).trim()
                    if (!diff) { diff = sh(script: 'git show HEAD', returnStdout: true).trim() }

                    def prompt = """Eres un revisor de codigo automatico en un pipeline CI.
Los tests y el lint YA pasaron. Revisa SOLO este diff buscando bugs,
secretos en codigo, riesgos de seguridad y regresiones evidentes.
NO edites archivos en este paso: solo opina.
Responde breve (max 15 lineas). La ULTIMA linea debe ser exactamente
una de estas dos:
VERDICT: APPROVE
VERDICT: REJECT

DIFF:
${diff}
"""
                    def review = askBob(prompt, '--mode taller-reviewer')
                    writeFile file: 'bob-review.txt', text: review
                    archiveArtifacts artifacts: 'bob-review.txt'
                    echo review

                    def last = review.readLines().findAll { it.trim() }.last().trim()
                    env.BOB_VERDICT = (last == 'VERDICT: APPROVE') ? 'APPROVE' : 'REJECT'

                    // Si Bob rechaza, intenta corregir el problema que el mismo encontro
                    if (env.BOB_VERDICT == 'REJECT') {
                        echo '== Bob rechazo el cambio. Intenta corregirlo =='
                        if (bobFix("Una revision de codigo rechazo el cambio por lo siguiente:\n${review}")) {
                            env.BOB_FIXED = 'true'
                            if (!runChecks()) {
                                sh 'git checkout -- .'
                                echo 'El arreglo rompio los checks; se descarta.'
                                env.BOB_FIXED = 'false'
                            }
                        }
                    }
                }
            }
        }

        stage('Auto-Approve Gate') {
            steps {
                script {
                    if (env.BOB_FIXED == 'true') {
                        sh 'git diff > bob-fix.patch'
                        archiveArtifacts artifacts: 'bob-fix.patch'
                        echo 'Bob corrigio el codigo. Parche en bob-fix.patch (git apply bob-fix.patch).'
                        currentBuild.result = 'UNSTABLE'
                    } else if (env.BOB_VERDICT == 'APPROVE') {
                        echo 'AUTO-APROBADO: tests OK, lint OK, Bob APPROVE'
                    } else {
                        error 'RECHAZADO por Bob y sin arreglo valido. Revisar bob-review.txt'
                    }
                }
            }
        }
    }

    post {
        success  { echo 'VERDE: cambio aprobado automaticamente.' }
        unstable { echo 'AMARILLO: el cambio original no era aprobable; Bob dejo un parche con la correccion.' }
        failure  { echo 'ROJO: el cambio NO fue aprobado.' }
    }
}
