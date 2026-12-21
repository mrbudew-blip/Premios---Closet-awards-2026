# Fotos del premio en oro metalico (Blender, Cycles).
# Uso:  powershell -NoProfile -ExecutionPolicy Bypass -File herramientas\render_oro.ps1 `
#           -Archivo figuras\mvp\premio.scad -Nombre mvp_v4 [-Vistas "frontal,detalle"] [-Muestras 96]
# El archivo premio.scad debe admitir PARTE = "todo" | "negro" | "placa" | "texto".
# Las fotos salen en salida\previews\<Nombre>_oro_<vista>.png
param(
    [Parameter(Mandatory = $true)] [string]$Archivo,
    [Parameter(Mandatory = $true)] [string]$Nombre,
    [string]$Vistas = "frontal,lateral,tres_cuartos,superior",
    [int]$Muestras = 96,
    [int]$Px = 1200,
    [switch]$ReusarBase,     # no vuelve a exportar las piezas de la base si ya existen (pruebas rápidas)
    [switch]$Facetas,        # figura de caras planas hecha en OpenSCAD (p. ej. el armario de «closet»)
    [switch]$Gris,           # figura en arcilla gris mate (para juzgar la forma): <Nombre>_gris_<vista>.png
    [string]$Definir = ""    # variables extra para OpenSCAD, p. ej. "SEP=30;QUE=1" (solo números)
)
$ErrorActionPreference = 'Continue'
$raiz = Split-Path $PSScriptRoot -Parent
$exe = "$env:ProgramFiles\OpenSCAD (Nightly)\openscad.com"
$blender = Get-ChildItem "$env:ProgramFiles\Blender Foundation" -Recurse -Filter blender.exe -ErrorAction SilentlyContinue |
    Select-Object -First 1 -ExpandProperty FullName
if (-not $blender) { Write-Output "No encuentro Blender en Program Files."; exit 1 }

$src = Join-Path $raiz $Archivo
$tmp = Join-Path $env:TEMP "closet_render_$Nombre"
New-Item -ItemType Directory -Force $tmp | Out-Null

foreach ($parte in 'todo', 'negro', 'placa', 'texto') {
    if ($ReusarBase -and $parte -ne 'todo' -and (Test-Path "$tmp\$parte.stl")) { continue }
    $arg = "PARTE=\`"$parte\`""
    $extra = @()
    foreach ($d in ($Definir -split ';' | Where-Object { $_ })) { $extra += '-D'; $extra += ($d -replace '"', '\"') }
    & $exe -o "$tmp\$parte.stl" --export-format binstl -D $arg -D CALIDAD_FINAL=true @extra $src 2>&1 |
        ForEach-Object { "$_" } | Where-Object { $_ -match 'ERROR|WARNING' }
}

& $blender -b --factory-startup -P "$PSScriptRoot\render_oro.py" -- `
    --dir $tmp --salida (Join-Path $raiz 'salida\previews') --nombre $Nombre `
    --vistas $Vistas --muestras $Muestras --px $Px $(if ($Facetas) { '--facetas' }) $(if ($Gris) { '--gris' }) 2>&1 |
    ForEach-Object { "$_" } | Where-Object { $_ -match '^(Foto|Info) |Error|Traceback|line \d+' }
