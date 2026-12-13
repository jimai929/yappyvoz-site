"""
Genera beta/windows/index.html (es), beta/windows/zh/ y beta/windows/en/ a partir de beta.json: la página de descarga,
con código de acceso, del instalador de Windows de una versión de prueba (sin firma de código, todavía sin publicar).

  python tools/generar_beta.py              escribe las tres páginas
  python tools/generar_beta.py --comprobar  no escribe: falla si alguna página no coincide con beta.json

Este sitio es público: el instalador no está aquí tal cual, sino cifrado (tools/cifrar_beta.py, formato YPB1). La página
lo descarga de este mismo sitio, lo abre en el navegador con el código de acceso, comprueba el SHA-256 y lo guarda. El
código se escribe a mano en la página y no sale del navegador (a propósito no se admite en el enlace: quedaría en el
historial). Sin scripts ni recursos externos. Las páginas no se enlazan desde el resto del sitio y
piden a los buscadores que no las indexen.
"""
import base64
import hashlib
import html
import json
import sys
from pathlib import Path

from generar_descargar import CSS, NOMBRES, RAIZ, T as T_DESCARGAR, mb

BASE = "/beta/windows/"
RUTAS = {"es": "beta/windows/index.html", "zh": "beta/windows/zh/index.html", "en": "beta/windows/en/index.html"}
LARGO_CODIGO = 20  # el de tools/cifrar_beta.py

