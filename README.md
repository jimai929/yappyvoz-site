# Ya Pagó (antes YappyVoz) — sitio

Página informativa y política de privacidad de Ya Pagó (GitHub Pages). Sin scripts externos.

- `descargar/` (es, zh, en): se generan con `python tools/generar_descargar.py` a partir de `descargas.json`. Los instaladores
  están en GitHub Releases; aquí solo van el enlace, el tamaño y el SHA-256 (abajo, en «Información técnica»).
  Android: versión de prueba 0.2.0-beta, desde 2026-12-02. Windows: **Beta 0.2.2-beta, descarga pública desde
  2026-12-13** (release `windows-0.2.2-beta`; instalador sin firma de código, con su aviso en la página). Sin `"url"`
  en la entrada de Windows de `descargas.json`, Windows sale como «Próximamente».
- `index.html` (inicio): el botón «Descargar gratis para Windows» lleva el mismo enlace que `descargas.json`. No lo
  escribe el generador: **se cambia a mano con cada versión de Windows** (`tools\validar.ps1` falla si no coincide).
- `beta/windows/` (es, zh, en): fue, del 2026-12-12 al 2026-12-13, la descarga con código de acceso del candidato
  0.2.2-beta (instalador cifrado). Retirada al hacerse pública la descarga: las tres direcciones solo envían a
  `descargar/`. El `.bin` cifrado de entonces sigue en el historial público de git; lo que lleva dentro es el mismo
  instalador que hoy se descarga sin código.
- `activar/`: página puente para el enlace de activación (`/activar/?codigo=…` abre `yappyvoz://activar?codigo=…`).
- Antes de publicar: `pwsh tools\validar.ps1 && git add -A && git commit -m "..." && git push` (baja cada instalador y
  comprueba tamaño y SHA-256).
