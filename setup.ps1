# Verifica requisitos, prepara .env y levanta Jenkins.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

function Test-Cmd($name) { $null -ne (Get-Command $name -ErrorAction SilentlyContinue) }

Write-Host "== 1/4 Verificando programas ==" -ForegroundColor Cyan
foreach ($c in 'git', 'docker') {
    if (Test-Cmd $c) { Write-Host "OK  $c" -ForegroundColor Green }
    else { Write-Host "FALTA $c - instalalo (ver GUIA_PASO_A_PASO.md, Parte 0)" -ForegroundColor Red; exit 1 }
}
docker info *> $null
if ($LASTEXITCODE -ne 0) { Write-Host "Docker esta instalado pero NO iniciado. Abrelo y reintenta." -ForegroundColor Red; exit 1 }

Write-Host "== 2/4 Revisando .env ==" -ForegroundColor Cyan
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "Cree .env. Llena BOBSHELL_API_KEY y BOB_INSTALL_CMD y vuelve a ejecutar." -ForegroundColor Yellow
    notepad .env
    exit 0
}
$envText = Get-Content .env -Raw
if ($envText -match 'BOBSHELL_API_KEY=(pega_aqui.*)?\s*(\r?\n|$)' -or $envText -notmatch 'BOB_INSTALL_CMD=\S') {
    Write-Host ".env incompleto: falta BOBSHELL_API_KEY o BOB_INSTALL_CMD." -ForegroundColor Red
    notepad .env
    exit 1
}
Write-Host "OK  .env" -ForegroundColor Green

Write-Host "== 3/4 Construyendo y levantando Jenkins (la 1a vez tarda) ==" -ForegroundColor Cyan
docker compose up -d --build
if ($LASTEXITCODE -ne 0) { exit 1 }

Write-Host "== 4/4 Probando Bob dentro del contenedor ==" -ForegroundColor Cyan
docker compose exec jenkins bob --version

Write-Host ""
Write-Host "Listo. Abre http://localhost:8080" -ForegroundColor Green
Write-Host "Password inicial:" -ForegroundColor Green
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
Write-Host "Siguiente: Parte 3 de GUIA_PASO_A_PASO.md (subir a GitHub y crear el job)."