T = {
    "es": {
        "titulo": "Ya Pagó para Windows — versión de prueba",
        "desc": "Descarga de la versión de prueba de Ya Pagó para Windows, con código de acceso.",
        "beta": "Versión de prueba {version} · acceso con código",
        "sub": "Ya Pagó dice en voz alta los pagos que le llegan por Yappy. Esta página es solo para las personas a las que dimos un código de acceso: por favor, no la comparta.",
        "sin_firma": "<strong>Versión de prueba sin firma digital.</strong> Este instalador todavía no lleva firma de código. Por eso Windows puede mostrar un aviso al descargarlo o al abrirlo y, en algunos equipos, puede bloquearlo. <strong>No desactive ninguna protección de Windows</strong> (SmartScreen, antivirus, Control inteligente de aplicaciones): si Windows no le deja instalar, deténgase y avísenos.",
        "h_bajar": "Descargar", "archivo": "Archivo", "bytes": "{n} bytes", "miles": " ",
        "etiqueta": "Código de acceso", "boton": "Descargar para Windows",
        "guardar": "Si el archivo no empezó a guardarse solo, pulse aquí: guardar {archivo}",
        "nota_cifrado": "El archivo viaja cifrado. Su navegador lo abre con el código, comprueba que el SHA-256 es el de arriba y solo entonces lo guarda. El código no sale de su navegador.",
        "h_necesita": "Qué necesita",
        "necesita": [
            "Una computadora con Windows 10 (22H2) o Windows 11 de 64 bits, con altavoces.",
            "Internet.",
            "La cuenta de Gmail a la que Yappy envía los avisos de pago de su negocio.",
            "La computadora encendida y con la sesión de Windows iniciada mientras quiera oír los pagos.",
        ],
        "h_instalar": "Instalar",
        "instalar": [
            "Escriba el código de acceso y pulse <strong>Descargar para Windows</strong>. Espere a que termine: el archivo <code>{archivo}</code> queda en la carpeta <em>Descargas</em>.",
            "Si el navegador avisa de que el archivo «no se descarga habitualmente», elija conservarlo (<strong>Conservar</strong>; en Edge: «…» → <strong>Conservar</strong> → <strong>Mostrar más</strong> → <strong>Conservar de todos modos</strong>).",
            "Abra el archivo. <strong>No pide contraseña de administrador</strong>; si Windows se la pide, cancele y avísenos.",
            "Si aparece «Windows protegió su PC» (es Microsoft Defender SmartScreen: sale con programas nuevos que todavía ha descargado poca gente): pulse <strong>Más información</strong>, compruebe que el archivo es <code>{archivo}</code> y pulse <strong>Ejecutar de todas formas</strong>.",
            "Al terminar se abre el asistente de Ya Pagó. La <strong>prueba gratis de 3 días</strong> empieza sola (una por computadora). Siga los pasos: voz, conectar Gmail (permiso de solo lectura) e inicio automático.",
        ],
        "h_bloqueo": "Si Windows no le deja instalar o abrir Ya Pagó",
        "bloqueo": [
            "<strong>Control inteligente de aplicaciones</strong> (Smart App Control, en algunos equipos con Windows 11): la ventana dice que bloqueó el archivo y no tiene botón para continuar. Puede salir al instalar o, más tarde, al abrir Ya Pagó. <strong>No lo desactive</strong>: protege su equipo, y puede que después no se pueda volver a activar sin reinstalar Windows. Haga una foto del mensaje y avísenos.",
            "<strong>Antivirus</strong>: no lo desactive ni añada excepciones. Haga una foto del aviso y envíenosla.",
        ],
        "contacto": "Escríbanos por WhatsApp al <strong>6004-0750</strong>.",
        "h_datos": "Qué envía esta versión",
        "datos": [
            "Ya Pagó lee los avisos de pago directamente de su Gmail (Google), con permiso de solo lectura. Los pagos se guardan solo en su computadora; ni los correos ni los pagos se envían a ningún otro servidor.",
            "<strong>Prueba gratis:</strong> al abrirse sin un código de activación, Ya Pagó pide la prueba a nuestro servidor de pruebas (alojado en Cloudflare). Envía solo el <strong>código de este equipo</strong> (el que muestra el programa al activar: un identificador calculado a partir del equipo, que no contiene su nombre, su correo ni sus pagos), la plataforma (Windows) y la versión del programa. El servidor guarda el código del equipo, la fecha en que empezó la prueba y la plataforma, para que cada equipo tenga una sola prueba; no guarda su dirección IP en su base de datos. Para evitar abusos, Cloudflare cuenta durante un minuto las peticiones que llegan desde cada dirección IP, y el servidor anota durante unos días un registro técnico de cada petición (plataforma, resultado y los últimos 4 caracteres del código del equipo).",
            "<strong>Actualizaciones:</strong> de vez en cuando Ya Pagó consulta este sitio para saber si hay una versión nueva y, si la hay, la descarga de GitHub. Solo envía el nombre y la versión del programa.",
            "<strong>Fecha:</strong> para comprobar la fecha sin depender del reloj de la computadora, Ya Pagó consulta, como mucho una vez por hora, la hora de un servidor de Google. Esa consulta no lleva ningún dato suyo.",
            "<strong>WhatsApp:</strong> los botones de ayuda y de compra abren WhatsApp con un mensaje ya escrito (el código de este equipo, o la versión de Windows y la del programa). Al pulsarlos, ese mensaje va en la dirección que se abre en WhatsApp; enviarlo lo decide usted.",
            "Como en cualquier conexión de internet, esos servicios (Google, Cloudflare y GitHub) ven la dirección IP desde la que se conecta.",
            "Esta página se sirve desde GitHub. El código de acceso se comprueba en su navegador y no se envía a ningún sitio.",
            "La prueba gratis, las actualizaciones y la consulta de la fecha son nuevas en la versión de Windows y todavía no figuran en la <a href=\"{privacidad}\">política de privacidad</a> publicada.",
        ],
        "h_comprobar": "Comprobar la descarga (opcional)",
        "comprobar": "La página ya comprueba el SHA-256 antes de guardar el archivo. Para comprobarlo usted mismo, en PowerShell: <code>Get-FileHash $HOME\\Downloads\\{archivo} -Algorithm SHA256</code> tiene que dar exactamente el SHA-256 de arriba.",
        "js": {
            "navegador": "Esta página necesita JavaScript y un navegador actual (Edge, Chrome o Firefox).",
            "falta": "Escriba el código de acceso completo (20 letras y cifras).",
            "comprobando": "Comprobando el código…",
            "codigo": "El código de acceso no es correcto. Revíselo y vuelva a intentarlo.",
            "bajando": "Descargando… {p} %",
            "abriendo": "Abriendo y comprobando el archivo…",
            "listo": "Listo: SHA-256 comprobado. El archivo {archivo} se está guardando en Descargas.",
            "red": "No se pudo descargar el archivo. Revise la conexión a internet y vuelva a intentarlo.",
            "archivo": "El archivo descargado no es el esperado. Vuelva a cargar la página e inténtelo de nuevo; si sigue igual, avísenos.",
            "error": "No se pudo completar la descarga. Vuelva a cargar la página e inténtelo de nuevo.",
        },
    },
    "zh": {
        "titulo": "Ya Pagó Windows 版 — 测试版",
        "desc": "Ya Pagó Windows 测试版下载，需要访问码。",
        "beta": "测试版 {version} · 凭访问码下载",
        "sub": "Ya Pagó 会把 Yappy 收到的款项用语音播报出来。本页面只提供给拿到访问码的人，请不要转发。",
        "sin_firma": "<strong>未签名的测试版。</strong>这个安装包还没有代码签名，所以 Windows 在下载或打开它时可能弹出警告，个别电脑可能直接拦截。<strong>请不要关闭 Windows 的任何防护</strong>（SmartScreen、杀毒软件、智能应用控制）：如果 Windows 不让安装，请停下来并联系我们。",
        "h_bajar": "下载", "archivo": "文件", "bytes": "{n} 字节", "miles": ",",
        "etiqueta": "访问码", "boton": "下载 Windows 版",
        "guardar": "如果文件没有自动开始保存，请点这里：保存 {archivo}",
        "nota_cifrado": "文件是加密传输的。浏览器用访问码解开文件，核对 SHA-256 与上面一致后才保存。访问码不会离开您的浏览器。",
        "h_necesita": "需要准备",
        "necesita": [
            "一台 64 位 Windows 10（22H2）或 Windows 11 电脑，带音箱或喇叭。",
            "能上网。",
            "Yappy 给您店里发收款通知的那个 Gmail 账号。",
            "想听到收款播报的时候，电脑要开着，并且已经登录 Windows。",
        ],
        "h_instalar": "安装",
        "instalar": [
            "输入访问码，点<strong>下载 Windows 版</strong>，等它完成：文件 <code>{archivo}</code> 会保存在<em>下载</em>文件夹。",
            "如果浏览器提示这个文件“不常下载”，请选择保留（<strong>保留</strong>；在 Edge 里是：“…” → <strong>保留</strong> → <strong>显示更多</strong> → <strong>仍然保留</strong>）。",
            "打开这个文件。<strong>安装不需要管理员密码</strong>；如果 Windows 要求输入，请取消并联系我们。",
            "如果出现“Windows 已保护你的电脑”（这是 Microsoft Defender SmartScreen，下载人数还不多的新程序都会出现）：点<strong>更多信息</strong>，确认文件名是 <code>{archivo}</code>，再点<strong>仍要运行</strong>。",
            "安装完成后会自动打开 Ya Pagó 向导。<strong>3 天免费试用</strong>自动开始（每台电脑一次）。按步骤完成：语音、连接 Gmail（只读权限）、开机自动运行。",
        ],
        "h_bloqueo": "如果 Windows 不让安装或不让打开 Ya Pagó",
        "bloqueo": [
            "<strong>智能应用控制</strong>（Smart App Control，部分 Windows 11 电脑开启）：窗口提示已阻止这个文件，而且没有继续的按钮。安装时可能出现，装好以后打开 Ya Pagó 时也可能出现。<strong>请不要关闭它</strong>：它在保护您的电脑，而且关闭后可能要重装 Windows 才能再开启。请把提示拍照发给我们。",
            "<strong>杀毒软件</strong>：不要关闭，也不要自行添加例外。请把提示拍照发给我们。",
        ],
        "contacto": "WhatsApp 联系我们：<strong>6004-0750</strong>。",
        "h_datos": "这个版本会发送什么",
        "datos": [
            "Ya Pagó 直接从您的 Gmail（Google）读取收款通知，只有只读权限。收款记录只保存在您自己的电脑上；邮件和收款都不会发送到其它任何服务器。",
            "<strong>免费试用：</strong>没有激活码就打开时，Ya Pagó 会向我们的试用服务器（托管在 Cloudflare）申请试用。只发送<strong>本机的设备码</strong>（激活时程序显示的那一串：根据设备算出来的编号，不含您的姓名、邮箱和收款）、平台（Windows）和程序版本。服务器保存设备码、试用开始日期和平台，用来保证每台设备只试用一次；数据库里不保存您的 IP 地址。为防止滥用，Cloudflare 会在一分钟内按 IP 地址统计请求次数；服务器还会把每次请求的技术日志（平台、结果和设备码的最后 4 位）保留几天。",
            "<strong>更新：</strong>Ya Pagó 会不时访问本网站查看有没有新版本，有的话从 GitHub 下载。只发送程序的名称和版本。",
            "<strong>日期：</strong>为了不依赖电脑自己的时钟来确认日期，Ya Pagó 最多每小时向 Google 的一台服务器查询一次时间。这个请求不带您的任何数据。",
            "<strong>WhatsApp：</strong>“帮助”和“购买”按钮会打开 WhatsApp，并带上一条写好的消息（本机的设备码，或者 Windows 版本和程序版本）。点按钮时，这条消息就包含在打开 WhatsApp 的网址里；发不发由您决定。",
            "和任何网络连接一样，这些服务（Google、Cloudflare 和 GitHub）能看到您连接时的 IP 地址。",
            "本页面由 GitHub 提供。访问码只在您的浏览器里核对，不会发送到任何地方。",
            "免费试用、更新和查询日期这三项是 Windows 版新增的，已发布的<a href=\"{privacidad}\">隐私政策</a>里还没有写。",
        ],
        "h_comprobar": "核对下载的文件（可选）",
        "comprobar": "页面在保存文件前已经核对过 SHA-256。想自己再核对一次，可以在 PowerShell 里运行 <code>Get-FileHash $HOME\\Downloads\\{archivo} -Algorithm SHA256</code>，结果必须和上面的 SHA-256 完全一致。",
        "js": {
            "navegador": "本页面需要 JavaScript 和较新的浏览器（Edge、Chrome 或 Firefox）。",
            "falta": "请输入完整的访问码（20 位字母和数字）。",
            "comprobando": "正在核对访问码…",
            "codigo": "访问码不正确，请检查后重试。",
            "bajando": "正在下载… {p}%",
            "abriendo": "正在解开并核对文件…",
            "listo": "完成：SHA-256 核对一致。文件 {archivo} 正在保存到“下载”文件夹。",
            "red": "文件下载失败。请检查网络后重试。",
            "archivo": "下载到的文件不对。请刷新页面重试；如果还是这样，请联系我们。",
            "error": "下载没有完成。请刷新页面重试。",
        },
    },
    "en": {
        "titulo": "Ya Pagó for Windows — test version",
        "desc": "Download of the Ya Pagó test version for Windows, with an access code.",
        "beta": "Test version {version} · access code required",
        "sub": "Ya Pagó says out loud the payments you receive through Yappy. This page is only for people we gave an access code to: please do not share it.",
        "sin_firma": "<strong>Unsigned test version.</strong> This installer is not code-signed yet. That is why Windows may show a warning when you download or open it and, on some computers, may block it. <strong>Do not turn off any Windows protection</strong> (SmartScreen, antivirus, Smart App Control): if Windows does not let you install, stop and contact us.",
        "h_bajar": "Download", "archivo": "File", "bytes": "{n} bytes", "miles": ",",
        "etiqueta": "Access code", "boton": "Download for Windows",
        "guardar": "If the file did not start saving by itself, click here: save {archivo}",
        "nota_cifrado": "The file travels encrypted. Your browser opens it with the code, checks that the SHA-256 is the one above and only then saves it. The code never leaves your browser.",
        "h_necesita": "What you need",
        "necesita": [
            "A computer with 64-bit Windows 10 (22H2) or Windows 11, with speakers.",
            "Internet.",
            "The Gmail account where Yappy sends your business's payment notices.",
            "The computer on and signed in to Windows whenever you want to hear the payments.",
        ],
        "h_instalar": "Install",
        "instalar": [
            "Type the access code and click <strong>Download for Windows</strong>. Wait until it finishes: the file <code>{archivo}</code> is saved in the <em>Downloads</em> folder.",
            "If the browser warns that the file “isn't commonly downloaded”, choose to keep it (<strong>Keep</strong>; in Edge: “…” → <strong>Keep</strong> → <strong>Show more</strong> → <strong>Keep anyway</strong>).",
            "Open the file. <strong>It does not ask for an administrator password</strong>; if Windows asks for one, cancel and contact us.",
            "If “Windows protected your PC” appears (this is Microsoft Defender SmartScreen; it shows up for new programs that few people have downloaded yet): click <strong>More info</strong>, check that the file is <code>{archivo}</code> and click <strong>Run anyway</strong>.",
            "When it finishes, the Ya Pagó setup assistant opens. The <strong>3-day free trial</strong> starts by itself (one per computer). Follow the steps: voice, connect Gmail (read-only permission) and automatic start.",
        ],
        "h_bloqueo": "If Windows does not let you install or open Ya Pagó",
        "bloqueo": [
            "<strong>Smart App Control</strong> (on some Windows 11 computers): the window says it blocked the file and has no button to continue. It can appear when installing or, later, when opening Ya Pagó. <strong>Do not turn it off</strong>: it protects your computer, and afterwards you may not be able to turn it back on without reinstalling Windows. Take a photo of the message and contact us.",
            "<strong>Antivirus</strong>: do not turn it off or add exceptions. Take a photo of the warning and send it to us.",
        ],
        "contacto": "Write to us on WhatsApp: <strong>6004-0750</strong>.",
        "h_datos": "What this version sends",
        "datos": [
            "Ya Pagó reads the payment notices directly from your Gmail (Google), with read-only permission. The payments are stored only on your own computer; neither the emails nor the payments are sent to any other server.",
            "<strong>Free trial:</strong> when it opens without an activation code, Ya Pagó requests the trial from our trial server (hosted on Cloudflare). It sends only <strong>this device's code</strong> (the one the program shows when activating: an identifier computed from the device, which does not contain your name, your email or your payments), the platform (Windows) and the program version. The server stores the device code, the date the trial started and the platform, so that each device gets a single trial; it does not store your IP address in its database. To prevent abuse, Cloudflare counts the requests coming from each IP address for one minute, and the server keeps a technical log of each request for a few days (platform, result and the last 4 characters of the device code).",
            "<strong>Updates:</strong> from time to time Ya Pagó checks this site to see whether there is a new version and, if there is, downloads it from GitHub. It sends only the program's name and version.",
            "<strong>Date:</strong> to check the date without relying on the computer's clock, Ya Pagó asks a Google server for the time, at most once an hour. That request carries none of your data.",
            "<strong>WhatsApp:</strong> the help and purchase buttons open WhatsApp with a message already written (this device's code, or the Windows version and the program version). When you click them, that message goes in the address that opens in WhatsApp; whether to send it is up to you.",
            "As with any internet connection, those services (Google, Cloudflare and GitHub) see the IP address you connect from.",
            "This page is served from GitHub. The access code is checked in your browser and is not sent anywhere.",
            "The free trial, the updates and the date check are new in the Windows version and are not yet in the published <a href=\"{privacidad}\">privacy policy</a>.",
        ],
        "h_comprobar": "Check the download (optional)",
        "comprobar": "The page already checks the SHA-256 before saving the file. To check it yourself, in PowerShell: <code>Get-FileHash $HOME\\Downloads\\{archivo} -Algorithm SHA256</code> must give exactly the SHA-256 above.",
        "js": {
            "navegador": "This page needs JavaScript and a current browser (Edge, Chrome or Firefox).",
            "falta": "Type the complete access code (20 letters and digits).",
            "comprobando": "Checking the code…",
            "codigo": "The access code is not correct. Check it and try again.",
            "bajando": "Downloading… {p}%",
            "abriendo": "Opening and checking the file…",
            "listo": "Done: SHA-256 checked. The file {archivo} is being saved to Downloads.",
            "red": "The file could not be downloaded. Check your internet connection and try again.",
            "archivo": "The downloaded file is not the expected one. Reload the page and try again; if it happens again, contact us.",
            "error": "The download could not be completed. Reload the page and try again.",
        },
    },
}

