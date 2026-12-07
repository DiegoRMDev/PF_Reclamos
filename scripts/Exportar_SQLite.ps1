# Exporta una copia consistente de SQLite; no cambia los datos de la aplicacion.
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path -LiteralPath (Split-Path -Parent $PSScriptRoot)).Path
if (-not (Test-Path -LiteralPath (Join-Path $projectRoot 'compose.yaml'))) { throw 'Ejecuta el script desde el proyecto completo.' }
Set-Location -LiteralPath $projectRoot
function Invoke-DockerChecked([string[]]$DockerArgs) {
    & docker @DockerArgs
    if ($LASTEXITCODE -ne 0) { throw ('Docker no pudo completar: ' + ($DockerArgs -join ' ')) }
}
$containerId = ((Invoke-DockerChecked @('compose','ps','-q','app')) -join '').Trim()
if (-not $containerId) { throw 'Inicia app antes de exportar la base.' }
$name = 'reclamos_' + [DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss') + '_' + [Guid]::NewGuid().ToString('N').Substring(0,6) + '.db'
$remote = '/tmp/' + $name
$exportRaw = @(Invoke-DockerChecked @('compose','exec','-T','app','python','-m','reclamos.maintenance','export','--output',$remote))
$exportResult = ($exportRaw -join "`n") | ConvertFrom-Json
$evidenceDirectory = Join-Path $projectRoot 'consultas_sqlite'
New-Item -ItemType Directory -Path $evidenceDirectory -Force | Out-Null
$destination = Join-Path $evidenceDirectory $name
Invoke-DockerChecked @('cp',($containerId + ':' + $remote),$destination)
if ((Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash.ToLowerInvariant() -ne $exportResult.sha256) {
    throw 'La copia exportada no coincide; no la uses como evidencia.'
}
Write-Host ('Copia SQLite verificada para abrir en tu extension: ' + $destination)
Write-Host 'Es una copia del momento de exportacion. Vuelve a exportar para observar datos nuevos.'
