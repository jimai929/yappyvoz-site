# Validación antes de publicar: las páginas de descarga coinciden con descargas.json, y cada enlace se puede bajar
# y tiene el tamaño y el SHA-256 que dice la página.
# Uso:  pwsh tools\validar.ps1 && git add -A && git commit ... && git push
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
python -X utf8 tools\generar_descargar.py --comprobar
if ($LASTEXITCODE -ne 0) { Write-Host "VALIDACION: las páginas de descarga no están al día"; exit 1 }
python -X utf8 tools\generar_beta.py --comprobar
if ($LASTEXITCODE -ne 0) { Write-Host "VALIDACION: las páginas de beta/windows no están al día"; exit 1 }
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
    foreach ($pagina in "descargar\index.html", "descargar\zh\index.html", "descargar\en\index.html") {
        $html = Get-Content $pagina -Raw -Encoding utf8
        if (-not $html.Contains($x.url) -or -not $html.Contains($x.sha256.ToLower())) { Write-Host "VALIDACION: $pagina no lleva el enlace o el SHA-256 de $($x.archivo)"; exit 1 }
    }
    Remove-Item $destino
}
# Versión de prueba de Windows (beta/windows/): el sitio es público, así que el instalador solo puede estar cifrado
# (tools\cifrar_beta.py). Aquí se comprueba que el archivo cifrado es el de beta.json y que no hay ningún programa suelto.
$b = (Get-Content beta.json -Raw -Encoding utf8 | ConvertFrom-Json).windows
$cifrado = Join-Path "beta\windows" $b.cifrado.archivo
if (-not (Test-Path $cifrado)) { Write-Host "VALIDACION: falta $cifrado"; exit 1 }
$bytes = (Get-Item $cifrado).Length
$sha = (Get-FileHash $cifrado -Algorithm SHA256).Hash
Write-Host "$($b.cifrado.archivo)  $bytes bytes  SHA256 $sha  (cifrado; dentro va $($b.archivo))"
if ($bytes -ne $b.cifrado.bytes -or $sha -ne $b.cifrado.sha256.ToUpper()) { Write-Host "VALIDACION: $cifrado no coincide con beta.json"; exit 1 }
if ($sha -eq $b.sha256.ToUpper()) { Write-Host "VALIDACION: $cifrado es el instalador sin cifrar"; exit 1 }
foreach ($bin in Get-ChildItem beta -Recurse -File -Filter *.bin) {
    if ($bin.Name -ne $b.cifrado.archivo) { Write-Host "VALIDACION: $($bin.FullName) no es el archivo de beta.json"; exit 1 }
    $cabecera = [byte[]]::new(4)
    $f = [IO.File]::OpenRead($bin.FullName); try { [void]$f.Read($cabecera, 0, 4) } finally { $f.Dispose() }
    if ([Text.Encoding]::ASCII.GetString($cabecera) -ne $b.cifrado.formato) { Write-Host "VALIDACION: $($bin.FullName) no está cifrado ($($b.cifrado.formato))"; exit 1 }
}
foreach ($pagina in "beta\windows\index.html", "beta\windows\zh\index.html", "beta\windows\en\index.html") {
    $html = Get-Content $pagina -Raw -Encoding utf8
    if (-not $html.Contains($b.sha256.ToLower()) -or -not $html.Contains("/beta/windows/$($b.cifrado.archivo)")) { Write-Host "VALIDACION: $pagina no lleva el SHA-256 de $($b.archivo) o su archivo cifrado"; exit 1 }
}
$sueltos = @(git ls-files --cached --others --exclude-standard | Where-Object { $_ -match '\.(exe|msi|msix|apk|zip)$' })
if ($sueltos.Count -gt 0) { Write-Host "VALIDACION: en este sitio no va ningún instalador sin cifrar: $($sueltos -join ', ')"; exit 1 }
if (Select-String -Path descargar\*.html, descargar\*\*.html, activar\*.html, beta\windows\*.html, beta\windows\*\*.html -Pattern '<script[^>]+src=|wa\.me/\d' -ErrorAction SilentlyContinue) { Write-Host "VALIDACION: hay un script externo o un número de WhatsApp escrito en una página"; exit 1 }
Write-Host "VALIDACION OK"
exit 0
