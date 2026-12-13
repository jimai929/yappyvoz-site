# Ya Pagó (antes YappyVoz) — sitio

Página informativa y política de privacidad de Ya Pagó (GitHub Pages). Sin scripts externos.

- `descargar/` (es, zh, en): se generan con `python tools/generar_descargar.py` a partir de `descargas.json`. Los instaladores
  están en GitHub Releases; aquí solo van el enlace, el tamaño y el SHA-256. Desde 2026-12-02 solo Android (versión de
  prueba 0.2.0-beta); Windows sale como «Próximamente» (`"windows": {"proximamente": true}`).
- `beta/windows/` (es, zh, en): descarga, **con código de acceso**, del instalador de Windows de una versión de prueba
  (sin firma de código, todavía sin publicar). Este repositorio y el sitio son públicos: el instalador no está aquí tal
  cual, sino cifrado con el código (`beta/windows/*.bin`, AES-256-GCM; `python tools/cifrar_beta.py`, que no escribe el
  código ni aquí ni en la pantalla). La página lo descarga, lo abre en el navegador con el código, comprueba el SHA-256 y
  lo guarda; sin el código no se puede abrir. Las páginas se generan con `python tools/generar_beta.py` a partir de
  `beta.json`, no se enlazan desde el resto del sitio y piden a los buscadores que no las indexen. El código de acceso
  se guarda fuera del repositorio, se da a cada persona por separado y se escribe a mano en la página (no va en el
  enlace). **Lo que se sube no se puede retirar del todo:** el `.bin` queda en el historial público de git, y quien
  tenga el código de esa versión podrá abrirla siempre. Borrar el `.bin` o cifrarlo de nuevo con otro código solo quita
  la descarga de la página (y cada `.bin` nuevo añade su tamaño al historial); quitarlo de verdad exige reescribir el
  historial.
- `activar/`: página puente para el enlace de activación (`/activar/?codigo=…` abre `yappyvoz://activar?codigo=…`).
- Antes de publicar: `pwsh tools\validar.ps1 && git add -A && git commit -m "..." && git push` (baja cada instalador y
  comprueba tamaño y SHA-256).
