# Genera las 4 vistas PNG de un .scad y, opcionalmente, mide o exporta el STL.
# Uso (desde PowerShell):
#   powershell -ExecutionPolicy Bypass -File herramientas\vistas.ps1 -Archivo figuras\mvp\premio.scad -Nombre mvp_v1 [-Medir] [-Stl]
#   -Medir : exporta a un STL temporal y muestra medidas (ancho x fondo x alto) y estado del sólido
#   -Stl   : exporta el STL definitivo a salida\stl\<Nombre>.stl (calidad alta) y muestra medidas
param(
    [Parameter(Mandatory = $true)][string]$Archivo,
    [Parameter(Mandatory = $true)][string]$Nombre,
    [switch]$Medir,
    [switch]$Stl
)
$ErrorActionPreference = 'Stop'
$exe  = Join-Path $env:ProgramFiles 'OpenSCAD (Nightly)\openscad.com'
$root = Split-Path $PSScriptRoot -Parent
$src  = (Resolve-Path (Join-Path $root $Archivo)).Path
$prev = Join-Path $root 'salida\previews'

# rotación de cámara (x, y, z) para cada vista; la distancia la ajusta --viewall
$vistas = [ordered]@{
    frontal      = '90,0,0'
    lateral      = '90,0,90'
    tres_cuartos = '70,0,-35'
    superior     = '0,0,0'
}
foreach ($k in $vistas.Keys) {
    $png = Join-Path $prev ("{0}_{1}.png" -f $Nombre, $k)
    $log = & $exe -o $png --imgsize=1200,1200 "--camera=0,0,0,$($vistas[$k]),300" --viewall --autocenter --projection=p --colorscheme=Tomorrow $src 2>&1 | Out-String
    $log -split "`n" | Where-Object { $_ -match 'ECHO|WARNING|ERROR' } | ForEach-Object { $_.Trim() }
    "vista {0,-13} -> {1}" -f $k, $png
}

function Get-StlInfo([string]$ruta) {
    $ci = [Globalization.CultureInfo]::InvariantCulture
    $min = @([double]::MaxValue, [double]::MaxValue, [double]::MaxValue)
    $max = @([double]::MinValue, [double]::MinValue, [double]::MinValue)
    foreach ($line in [IO.File]::ReadLines($ruta)) {
        $t = $line.TrimStart()
        if (-not $t.StartsWith('vertex')) { continue }
        $p = $t -split '\s+'
        for ($i = 0; $i -lt 3; $i++) {
            $v = [double]::Parse($p[$i + 1], $ci)
            if ($v -lt $min[$i]) { $min[$i] = $v }
            if ($v -gt $max[$i]) { $max[$i] = $v }
        }
    }
    "Medidas: {0:N1} x {1:N1} x {2:N1} mm (ancho x fondo x alto) | x[{3:N1},{4:N1}] y[{5:N1},{6:N1}] z[{7:N1},{8:N1}]" -f `
        ($max[0]-$min[0]), ($max[1]-$min[1]), ($max[2]-$min[2]), $min[0], $max[0], $min[1], $max[1], $min[2], $max[2]
}

# Cuenta cuántas piezas sueltas (componentes conectados) tiene el STL. Debe dar 1.
function Get-StlPiezas([string]$ruta) {
    $ids = New-Object 'System.Collections.Generic.Dictionary[string,int]'
    $par = New-Object 'System.Collections.Generic.List[int]'
    $tri = New-Object int[] 3; $k = 0
    foreach ($line in [IO.File]::ReadLines($ruta)) {
        $t = $line.Trim()
        if (-not $t.StartsWith('vertex')) { continue }
        $key = $t.Substring(6).Trim()
        $id = 0
        if (-not $ids.TryGetValue($key, [ref]$id)) { $id = $par.Count; $ids[$key] = $id; $par.Add($id) }
        $tri[$k] = $id; $k++
        if ($k -eq 3) {
            $k = 0
            $r0 = $tri[0]; while ($par[$r0] -ne $r0) { $par[$r0] = $par[$par[$r0]]; $r0 = $par[$r0] }
            for ($j = 1; $j -lt 3; $j++) {
                $r = $tri[$j]; while ($par[$r] -ne $r) { $par[$r] = $par[$par[$r]]; $r = $par[$r] }
                if ($r -ne $r0) { $par[$r] = $r0 }
            }
        }
    }
    $n = 0; for ($i = 0; $i -lt $par.Count; $i++) { if ($par[$i] -eq $i) { $n++ } }
    "Piezas sueltas: $n  (debe ser 1)"
}

if ($Medir -or $Stl) {
    if ($Stl) { $out = Join-Path $root ("salida\stl\{0}.stl" -f $Nombre); $extra = @('-D', 'CALIDAD_FINAL=true') }
    else      { $out = Join-Path $env:TEMP ("{0}_medir.stl" -f $Nombre); $extra = @() }
    # STL binario: ocupa ~5 veces menos que el de texto
    $log = & $exe -o $out --export-format binstl @extra $src 2>&1 | Out-String
    $log -split "`n" | Where-Object { $_ -match 'Status|Genus|Volumes|ECHO|WARNING|ERROR|manifold' } | ForEach-Object { $_.Trim() }
    if (Get-Command python -ErrorAction SilentlyContinue) {
        & python (Join-Path $PSScriptRoot 'revisar_stl.py') $out
    } else {
        Get-StlInfo $out      # (solo funcionan con STL de texto)
        Get-StlPiezas $out
    }
    "STL -> $out"
}
