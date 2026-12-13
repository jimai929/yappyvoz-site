"""
Genera descargar/index.html (es), descargar/zh/ y descargar/en/ a partir de descargas.json.
Ya Pagó, versión de prueba: Android (desde 2026-12-02) y Windows (desde 2026-12-13, Beta sin firma de código).
Las páginas llevan el enlace, el tamaño y el SHA-256 (abajo, en «Información técnica»). El APK de Android está en
GitHub Releases ("url"). El instalador de Windows se sirve desde este mismo sitio: con "local" en su entrada de
descargas.json (una ruta de este repositorio, descargas/windows/…), el botón baja ese archivo sin pasar por github.com;
"url" es su copia de respaldo en GitHub Releases y, sin "local", el botón lleva a ella. Solución provisional de la
fase Beta (2026-12-13). Sin "url" en la entrada de Windows, Windows sale como «Próximamente».

  python tools/generar_descargar.py            escribe las tres páginas
  python tools/generar_descargar.py --comprobar  no escribe: falla si alguna página no coincide con descargas.json

Sin scripts ni recursos externos. Si existe descargar/qr.svg (código QR de la página), se enseña.
"""
import html
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SITIO = "https://voz.gestorpro.us"
RUTAS = {"es": "descargar/index.html", "zh": "descargar/zh/index.html", "en": "descargar/en/index.html"}
NOMBRES = {"es": "Español", "zh": "中文", "en": "English"}

