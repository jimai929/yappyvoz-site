# Ya Pagó (antes YappyVoz) — sitio

Página informativa y política de privacidad de Ya Pagó (GitHub Pages). Sin scripts externos.

- `descargar/` (es, zh, en): se generan con `python tools/generar_descargar.py` a partir de `descargas.json`; llevan el
  enlace, el tamaño y el SHA-256 (abajo, en «Información técnica»). Android: versión de prueba 0.2.0-beta, desde
  2026-12-02; el APK está en GitHub Releases. Windows: **Beta 0.2.2-beta, descarga pública desde 2026-12-13**
  (instalador sin firma de código, con su aviso en la página). Sin `"url"` en la entrada de Windows de
  `descargas.json`, Windows sale como «Próximamente».
- `descargas/windows/`: **el instalador de Windows se sirve desde este mismo sitio**
  (`https://voz.gestorpro.us/descargas/windows/YaPago-Setup-0.2.2-beta.exe`, campo `"local"` de `descargas.json`), para
  que el botón no pase por github.com: allí, a quien tiene una sesión de GitHub abierta con una comprobación pendiente
  (la del 2FA, por ejemplo) le sale esa página en vez de la descarga. Es el mismo archivo, byte a byte, que el del
  release `windows-0.2.2-beta` (`"url"`), que queda de respaldo. **Solución provisional de la fase Beta (2026-12-13):
  antes del lanzamiento comercial hay que evaluar la distribución de archivos a largo plazo.** Cada versión deja unos
  32 MB para siempre en el historial de git; GitHub Pages admite sitios de hasta 1 GB y unos 100 GB de tráfico al mes.
  Con una versión nueva: copiar el instalador aquí, borrar el anterior y poner su ruta en `"local"`; `publicar.sh` (en
  el repositorio de Android) todavía no lo hace y, sin `"local"`, el botón vuelve a llevar al release de GitHub.
- `index.html` (inicio): el botón «Descargar gratis para Windows» lleva el mismo enlace que las páginas de descarga. No
  lo escribe el generador: **se cambia a mano con cada versión de Windows** (`tools\validar.ps1` falla si no coincide).
- `beta/windows/` (es, zh, en): fue, del 2026-12-12 al 2026-12-13, la descarga con código de acceso del candidato
  0.2.2-beta (instalador cifrado). Retirada al hacerse pública la descarga: las tres direcciones solo envían a
  `descargar/`. El `.bin` cifrado de entonces sigue en el historial público de git; lo que lleva dentro es el mismo
  instalador que hoy se descarga sin código.
- `activar/`: página puente para el enlace de activación (`/activar/?codigo=…` abre `yappyvoz://activar?codigo=…`).
- Antes de publicar: `pwsh tools\validar.ps1 && git add -A && git commit -m "..." && git push` (baja cada instalador y
  comprueba tamaño y SHA-256; la copia de `descargas/windows/` tiene que ser idéntica). Después de publicar,
  `pwsh tools\validar.ps1 -EnVivo` baja también el instalador que sirve el sitio.
