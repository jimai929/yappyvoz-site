# Validación antes de publicar: las páginas de descarga coinciden con descargas.json, y cada enlace se puede bajar
# y tiene el tamaño y el SHA-256 que dice la página.
# Uso:  pwsh tools\validar.ps1 && git add -A && git commit ... && git push
#       pwsh tools\validar.ps1 -EnVivo    después de publicar: baja también el instalador servido por el sitio ("local")
param([switch]$EnVivo)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
python -X utf8 tools\generar_descargar.py --comprobar
if ($LASTEXITCODE -ne 0) { Write-Host "VALIDACION: las páginas de descarga no están al día"; exit 1 }
$d = Get-Content descargas.json -Raw -Encoding utf8 | ConvertFrom-Json
$tmp = Join-Path ([IO.Path]::GetTempPath()) "yappyvoz-validar-descargas"
New-Item -ItemType Directory -Force $tmp | Out-Null
foreach ($p in "android", "windows") {
    $x = $d.$p
    if (-not $x.url) { Write-Host "$p sin descarga (próximamente)"; continue }
    $destino = Join-Path $tmp $x.archivo
    curl.exe -sSL --fail -o $destino $x.url
    if ($LASTEXITCODE -ne 0) { Write-Host "VALIDACION: no se puede descargar $($x.url)"; exit 1 }
    $bytes = (Get-Item $destino).Length
    $sha = (Get-FileHash $destino -Algorithm SHA256).Hash
    Write-Host "$($x.archivo)  $bytes bytes  SHA256 $sha"
    if ($bytes -ne $x.bytes -or $sha -ne $x.sha256.ToUpper()) { Write-Host "VALIDACION: $($x.archivo) no coincide con descargas.json"; exit 1 }
    Remove-Item $destino
    # "local": el instalador se sirve desde este mismo sitio (el botón no pasa por github.com) y "url" queda de respaldo.
    # La copia del repositorio tiene que ser el mismo archivo, byte a byte, también tal como la guarda git.
    $enlace = $x.url
    if ($x.local) {
        $enlace = "/$($x.local)"
        if (-not (Test-Path -LiteralPath $x.local -PathType Leaf)) { Write-Host "VALIDACION: falta $($x.local)"; exit 1 }
        if ((Get-Item -LiteralPath $x.local).Length -ne $x.bytes -or (Get-FileHash -LiteralPath $x.local -Algorithm SHA256).Hash -ne $x.sha256.ToUpper()) { Write-Host "VALIDACION: $($x.local) no coincide con descargas.json"; exit 1 }
        $enGit = @(git ls-files -s -- $x.local)
        if ($enGit.Count -eq 0) { Write-Host "$($x.local): igual que descargas.json (todavía sin añadir a git)" }
        elseif (($enGit[0] -split '\s+')[1] -ne (git hash-object --no-filters -- $x.local)) { Write-Host "VALIDACION: lo que guarda git de $($x.local) no es idéntico al archivo"; exit 1 }
        else { Write-Host "$($x.local): igual que descargas.json, también en git" }
        if ($EnVivo) {
            $vivo = "https://$((Get-Content CNAME -Raw).Trim())/$($x.local)"
            curl.exe -sS --fail -o $destino $vivo
            if ($LASTEXITCODE -ne 0) { Write-Host "VALIDACION: no se puede descargar $vivo"; exit 1 }
            if ((Get-Item $destino).Length -ne $x.bytes -or (Get-FileHash $destino -Algorithm SHA256).Hash -ne $x.sha256.ToUpper()) { Write-Host "VALIDACION: $vivo no coincide con descargas.json"; exit 1 }
            Write-Host "$vivo  igual que descargas.json"
            Remove-Item $destino
        }
    }
    foreach ($pagina in "descargar\index.html", "descargar\zh\index.html", "descargar\en\index.html") {
        $html = Get-Content $pagina -Raw -Encoding utf8
        if (-not $html.Contains("href=`"$enlace`"") -or -not $html.Contains($x.sha256.ToLower())) { Write-Host "VALIDACION: $pagina no lleva el enlace o el SHA-256 de $($x.archivo)"; exit 1 }
    }
}
# Página de inicio: su botón de Windows lleva el mismo enlace que las páginas de descarga (se cambia a mano con cada versión)
if ($d.windows.url) {
    $inicio = Get-Content index.html -Raw -Encoding utf8
    $enlaceWindows = if ($d.windows.local) { "/$($d.windows.local)" } else { $d.windows.url }
    if (-not $inicio.Contains("href=`"$enlaceWindows`"") -or -not $inicio.Contains("versión Beta $($d.windows.version)<")) { Write-Host "VALIDACION: el botón de Windows de index.html no lleva el enlace o la versión de descargas.json"; exit 1 }
}
# beta/windows/ fue la descarga con código de acceso (retirada el 2026-12-13, cuando la descarga pasó a ser pública):
# sus tres direcciones solo envían a descargar/, sin scripts ni formularios.
foreach ($par in @(@("beta\windows\index.html", "/descargar/#windows"), @("beta\windows\zh\index.html", "/descargar/zh/#windows"), @("beta\windows\en\index.html", "/descargar/en/#windows"))) {
    $html = Get-Content $par[0] -Raw -Encoding utf8
    if (-not $html.Contains("content=`"0; url=$($par[1])`"") -or $html -match '<script|<form|<input') { Write-Host "VALIDACION: $($par[0]) tiene que ser solo el envío a $($par[1])"; exit 1 }
}
# En este repositorio solo entra el instalador que descargas.json nombra en "local" (comprobado arriba); ningún otro, tampoco cifrado
$permitidos = @("android", "windows" | ForEach-Object { $d.$_.local } | Where-Object { $_ })
$sueltos = @(git ls-files --cached --others --exclude-standard | Where-Object { $_ -match '\.(exe|msi|msix|apk|zip|bin)$' -and $_ -notin $permitidos })
if ($sueltos.Count -gt 0) { Write-Host "VALIDACION: en este sitio no va ningún instalador fuera de descargas.json: $($sueltos -join ', ')"; exit 1 }
if (Select-String -Path index.html, descargar\*.html, descargar\*\*.html, activar\*.html, beta\windows\*.html, beta\windows\*\*.html -Pattern '<script[^>]+src=|wa\.me/\d' -ErrorAction SilentlyContinue) { Write-Host "VALIDACION: hay un script externo o un número de WhatsApp escrito en una página"; exit 1 }
Write-Host "VALIDACION OK"
exit 0