T = {
    "es": {
        "titulo": "Descargar Ya Pagó", "desc": "Descargue Ya Pagó para Windows o Android: dice en voz alta los pagos que le llegan por Yappy. Prueba gratis de 3 días, sin registro ni tarjeta de crédito.",
        "beta": "Versión de prueba {version}",
        "sub": "Ya Pagó dice en voz alta, de forma automática, los pagos que le llegan por Yappy. Instálelo usted mismo en unos minutos: al abrirlo, una guía le lleva paso a paso.",
        "beta_w": "Versión Beta {version} · sin firma digital", "bajar_exe": "Descargar gratis para Windows",
        "puntos": [
            "<strong>Prueba gratis de 3 días.</strong> Empieza sola la primera vez que abre el programa (una por computadora).",
            "<strong>$28 al año por equipo.</strong> Si le sirve, compra la licencia anual por WhatsApp desde el propio programa.",
            "<strong>Anuncia sola los pagos de Yappy.</strong> Cuando le llega un pago, dice el monto en voz alta por los altavoces.",
            "<strong>Sin registro y sin tarjeta de crédito.</strong> No se crea ninguna cuenta: solo conecta, con permiso de solo lectura, el Gmail donde ya recibe los avisos de Yappy.",
        ],
        "sin_firma": "<strong>Versión Beta (de prueba), todavía sin firma digital.</strong> Este instalador aún no lleva firma de código. Por eso Windows puede mostrar un aviso al descargarlo o al abrirlo y, en algunos equipos, puede bloquearlo. <strong>No desactive ninguna protección de Windows</strong> (SmartScreen, antivirus, Control inteligente de aplicaciones): si Windows no le deja instalar, deténgase y escríbanos.",
        "h_instalar": "Qué necesita y cómo instalarlo",
        "necesita": [
            "Una computadora con Windows 10 (22H2) o Windows 11 de 64 bits, con altavoces.",
            "Internet.",
            "La cuenta de Gmail a la que Yappy envía los avisos de pago de su negocio.",
            "La computadora encendida y con la sesión de Windows iniciada mientras quiera oír los pagos.",
        ],
        "instalar": [
            "Pulse <strong>Descargar gratis para Windows</strong>. El archivo <code>{archivo}</code> queda en la carpeta <em>Descargas</em>.",
            "Si el navegador avisa de que el archivo «no se descarga habitualmente», elija conservarlo (<strong>Conservar</strong>; en Edge: «…» → <strong>Conservar</strong> → <strong>Mostrar más</strong> → <strong>Conservar de todos modos</strong>).",
            "Abra el archivo. <strong>No pide contraseña de administrador</strong>; si Windows se la pide, cancele y escríbanos.",
            "Si aparece «Windows protegió su PC» (es Microsoft Defender SmartScreen: sale con programas nuevos que todavía ha descargado poca gente): pulse <strong>Más información</strong>, compruebe que el archivo es <code>{archivo}</code> y pulse <strong>Ejecutar de todas formas</strong>.",
            "Al terminar se abre el asistente de Ya Pagó. La <strong>prueba gratis de 3 días</strong> empieza sola (una por computadora). Siga los pasos: voz, conectar Gmail (permiso de solo lectura) e inicio automático.",
            "Al conectar Gmail, Google puede avisar «Google no ha verificado esta aplicación»: pulse <strong>Avanzado</strong> y continúe. El único permiso que se pide es <strong>ver</strong> sus correos (solo lectura); si se pide cualquier otro, cancele y escríbanos.",
            "Para seguir después de la prueba, pulse en el programa <strong>Comprar por WhatsApp</strong>: la licencia cuesta <strong>$28 al año por equipo</strong>. Le enviamos un enlace (o un código) que activa Ya Pagó en esa computadora.",
        ],
        "h_bloqueo": "Si Windows no le deja instalar o abrir Ya Pagó",
        "bloqueo": [
            "<strong>Control inteligente de aplicaciones</strong> (Smart App Control, en algunos equipos con Windows 11): la ventana dice que bloqueó el archivo y no tiene botón para continuar. Puede salir al instalar o, más tarde, al abrir Ya Pagó. <strong>No lo desactive</strong>: protege su equipo, y puede que después no se pueda volver a activar sin reinstalar Windows. Haga una foto del mensaje y escríbanos.",
            "<strong>Antivirus</strong>: no lo desactive ni añada excepciones. Haga una foto del aviso y envíenosla.",
        ],
        "contacto": "Escríbanos por WhatsApp al <strong>6004-0750</strong>.",
        "h_datos": "Qué datos envía la versión de Windows",
        "datos_w": [
            "Ya Pagó lee los avisos de pago directamente de su Gmail (Google), con permiso de solo lectura. Los pagos se guardan solo en su computadora; ni los correos ni los pagos se envían a ningún otro servidor.",
            "<strong>Prueba gratis:</strong> al abrirse sin un código de activación, Ya Pagó pide la prueba a nuestro servidor de pruebas (alojado en Cloudflare). Envía solo el <strong>código de este equipo</strong> (el que muestra el programa al activar: un identificador calculado a partir del equipo, que no contiene su nombre, su correo ni sus pagos), la plataforma (Windows) y la versión del programa. El servidor guarda el código del equipo, la fecha en que empezó la prueba y la plataforma, para que cada equipo tenga una sola prueba; no guarda su dirección IP en su base de datos. Para evitar abusos, Cloudflare cuenta las peticiones que llegan desde cada dirección IP en periodos de un minuto. Por cada petición, el servidor escribe además una línea técnica en el servicio de registros de Cloudflare. En esa línea nuestro servidor pone como mucho la plataforma, el resultado y los últimos 4 caracteres del código del equipo; Cloudflare puede añadirle sus propios datos técnicos de la petición y la conserva según las condiciones de ese servicio.",
            "<strong>Actualizaciones:</strong> de vez en cuando Ya Pagó consulta este sitio para saber si hay una versión nueva y, si la hay, la descarga de GitHub. Solo envía el nombre y la versión del programa.",
            "<strong>Fecha:</strong> para comprobar la fecha sin depender del reloj de la computadora, Ya Pagó consulta, como mucho una vez por hora, la hora de un servidor de Google. Esa consulta no lleva ningún dato suyo.",
            "<strong>WhatsApp:</strong> los botones de ayuda y de compra o renovación abren WhatsApp con un mensaje ya escrito. Según el botón, ese mensaje puede llevar el código de este equipo, el paso de la instalación o el motivo por el que pide ayuda, y la versión del programa y la de Windows. Al pulsarlos se abre una dirección de WhatsApp (<code>wa.me</code>) que lleva ese mensaje: esa dirección llega a WhatsApp aunque después no envíe el mensaje. Enviárnoslo lo decide usted.",
            "Como en cualquier conexión de internet, esos servicios (Google, Cloudflare, GitHub y WhatsApp) ven la dirección IP desde la que se conecta. Esta página y el instalador se sirven desde GitHub.",
            "La prueba gratis, las actualizaciones, la consulta de la fecha y los botones de WhatsApp todavía no figuran en la <a href=\"{privacidad}\">política de privacidad</a> publicada: este apartado describe lo que hace esta versión.",
        ],
        "tecnica": "Información técnica", "archivo": "Archivo", "bytes": "{n} bytes", "miles": " ", "sin_firma_corto": "sin firma de código",
        "qr": "Para abrir esta página en el teléfono, apunte la cámara a este código.",
        "android": "Android (teléfono)", "windows": "Windows (computadora)",
        "bajar_apk": "Descargar para Android",
        "version": "Versión", "tamano": "Tamaño", "sha": "SHA-256",
        "a1": "Toque <strong>Descargar para Android</strong>. Si el navegador avisa de que el archivo puede ser dañino, elija <strong>Descargar de todos modos</strong>.",
        "a2": "Abra el archivo descargado (aparece abajo en el navegador o en la carpeta <em>Descargas</em>).",
        "a3": "El teléfono preguntará si permite instalar aplicaciones de origen desconocido (desde el navegador). Permítalo según su marca:",
        "a4": "Toque <strong>Instalar</strong>. Si Play Protect pregunta, elija <strong>Instalar de todas formas</strong>.",
        "a5": "Abra <strong>Ya Pagó</strong> y siga la guía. Cuando se lo pida, encienda el <strong>acceso a las notificaciones</strong> de Ya Pagó: así oye los avisos de pago de Yappy.",
        "a6": "<strong>Honor / Huawei</strong>: Ajustes → Aplicaciones → <strong>Inicio de aplicaciones</strong>. Busque <strong>Ya Pagó</strong>, apague «Gestionar automáticamente» y deje encendidas las tres opciones (Inicio automático, Inicio secundario, Ejecutar en segundo plano). <strong>Haga lo mismo con la app Yappy.</strong> Si no, el teléfono las congela con la pantalla apagada y los pagos no suenan.",
        "a7": "Batería: deje Ya Pagó en <strong>Sin restricciones</strong> (la guía abre ese ajuste) y también Yappy: Ajustes → Aplicaciones → Yappy → Batería → <strong>Sin restricciones</strong>.",
        "proximamente": "Próximamente", "proximamente_texto": "La versión para Windows estará disponible pronto.",
        "activar": "Activación en Android",
        "activar_texto": "Ya Pagó necesita un <strong>código de activación</strong>. En la guía (o en Ajustes → Activación) toque <strong>Comprar por WhatsApp</strong>, o escríbanos por WhatsApp al <strong>6004-0750</strong>, para pedir una <strong>prueba gratis de 3 días</strong> o comprar la licencia: <strong>$28 al año por teléfono</strong>. Le enviamos un enlace; al tocarlo en el teléfono, Ya Pagó queda activado.",
        "comprobar": "Comprobar la descarga (opcional)", "comprobar_texto": "En una computadora, el SHA-256 del archivo debe ser igual al de esta sección: en Windows, PowerShell <code>Get-FileHash archivo</code>; en macOS, <code>shasum -a 256 archivo</code>.",
        "aviso": "Ya Pagó es un desarrollo independiente. <strong>No está afiliado a Yappy ni a Banco General.</strong>",
        "inicio": "Inicio", "privacidad": "Política de privacidad",
        "marcas": {
            "Honor / Huawei": ["Aparece «Por su seguridad, el teléfono no permite instalar aplicaciones de esta fuente». Toque <strong>Ajustes</strong>.",
                               "Encienda <strong>Permitir la instalación de aplicaciones</strong> y vuelva atrás.",
                               "Si aparece «Instalación de aplicaciones externas», marque que entiende el riesgo y toque <strong>Continuar</strong>."],
            "Samsung": ["Toque <strong>Ajustes</strong> en el aviso y encienda <strong>Permitir de esta fuente</strong>.",
                        "Si dice que el <em>Bloqueo automático</em> lo impide: Ajustes → Seguridad y privacidad → Bloqueo automático → apagar, e intente de nuevo."],
            "Xiaomi / Redmi / POCO": ["Toque <strong>Ajustes</strong> en el aviso y encienda <strong>Permitir de esta fuente</strong>.",
                                      "MIUI muestra una advertencia con cuenta atrás de 10 segundos: espere y toque <strong>Aceptar</strong>."],
            "Motorola": ["Toque <strong>Configuración</strong> en el aviso y encienda <strong>Permitir desde esta fuente</strong>; vuelva atrás."],
            "Otros": ["Toque <strong>Ajustes</strong> en el aviso y encienda <strong>Permitir de esta fuente</strong> (o «Instalar aplicaciones desconocidas»); vuelva atrás."],
        },
    },
    "zh": {
        "titulo": "下载 Ya Pagó", "desc": "下载 Ya Pagó（Windows 或安卓）：把通过 Yappy 收到的付款用语音播报出来。3 天免费试用，无需注册，无需信用卡。",
        "beta": "测试版 {version}",
        "sub": "Ya Pagó 会自动把通过 Yappy 收到的付款大声播报出来。几分钟就能自己装好，打开后有向导一步一步带着做。",
        "beta_w": "Beta 测试版 {version} · 无代码签名", "bajar_exe": "免费下载 Windows 版",
        "puntos": [
            "<strong>3 天免费试用。</strong>第一次打开程序时自动开始（每台电脑一次）。",
            "<strong>每台设备每年 $28。</strong>觉得好用，再在程序里通过 WhatsApp 购买年度授权。",
            "<strong>Yappy 到账自动语音播报。</strong>收到付款时，电脑音箱会把金额大声念出来。",
            "<strong>无需注册，无需信用卡。</strong>不用创建任何账号：只需以只读权限连接您已经用来接收 Yappy 通知的 Gmail。",
        ],
        "sin_firma": "<strong>Beta 测试版，尚未代码签名。</strong>这个安装包还没有代码签名，所以 Windows 在下载或打开它时可能弹出警告，个别电脑可能直接拦截。<strong>请不要关闭 Windows 的任何防护</strong>（SmartScreen、杀毒软件、智能应用控制）：如果 Windows 不让安装，请停下来并联系我们。",
        "h_instalar": "需要准备什么、怎么安装",
        "necesita": [
            "一台 64 位 Windows 10（22H2）或 Windows 11 电脑，带音箱或喇叭。",
            "能上网。",
            "Yappy 给您店里发收款通知的那个 Gmail 账号。",
            "想听到收款播报的时候，电脑要开着，并且已经登录 Windows。",
        ],
        "instalar": [
            "点<strong>免费下载 Windows 版</strong>：文件 <code>{archivo}</code> 会保存在<em>下载</em>文件夹。",
            "如果浏览器提示这个文件“不常下载”，请选择保留（<strong>保留</strong>；在 Edge 里是：“…” → <strong>保留</strong> → <strong>显示更多</strong> → <strong>仍然保留</strong>）。",
            "打开这个文件。<strong>安装不需要管理员密码</strong>；如果 Windows 要求输入，请取消并联系我们。",
            "如果出现“Windows 已保护你的电脑”（这是 Microsoft Defender SmartScreen，下载人数还不多的新程序都会出现）：点<strong>更多信息</strong>，确认文件名是 <code>{archivo}</code>，再点<strong>仍要运行</strong>。",
            "安装完成后会自动打开 Ya Pagó 向导。<strong>3 天免费试用</strong>自动开始（每台电脑一次）。按步骤完成：语音、连接 Gmail（只读权限）、开机自动运行。",
            "连接 Gmail 时，Google 可能提示“Google 尚未验证此应用”：点<strong>高级</strong>后继续。程序只申请<strong>查看</strong>邮件这一项权限（只读）；如果要求别的权限，请取消并联系我们。",
            "试用结束后想继续使用，在程序里点<strong>用 WhatsApp 购买</strong>：授权<strong>每台设备每年 $28</strong>。我们会发给您一个链接（或一段激活码），在这台电脑上激活 Ya Pagó。",
        ],
        "h_bloqueo": "如果 Windows 不让安装或不让打开 Ya Pagó",
        "bloqueo": [
            "<strong>智能应用控制</strong>（Smart App Control，部分 Windows 11 电脑开启）：窗口提示已阻止这个文件，而且没有继续的按钮。安装时可能出现，装好以后打开 Ya Pagó 时也可能出现。<strong>请不要关闭它</strong>：它在保护您的电脑，而且关闭后可能要重装 Windows 才能再开启。请把提示拍照发给我们。",
            "<strong>杀毒软件</strong>：不要关闭，也不要自行添加例外。请把提示拍照发给我们。",
        ],
        "contacto": "WhatsApp 联系我们：<strong>6004-0750</strong>。",
        "h_datos": "Windows 版会发送哪些数据",
        "datos_w": [
            "Ya Pagó 直接从您的 Gmail（Google）读取收款通知，只有只读权限。收款记录只保存在您自己的电脑上；邮件和收款都不会发送到其它任何服务器。",
            "<strong>免费试用：</strong>没有激活码就打开时，Ya Pagó 会向我们的试用服务器（托管在 Cloudflare）申请试用。只发送<strong>本机的设备码</strong>（激活时程序显示的那一串：根据设备算出来的编号，不含您的姓名、邮箱和收款）、平台（Windows）和程序版本。服务器保存设备码、试用开始日期和平台，用来保证每台设备只试用一次；数据库里不保存您的 IP 地址。为防止滥用，Cloudflare 会以一分钟为周期，按 IP 地址统计请求次数。此外，每次请求服务器都会在 Cloudflare 的日志服务里写一行技术日志。我们的服务器在这一行里最多只写平台、结果和设备码的最后 4 位；Cloudflare 可能会附加它自己的请求技术信息，并按该服务的条款保存这一行。",
            "<strong>更新：</strong>Ya Pagó 会不时访问本网站查看有没有新版本，有的话从 GitHub 下载。只发送程序的名称和版本。",
            "<strong>日期：</strong>为了不依赖电脑自己的时钟来确认日期，Ya Pagó 最多每小时向 Google 的一台服务器查询一次时间。这个请求不带您的任何数据。",
            "<strong>WhatsApp：</strong>“帮助”按钮和“购买或续费”按钮会打开 WhatsApp，并带上一条写好的消息。按钮不同，消息里可能有：本机的设备码、安装步骤或您求助的原因，以及程序版本和 Windows 版本。点按钮时会打开一个带着这条消息的 WhatsApp 网址（<code>wa.me</code>）：即使您之后没有发送消息，这个网址也已经到达 WhatsApp。发不发给我们由您决定。",
            "和任何网络连接一样，这些服务（Google、Cloudflare、GitHub 和 WhatsApp）能看到您连接时的 IP 地址。本页面和安装包都由 GitHub 提供。",
            "免费试用、更新、查询日期和 WhatsApp 按钮这几项，已发布的<a href=\"{privacidad}\">隐私政策</a>里还没有写：这个版本实际怎么做，以本节的说明为准。",
        ],
        "tecnica": "技术信息", "archivo": "文件", "bytes": "{n} 字节", "miles": ",", "sin_firma_corto": "无代码签名",
        "qr": "想在手机上打开本页，用相机扫这个码。",
        "android": "安卓（手机）", "windows": "Windows（电脑）",
        "bajar_apk": "下载安卓版",
        "version": "版本", "tamano": "大小", "sha": "SHA-256",
        "a1": "点<strong>下载安卓版</strong>。浏览器如果提示文件可能有害，选<strong>仍然下载</strong>。",
        "a2": "打开下载好的文件（浏览器底部，或“下载”文件夹里）。",
        "a3": "手机会问是否允许安装未知来源（浏览器）的应用。按你的手机品牌允许：",
        "a4": "点<strong>安装</strong>。如果 Play Protect 询问，选<strong>仍然安装</strong>。",
        "a5": "打开 <strong>Ya Pagó</strong>，跟着向导做。向导要求时，打开 Ya Pagó 的<strong>通知使用权</strong>：这样它才能听到 Yappy 的收款通知。",
        "a6": "<strong>荣耀 / 华为</strong>：设置 → 应用 → <strong>应用启动管理</strong>。找到 <strong>Ya Pagó</strong>，关掉「自动管理」，把弹出的三个开关（允许自启动、允许关联启动、允许后台活动）全部打开。<strong>对 Yappy 应用也做一样的设置。</strong>否则熄屏后手机会冻结它们，收款就不响。",
        "a7": "电池：把 Ya Pagó 设为<strong>不受限制</strong>（向导会打开这个设置），Yappy 也一样：设置 → 应用 → Yappy → 电池 → <strong>不受限制</strong>。",
        "proximamente": "即将推出", "proximamente_texto": "Windows 版很快就会提供。",
        "activar": "安卓版激活",
        "activar_texto": "Ya Pagó 需要<strong>激活码</strong>。在向导里（或 设置 → 激活）点 <strong>用 WhatsApp 购买</strong>（西语界面是 «Comprar por WhatsApp»），或者用 WhatsApp 发消息到 <strong>6004-0750</strong>，申请 <strong>3 天免费试用</strong>或购买：<strong>每部手机每年 $28</strong>。我们会回一个链接，在手机上点一下，Ya Pagó 就激活了。",
        "comprobar": "核对下载的文件（可选）", "comprobar_texto": "在电脑上核对文件的 SHA-256 是否与本节列出的相同：Windows 用 PowerShell 输入 <code>Get-FileHash 文件名</code>；macOS 用 <code>shasum -a 256 文件名</code>。",
        "aviso": "Ya Pagó 是独立开发的工具，<strong>与 Yappy 和 Banco General 没有关联。</strong>",
        "inicio": "首页", "privacidad": "隐私政策",
        "marcas": {
            "荣耀 / 华为": ["出现“为了安全，手机不允许安装此来源的应用”，点<strong>设置</strong>。",
                          "打开<strong>允许安装应用</strong>，然后返回。",
                          "如果出现“外部来源应用安装”，勾选已了解风险，点<strong>继续安装</strong>。"],
            "三星": ["在提示里点<strong>设置</strong>，打开<strong>允许来自此来源</strong>。",
                     "如果提示被“自动拦截”阻止：设置 → 安全和隐私 → 自动拦截 → 关闭，再试一次。"],
            "小米 / Redmi / POCO": ["在提示里点<strong>设置</strong>，打开<strong>允许来自此来源</strong>。",
                                    "MIUI 会显示 10 秒倒计时的警告：等它结束，点<strong>确定</strong>。"],
            "摩托罗拉": ["在提示里点<strong>设置</strong>，打开<strong>允许来自此来源</strong>，然后返回。"],
            "其他": ["在提示里点<strong>设置</strong>，打开<strong>允许来自此来源</strong>（或“安装未知应用”），然后返回。"],
        },
    },
    "en": {
        "titulo": "Download Ya Pagó", "desc": "Download Ya Pagó for Windows or Android: it says out loud the payments you receive through Yappy. 3-day free trial, no sign-up, no credit card.",
        "beta": "Test version {version}",
        "sub": "Ya Pagó automatically reads out loud the payments you receive through Yappy. Install it yourself in a few minutes: when you open it, a guide walks you through each step.",
        "beta_w": "Beta version {version} · not code-signed", "bajar_exe": "Download free for Windows",
        "puntos": [
            "<strong>3-day free trial.</strong> It starts by itself the first time you open the program (one per computer).",
            "<strong>$28 a year per device.</strong> If it works for you, buy the annual licence on WhatsApp from the program itself.",
            "<strong>Announces Yappy payments automatically.</strong> When a payment arrives, it says the amount out loud through the speakers.",
            "<strong>No sign-up, no credit card.</strong> You do not create any account: you only connect, with read-only permission, the Gmail where you already receive Yappy's notices.",
        ],
        "sin_firma": "<strong>Beta (test) version, not code-signed yet.</strong> This installer does not carry a code signature yet. That is why Windows may show a warning when you download or open it and, on some computers, may block it. <strong>Do not turn off any Windows protection</strong> (SmartScreen, antivirus, Smart App Control): if Windows does not let you install, stop and contact us.",
        "h_instalar": "What you need and how to install it",
        "necesita": [
            "A computer with 64-bit Windows 10 (22H2) or Windows 11, with speakers.",
            "Internet.",
            "The Gmail account where Yappy sends your business's payment notices.",
            "The computer on and signed in to Windows whenever you want to hear the payments.",
        ],
        "instalar": [
            "Click <strong>Download free for Windows</strong>. The file <code>{archivo}</code> is saved in the <em>Downloads</em> folder.",
            "If the browser warns that the file “isn't commonly downloaded”, choose to keep it (<strong>Keep</strong>; in Edge: “…” → <strong>Keep</strong> → <strong>Show more</strong> → <strong>Keep anyway</strong>).",
            "Open the file. <strong>It does not ask for an administrator password</strong>; if Windows asks for one, cancel and contact us.",
            "If “Windows protected your PC” appears (this is Microsoft Defender SmartScreen; it shows up for new programs that few people have downloaded yet): click <strong>More info</strong>, check that the file is <code>{archivo}</code> and click <strong>Run anyway</strong>.",
            "When it finishes, the Ya Pagó setup assistant opens. The <strong>3-day free trial</strong> starts by itself (one per computer). Follow the steps: voice, connect Gmail (read-only permission) and automatic start.",
            "When connecting Gmail, Google may warn “Google hasn't verified this app”: click <strong>Advanced</strong> and continue. The only permission requested is to <strong>view</strong> your email (read-only); if anything else is requested, cancel and contact us.",
            "To keep using it after the trial, click <strong>Buy on WhatsApp</strong> in the program: the licence costs <strong>$28 a year per device</strong>. We send you a link (or a code) that activates Ya Pagó on that computer.",
        ],
        "h_bloqueo": "If Windows does not let you install or open Ya Pagó",
        "bloqueo": [
            "<strong>Smart App Control</strong> (on some Windows 11 computers): the window says it blocked the file and has no button to continue. It can appear when installing or, later, when opening Ya Pagó. <strong>Do not turn it off</strong>: it protects your computer, and afterwards you may not be able to turn it back on without reinstalling Windows. Take a photo of the message and contact us.",
            "<strong>Antivirus</strong>: do not turn it off or add exceptions. Take a photo of the warning and send it to us.",
        ],
        "contacto": "Write to us on WhatsApp: <strong>6004-0750</strong>.",
        "h_datos": "What data the Windows version sends",
        "datos_w": [
            "Ya Pagó reads the payment notices directly from your Gmail (Google), with read-only permission. The payments are stored only on your own computer; neither the emails nor the payments are sent to any other server.",
            "<strong>Free trial:</strong> when it opens without an activation code, Ya Pagó requests the trial from our trial server (hosted on Cloudflare). It sends only <strong>this device's code</strong> (the one the program shows when activating: an identifier computed from the device, which does not contain your name, your email or your payments), the platform (Windows) and the program version. The server stores the device code, the date the trial started and the platform, so that each device gets a single trial; it does not store your IP address in its database. To prevent abuse, Cloudflare counts the requests coming from each IP address in one-minute periods. For each request the server also writes one technical line to Cloudflare's logging service. In that line our server puts at most the platform, the result and the last 4 characters of the device code; Cloudflare may add its own technical data about the request and keeps the line under the terms of that service.",
            "<strong>Updates:</strong> from time to time Ya Pagó checks this site to see whether there is a new version and, if there is, downloads it from GitHub. It sends only the program's name and version.",
            "<strong>Date:</strong> to check the date without relying on the computer's clock, Ya Pagó asks a Google server for the time, at most once an hour. That request carries none of your data.",
            "<strong>WhatsApp:</strong> the help button and the purchase or renewal button open WhatsApp with a message already written. Depending on the button, that message may carry this device's code, the installation step or the reason you are asking for help, and the program version and the Windows version. Using them opens a WhatsApp address (<code>wa.me</code>) that carries that message: that address reaches WhatsApp even if you do not send the message afterwards. Whether to send it to us is up to you.",
            "As with any internet connection, those services (Google, Cloudflare, GitHub and WhatsApp) see the IP address you connect from. This page and the installer are served from GitHub.",
            "The free trial, the updates, the date check and the WhatsApp buttons are not yet in the published <a href=\"{privacidad}\">privacy policy</a>: this section describes what this version does.",
        ],
        "tecnica": "Technical information", "archivo": "File", "bytes": "{n} bytes", "miles": ",", "sin_firma_corto": "not code-signed",
        "qr": "To open this page on your phone, point the camera at this code.",
        "android": "Android (phone)", "windows": "Windows (computer)",
        "bajar_apk": "Download for Android",
        "version": "Version", "tamano": "Size", "sha": "SHA-256",
        "a1": "Tap <strong>Download for Android</strong>. If the browser warns the file may be harmful, choose <strong>Download anyway</strong>.",
        "a2": "Open the downloaded file (at the bottom of the browser, or in the <em>Downloads</em> folder).",
        "a3": "The phone asks whether to allow installing apps from unknown sources (the browser). Allow it for your brand:",
        "a4": "Tap <strong>Install</strong>. If Play Protect asks, choose <strong>Install anyway</strong>.",
        "a5": "Open <strong>Ya Pagó</strong> and follow the guide. When it asks, turn on <strong>notification access</strong> for Ya Pagó: that is how it hears Yappy's payment notices.",
        "a6": "<strong>Honor / Huawei</strong>: Settings → Apps → <strong>App launch</strong>. Find <strong>Ya Pagó</strong>, turn off «Manage automatically» and leave the three options on (Auto-launch, Secondary launch, Run in background). <strong>Do the same for the Yappy app.</strong> Otherwise the phone freezes them with the screen off and payments are not announced.",
        "a7": "Battery: set Ya Pagó to <strong>Unrestricted</strong> (the guide opens that setting) and Yappy too: Settings → Apps → Yappy → Battery → <strong>Unrestricted</strong>.",
        "proximamente": "Coming soon", "proximamente_texto": "The Windows version will be available soon.",
        "activar": "Activation on Android",
        "activar_texto": "Ya Pagó needs an <strong>activation code</strong>. In the guide (or Settings → Activation) tap <strong>Buy on WhatsApp</strong> («Comprar por WhatsApp» in Spanish), or write to us on WhatsApp at <strong>6004-0750</strong>, to ask for a <strong>free 3-day trial</strong> or to buy the licence: <strong>$28 a year per phone</strong>. We send you a link; tap it on the phone and Ya Pagó is activated.",
        "comprobar": "Check the download (optional)", "comprobar_texto": "On a computer, the file's SHA-256 must equal the one in this section: on Windows, PowerShell <code>Get-FileHash file</code>; on macOS, <code>shasum -a 256 file</code>.",
        "aviso": "Ya Pagó is an independent project. <strong>It is not affiliated with Yappy or Banco General.</strong>",
        "inicio": "Home", "privacidad": "Privacy policy",
        "marcas": {
            "Honor / Huawei": ["“For your security, your phone is not allowed to install apps from this source” appears. Tap <strong>Settings</strong>.",
                               "Turn on <strong>Allow app installs</strong> and go back.",
                               "If “External app installation” appears, tick that you understand the risk and tap <strong>Continue</strong>."],
            "Samsung": ["Tap <strong>Settings</strong> in the notice and turn on <strong>Allow from this source</strong>.",
                        "If <em>Auto Blocker</em> stops it: Settings → Security and privacy → Auto Blocker → off, then try again."],
            "Xiaomi / Redmi / POCO": ["Tap <strong>Settings</strong> in the notice and turn on <strong>Allow from this source</strong>.",
                                      "MIUI shows a warning with a 10-second countdown: wait and tap <strong>OK</strong>."],
            "Motorola": ["Tap <strong>Settings</strong> in the notice and turn on <strong>Allow from this source</strong>; go back."],
            "Others": ["Tap <strong>Settings</strong> in the notice and turn on <strong>Allow from this source</strong> (or “Install unknown apps”); go back."],
        },
    },
}

