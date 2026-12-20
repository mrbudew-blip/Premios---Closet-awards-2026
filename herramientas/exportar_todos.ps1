# Genera los STL FINALES de impresion (premio completo: base + figura) de todos los premios.
# Uso (desde la carpeta del proyecto, en PowerShell):
#   powershell -NoProfile -ExecutionPolicy Bypass -File herramientas\exportar_todos.ps1
#   ... -Solo mvp,correa        (solo esos premios; son nombres de carpeta de figuras\)
# Los archivos salen en salida\stl\premio_<carpeta>.stl  (cada uno pesa 35-55 MB, el de "closet" y
# "desaparecido" ~1 MB). Tarda ~1 minuto por premio.
param([string[]]$Solo)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$exe  = Join-Path $env:ProgramFiles 'OpenSCAD (Nightly)\openscad.com'
if (-not (Test-Path $exe)) { $exe = Join-Path $env:ProgramFiles 'OpenSCAD\openscad.com' }
if (-not (Test-Path $exe)) { Write-Output 'No encuentro OpenSCAD. Instalalo desde https://openscad.org (ver MANUAL_DESCARGA.md).'; exit 1 }

if ($Solo) { $Solo = $Solo -split ',' | ForEach-Object { $_.Trim() } }   # con -File, "a,b" llega como un solo texto
$salida = Join-Path $root 'salida\stl'
New-Item -ItemType Directory -Force $salida | Out-Null
$premios = Get-ChildItem (Join-Path $root 'figuras') -Directory |
    Where-Object { Test-Path (Join-Path $_.FullName 'premio.scad') } | Sort-Object Name
if ($Solo) { $premios = $premios | Where-Object { $Solo -contains $_.Name } }
if (-not $premios) { Write-Output 'No hay premios que exportar (revisa el nombre en -Solo).'; exit 1 }

foreach ($p in $premios) {
    $dest = Join-Path $salida ("premio_{0}.stl" -f $p.Name)
    Write-Output ("Exportando {0} ..." -f $p.Name)
    $log = & $exe -o $dest --export-format binstl -D CALIDAD_FINAL=true (Join-Path $p.FullName 'premio.scad') 2>&1 | Out-String
    $log -split "`n" | Where-Object { $_ -match 'ERROR|AVISO' } | ForEach-Object { Write-Output ("   " + $_.Trim()) }
    if ((Test-Path $dest) -and (Get-Item $dest).Length -gt 1000) {
        Write-Output ("   listo: {0} ({1:N1} MB)" -f $dest, ((Get-Item $dest).Length / 1MB))
    } else {
        Write-Output "   FALLO: no se ha generado el archivo."
    }
}
Write-Output "Terminado. Los STL estan en: $salida"