CSS_BETA = """    .acceso { background: #fff; border: 1px solid #ddd; border-radius: 8px; padding: 16px; margin: 12px 0; }
    .acceso label { display: block; font-weight: 700; margin: 0 0 6px; }
    .acceso input { box-sizing: border-box; width: 100%; max-width: 380px; font: inherit; font-size: 1.15rem; letter-spacing: 0.04em; padding: 10px 12px; border: 1px solid #888; border-radius: 6px; }
    button.boton { border: 0; cursor: pointer; font-family: inherit; display: block; margin: 14px 0 4px; }
    button.boton[disabled] { opacity: 0.5; cursor: default; }
    progress { display: block; width: 100%; max-width: 380px; height: 14px; margin: 10px 0 0; }
    .estado { min-height: 1.6em; margin: 10px 0 0; font-weight: 700; }
    .estado.mal { color: #b3261e; }
    .estado.bien { color: #1f7a5c; }
    .nota { color: #555; font-size: 0.9rem; margin: 8px 0 0; }
    .sinfirma { margin: 0 0 8px; }
    code { font-family: Consolas, "Cascadia Mono", "Courier New", monospace; }
    ul { padding-left: 22px; } ul > li { margin: 8px 0; }
    [hidden] { display: none !important; }
"""

# Lo que hace la página: 1) deriva la llave del código (PBKDF2); 2) con el verificador sabe si el código es correcto,
# sin descargar nada; 3) descarga el archivo cifrado de este mismo sitio; 4) lo abre (AES-GCM), comprueba el tamaño y el
# SHA-256 del instalador y 5) lo guarda. C y T llegan como JSON desde generar_beta.py.
GUION = """
(function () {
  "use strict";
  var C = __C__;
  var T = __T__;
  var formulario = document.getElementById("acceso"), campo = document.getElementById("codigo"),
      boton = document.getElementById("bajar"), estado = document.getElementById("estado"),
      barra = document.getElementById("barra"), guardar = document.getElementById("guardar");
  var descargado = null, enlace = null;

  function decir(texto, clase) { estado.textContent = texto; estado.className = "estado" + (clase ? " " + clase : ""); }
  function normalizar(s) { return s.toUpperCase().replace(/[^0-9A-Z]/g, ""); }
  function deHex(h) { var b = new Uint8Array(h.length / 2); for (var i = 0; i < b.length; i++) b[i] = parseInt(h.substr(2 * i, 2), 16); return b; }
  function aHex(d) { var b = new Uint8Array(d), s = ""; for (var i = 0; i < b.length; i++) s += (b[i] < 16 ? "0" : "") + b[i].toString(16); return s; }
  function Fallo(tipo) { this.tipo = tipo; }

  async function llave(codigo) {
    var base = await crypto.subtle.importKey("raw", new TextEncoder().encode(codigo), "PBKDF2", false, ["deriveKey"]);
    return crypto.subtle.deriveKey({ name: "PBKDF2", salt: deHex(C.sal), iterations: C.iteraciones, hash: "SHA-256" },
      base, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
  }

  // El contenido, o null si la llave no es la de estos datos (o los datos están cambiados)
  async function abrir(clave, nonce, datos, asociado) {
    try {
      return await crypto.subtle.decrypt({ name: "AES-GCM", iv: nonce, additionalData: asociado, tagLength: 128 }, clave, datos);
    } catch (e) {
      return null;
    }
  }

  async function descargar() {
    if (descargado) return descargado;
    var r = await fetch(C.url, { credentials: "omit" });
    if (!r.ok) throw new Fallo("red");
    var datos = new Uint8Array(C.bytesCifrado), n = 0;
    if (r.body && r.body.getReader) {
      var lector = r.body.getReader();
      for (;;) {
        var parte = await lector.read();
        if (parte.done) break;
        if (n + parte.value.length > datos.length) throw new Fallo("archivo");
        datos.set(parte.value, n);
        n += parte.value.length;
        barra.value = Math.floor(100 * n / datos.length);
        decir(T.bajando.replace("{p}", barra.value));
      }
    } else {
      var todo = new Uint8Array(await r.arrayBuffer());
      if (todo.length !== datos.length) throw new Fallo("archivo");
      datos = todo;
      n = todo.length;
    }
    if (n !== datos.length) throw new Fallo("archivo");
    descargado = datos;
    return datos;
  }

  async function alPulsar() {
    var codigo = normalizar(campo.value);
    if (codigo.length < C.largo) throw new Fallo("falta");
    decir(T.comprobando);
    var clave = await llave(codigo), v = deHex(C.verificador);
    if (!(await abrir(clave, v.subarray(0, 12), v.subarray(12), new TextEncoder().encode(C.formato + "v")))) throw new Fallo("codigo");
    barra.value = 0;
    barra.hidden = false;
    var datos = await descargar();
    if (new TextDecoder().decode(datos.subarray(0, 4)) !== C.formato || aHex(datos.subarray(4, 20)) !== C.sal) throw new Fallo("archivo");
    decir(T.abriendo);
    var claro = await abrir(clave, datos.subarray(20, 32), datos.subarray(32), datos.subarray(0, 32));
    if (!claro || claro.byteLength !== C.bytes) throw new Fallo("archivo");
    if (aHex(await crypto.subtle.digest("SHA-256", claro)) !== C.sha256) throw new Fallo("archivo");
    descargado = null;
    if (enlace) URL.revokeObjectURL(enlace);
    enlace = URL.createObjectURL(new Blob([claro], { type: "application/octet-stream" }));
    guardar.href = enlace;
    guardar.download = C.archivo;
    guardar.hidden = false;
    barra.hidden = true;
    decir(T.listo, "bien");
    guardar.click();
  }

  if (!(window.crypto && crypto.subtle && window.fetch && window.TextEncoder && window.Blob && window.URL && URL.createObjectURL)) {
    decir(T.navegador, "mal");
    return;
  }
  formulario.addEventListener("submit", function (e) {
    e.preventDefault();
    if (boton.disabled) return;
    boton.disabled = true;
    guardar.hidden = true;
    alPulsar().catch(function (err) {
      barra.hidden = true;
      decir(err instanceof Fallo ? T[err.tipo] : err instanceof TypeError ? T.red : T.error, "mal");
    }).then(function () { boton.disabled = false; });
  });
  decir("");
  boton.disabled = false;
})();
"""