CSS = """
    :root { color-scheme: light; }
    body { margin: 0; font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Microsoft YaHei", "PingFang SC", sans-serif; color: #1c1c1c; background: #fafafa; line-height: 1.6; }
    main { max-width: 760px; margin: 0 auto; padding: 32px 20px 56px; }
    h1 { font-size: 2rem; margin: 0 0 8px; }
    h2 { font-size: 1.35rem; margin: 40px 0 8px; }
    h3 { font-size: 1.1rem; margin: 24px 0 6px; }
    .ir { margin: 0 0 8px; }
    .idiomas { margin: 0 0 20px; font-size: 0.95rem; }
    .sub { color: #555; font-size: 1.1rem; margin: 0 0 24px; }
    .boton { display: inline-block; background: #1f7a5c; color: #fff; text-decoration: none; font-weight: 700; font-size: 1.15rem; padding: 14px 28px; border-radius: 28px; margin: 8px 0; }
    .datos { color: #555; font-size: 0.9rem; margin: 4px 0 16px; }
    .datos code { word-break: break-all; }
    ol { padding-left: 22px; } ol > li { margin: 10px 0; }
    ul { padding-left: 22px; } ul > li { margin: 8px 0; }
    .puntos { list-style: none; padding: 0; margin: 12px 0 16px; display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px; }
    .puntos > li { background: #fff; border: 1px solid #ddd; border-radius: 8px; padding: 10px 14px; margin: 0; }
    .sinfirma { margin: 16px 0; }
    code { font-family: Consolas, "Cascadia Mono", "Courier New", monospace; }
    details { background: #fff; border: 1px solid #ddd; border-radius: 8px; padding: 8px 14px; margin: 8px 0; }
    summary { font-weight: 700; cursor: pointer; }
    .qr { display: flex; gap: 16px; align-items: center; background: #fff; border: 1px solid #ddd; border-radius: 8px; padding: 12px 16px; margin: 16px 0; }
    .qr img { width: 132px; height: 132px; }
    .pantallas { display: flex; flex-wrap: wrap; gap: 14px; margin: 12px 0; }
    .ss { background: #0067c0; color: #fff; width: 300px; padding: 16px 18px; border-radius: 4px; font-family: "Segoe UI", system-ui, sans-serif; font-size: 0.85rem; }
    .ss b { display: block; font-size: 1.1rem; font-weight: 600; margin: 4px 0 8px; }
    .ss small { display: block; opacity: 0.8; margin-bottom: 6px; }
    .ss u { display: inline-block; margin-top: 6px; }
    .ss .fila { text-align: right; margin-top: 18px; }
    .ss span { display: inline-block; border: 2px solid #fff; padding: 4px 12px; margin-left: 6px; }
    .ss .marca { outline: 3px solid #ffd54a; outline-offset: 3px; }
    .beta { display: inline-block; background: #fff4e5; color: #7a4b00; border: 1px solid #e6a23c; border-radius: 14px; padding: 2px 12px; font-weight: 700; font-size: 0.95rem; margin: 0 0 12px; }
    .pronto { display: inline-block; background: #eee; color: #555; font-weight: 700; padding: 10px 22px; border-radius: 24px; margin: 8px 0; }
    .aviso { background: #fff4e5; border-left: 4px solid #e6a23c; padding: 12px 16px; border-radius: 4px; margin: 32px 0 0; }
    footer { margin-top: 48px; color: #666; font-size: 0.9rem; border-top: 1px solid #ddd; padding-top: 16px; }
    a { color: #0b57d0; }
"""


def mb(n: int) -> str:
    return f"{n / 1_048_576:.1f} MB"


def con_miles(n: int, separador: str) -> str:
    return f"{n:,}".replace(",", separador)


def enlace(d: dict) -> str:
    """Adónde lleva el botón: al archivo de este mismo sitio ("local") o, si no lo hay, a "url"."""
    return "/" + d["local"] if d.get("local") else d["url"]


def datos(t: dict, nombre: str, d: dict, extra: str = "") -> str:
    return (f'<p class="datos"><strong>{nombre}</strong> · {t["archivo"]} <code>{html.escape(d["archivo"])}</code> · '
            f'{t["version"]} {html.escape(d["version"])} · {t["tamano"]} {mb(d["bytes"])} '
            f'({t["bytes"].format(n=con_miles(d["bytes"], t["miles"]))}){extra}<br>\n'
            f'    {t["sha"]}: <code>{d["sha256"].lower()}</code></p>')


def lista(elementos: list, etiqueta: str, cambios: dict) -> str:
    filas = []
    for x in elementos:
        for marca, valor in cambios.items():
            x = x.replace(marca, valor)
        filas.append(f"      <li>{x}</li>")
    return f"    <{etiqueta}>\n" + "\n".join(filas) + f"\n    </{etiqueta}>"