def con_miles(n: int, separador: str) -> str:
    return f"{n:,}".replace(",", separador)


def guion(idioma: str, w: dict) -> str:
    c = w["cifrado"]
    config = {"archivo": w["archivo"], "url": BASE + c["archivo"], "bytes": w["bytes"], "sha256": w["sha256"].lower(),
              "bytesCifrado": c["bytes"], "formato": c["formato"], "iteraciones": c["iteraciones"], "sal": c["sal"],
              "verificador": c["verificador"], "largo": LARGO_CODIGO}
    textos = {k: v.replace("{archivo}", w["archivo"]) for k, v in T[idioma]["js"].items()}

    def js(x) -> str:
        return json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    return GUION.replace("__C__", js(config)).replace("__T__", js(textos))


def pagina(idioma: str, beta: dict) -> str:
    t, w, d = T[idioma], beta["windows"], T_DESCARGAR[idioma]
    archivo = html.escape(w["archivo"])
    arriba = "../../" if idioma == "es" else "../../../"
    privacidad = f'{arriba}privacidad/{"" if idioma == "es" else idioma + "/"}'
    idiomas = " · ".join(f"<strong>{n}</strong>" if c == idioma else
                         f'<a href="{BASE}{"" if c == "es" else c + "/"}" lang="{c}" hreflang="{c}">{n}</a>' for c, n in NOMBRES.items())

    def lista(clave: str, etiqueta: str) -> str:
        filas = "\n".join(f"    <li>{x.replace('{archivo}', archivo).replace('{privacidad}', privacidad)}</li>" for x in t[clave])
        return f"  <{etiqueta}>\n{filas}\n  </{etiqueta}>"
    codigo = guion(idioma, w)
    huella = base64.b64encode(hashlib.sha256(codigo.encode("utf-8")).digest()).decode("ascii")
    politica = (f"default-src 'none'; script-src 'sha256-{huella}'; style-src 'unsafe-inline'; connect-src 'self'; "
                "base-uri 'none'; form-action 'none'")
    return f"""<!DOCTYPE html>
<html lang="{idioma}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <meta name="referrer" content="no-referrer">
  <meta http-equiv="Content-Security-Policy" content="{politica}">
  <title>{t["titulo"]}</title>
  <meta name="description" content="{html.escape(t["desc"])}">
  <style>{CSS}{CSS_BETA}  </style>
</head>
<body>
<main>
  <p class="idiomas">{idiomas}</p>
  <h1>{t["titulo"]}</h1>
  <p class="beta">{t["beta"].format(version=html.escape(w["version"]))}</p>
  <p class="sub">{t["sub"]}</p>
  <div class="aviso sinfirma">{t["sin_firma"]}</div>

  <h2 id="descargar">{t["h_bajar"]}</h2>
  <p class="datos">{t["archivo"]} <code>{archivo}</code> · {d["version"]} {html.escape(w["version"])} · {d["tamano"]} {mb(w["bytes"])} ({t["bytes"].format(n=con_miles(w["bytes"], t["miles"]))})<br>
    {d["sha"]}: <code>{w["sha256"].lower()}</code></p>
  <form class="acceso" id="acceso" autocomplete="off">
    <label for="codigo">{t["etiqueta"]}</label>
    <input id="codigo" type="text" maxlength="40" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="XXXXX-XXXXX-XXXXX-XXXXX">
    <button class="boton" id="bajar" type="submit" disabled>{t["boton"]}</button>
    <progress id="barra" max="100" value="0" hidden></progress>
    <p class="estado mal" id="estado" role="status" aria-live="polite">{t["js"]["navegador"]}</p>
    <p class="nota"><a id="guardar" href="#descargar" hidden>{t["guardar"].replace("{archivo}", archivo)}</a></p>
    <p class="nota">{t["nota_cifrado"]}</p>
  </form>

  <h2>{t["h_necesita"]}</h2>
{lista("necesita", "ul")}

  <h2>{t["h_instalar"]}</h2>
{lista("instalar", "ol")}

  <h2>{t["h_bloqueo"]}</h2>
{lista("bloqueo", "ul")}
  <p>{t["contacto"]}</p>

  <h2>{t["h_datos"]}</h2>
{lista("datos", "ul")}

  <h2>{t["h_comprobar"]}</h2>
  <p>{t["comprobar"].replace("{archivo}", archivo)}</p>

  <div class="aviso">{d["aviso"]}</div>
  <footer>© 2026 Ya Pagó · <a href="{arriba}">{d["inicio"]}</a> · <a href="{privacidad}">{d["privacidad"]}</a></footer>
</main>
<script>{codigo}</script>
</body>
</html>
"""


def main() -> int:
    beta = json.loads((RAIZ / "beta.json").read_text("utf-8"))
    mal = []
    for idioma, ruta in RUTAS.items():
        destino, texto = RAIZ / ruta, pagina(idioma, beta)
        if "--comprobar" in sys.argv:
            if not destino.exists() or destino.read_text("utf-8") != texto:
                mal.append(ruta)
        else:
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(texto, "utf-8", newline="\n")
    if mal:
        print("No coinciden con beta.json (ejecute tools/generar_beta.py):", ", ".join(mal))
        return 1
    print("beta/windows: 3 páginas", "comprobadas" if "--comprobar" in sys.argv else "escritas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