def windows(t: dict, w: dict, privacidad: str) -> str:
    """El apartado de Windows: con "url" en descargas.json, la descarga; sin ella, «Próximamente»."""
    if not w.get("url"):
        return (f'  <h2 id="windows">{t["windows"]}</h2>\n'
                f'  <p><span class="pronto">{t["proximamente"]}</span></p>\n'
                f'  <p>{t["proximamente_texto"]}</p>')
    cambios = {"{archivo}": html.escape(w["archivo"]), "{privacidad}": privacidad}
    puntos = "\n".join(f"    <li>{p}</li>" for p in t["puntos"])
    return f"""  <h2 id="windows">{t["windows"]}</h2>
  <p class="beta">{t["beta_w"].format(version=html.escape(w["version"]))}</p>
  <p><a class="boton" id="bajar-windows" href="{enlace(w)}"{" download" if w.get("local") else ""}>{t["bajar_exe"]}</a></p>
  <ul class="puntos">
{puntos}
  </ul>
  <div class="aviso sinfirma">{t["sin_firma"]}</div>
  <details>
    <summary>{t["h_instalar"]}</summary>
{lista(t["necesita"], "ul", cambios)}
{lista(t["instalar"], "ol", cambios)}
  </details>
  <details>
    <summary>{t["h_bloqueo"]}</summary>
{lista(t["bloqueo"], "ul", cambios)}
    <p>{t["contacto"]}</p>
  </details>
  <details>
    <summary>{t["h_datos"]}</summary>
{lista(t["datos_w"], "ul", cambios)}
  </details>"""


def pagina(idioma: str, descargas: dict) -> str:
    t, a, w = T[idioma], descargas["android"], descargas.get("windows", {})
    arriba = "../" if idioma == "es" else "../../"
    privacidad = f'{arriba}privacidad/{"" if idioma == "es" else idioma + "/"}'
    idiomas = " · ".join(f"<strong>{n}</strong>" if c == idioma else
                         f'<a href="{SITIO}/descargar/{"" if c == "es" else c + "/"}" lang="{c}" hreflang="{c}">{n}</a>' for c, n in NOMBRES.items())
    alternos = "\n".join(f'  <link rel="alternate" hreflang="{c}" href="{SITIO}/descargar/{"" if c == "es" else c + "/"}">' for c in NOMBRES)
    marcas = "\n".join(f"      <details><summary>{html.escape(m)}</summary><ol>" + "".join(f"<li>{p}</li>" for p in pasos) + "</ol></details>"
                       for m, pasos in t["marcas"].items())
    qr = (f'  <div class="qr"><img src="{SITIO}/descargar/qr.svg" alt="QR"><p>{t["qr"]}</p></div>\n'
          if (RAIZ / "descargar" / "qr.svg").exists() else "")
    tecnica = "\n  ".join(([datos(t, "Windows", w, f' · {t["sin_firma_corto"]}')] if w.get("url") else []) + [datos(t, "Android", a)])
    return f"""<!DOCTYPE html>
<html lang="{idioma}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{t["titulo"]}</title>
  <meta name="description" content="{html.escape(t["desc"])}">
{alternos}
  <style>{CSS}  </style>
</head>
<body>
<main>
  <p class="idiomas">{idiomas}</p>
  <h1>{t["titulo"]}</h1>
  <p class="sub">{t["sub"]}</p>
  <p class="ir"><a href="#windows">{t["windows"]}</a> · <a href="#android">{t["android"]}</a></p>
{qr}
{windows(t, w, privacidad)}

  <h2 id="android">{t["android"]}</h2>
  <p class="beta">{t["beta"].format(version=html.escape(a["version"]))}</p>
  <p><a class="boton" id="bajar-android" href="{a["url"]}">{t["bajar_apk"]}</a></p>
  <ol>
    <li>{t["a1"]}</li>
    <li>{t["a2"]}</li>
    <li>{t["a3"]}
{marcas}
    </li>
    <li>{t["a4"]}</li>
    <li>{t["a5"]}</li>
    <li>{t["a6"]}</li>
    <li>{t["a7"]}</li>
  </ol>
  <h3>{t["activar"]}</h3>
  <p>{t["activar_texto"]}</p>

  <h2 id="tecnica">{t["tecnica"]}</h2>
  {tecnica}
  <p class="datos">{t["comprobar"]}: {t["comprobar_texto"]}</p>

  <div class="aviso">{t["aviso"]}</div>
  <footer>© 2026 Ya Pagó · <a href="{arriba}">{t["inicio"]}</a> · <a href="{privacidad}">{t["privacidad"]}</a></footer>
</main>
</body>
</html>
"""


def main() -> int:
    descargas = json.loads((RAIZ / "descargas.json").read_text("utf-8"))
    mal = []
    for idioma, ruta in RUTAS.items():
        destino, texto = RAIZ / ruta, pagina(idioma, descargas)
        if "--comprobar" in sys.argv:
            if not destino.exists() or destino.read_text("utf-8") != texto:
                mal.append(ruta)
        else:
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(texto, "utf-8", newline="\n")
    if mal:
        print("No coinciden con descargas.json (ejecute tools/generar_descargar.py):", ", ".join(mal))
        return 1
    print("descargar: 3 páginas", "comprobadas" if "--comprobar" in sys.argv else "escritas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
