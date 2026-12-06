"""
Genera descargar/index.html (es), descargar/zh/ y descargar/en/ a partir de descargas.json.
Desde 2026-12-02: Ya Pagó, versión de prueba. Windows: «Próximamente» o, si descargas.json trae el instalador, su botón.
Los instaladores están en GitHub Releases; las páginas solo llevan el enlace, el tamaño y el SHA-256.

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
        "titulo": "Descargar Ya Pagó", "desc": "Descarga e instalación de Ya Pagó para Android, paso a paso.",
        "beta": "Versión de prueba {version}",
        "sub": "Ya Pagó dice en voz alta los pagos que le llegan por Yappy. Instálelo usted mismo en unos minutos: al abrirlo, una guía le lleva paso a paso.",
        "qr": "Para abrir esta página en el teléfono, apunte la cámara a este código.",
        "android": "Android (teléfono)", "windows": "Windows (computadora)",
        "bajar_apk": "Descargar para Android", "bajar_exe": "Descargar para Windows",
        "version": "Versión", "tamano": "Tamaño", "sha": "SHA-256",
        "a1": "Toque <strong>Descargar para Android</strong>. Si el navegador avisa de que el archivo puede ser dañino, elija <strong>Descargar de todos modos</strong>.",
        "a2": "Abra el archivo descargado (aparece abajo en el navegador o en la carpeta <em>Descargas</em>).",
        "a3": "El teléfono preguntará si permite instalar aplicaciones de origen desconocido (desde el navegador). Permítalo según su marca:",
        "a4": "Toque <strong>Instalar</strong>. Si Play Protect pregunta, elija <strong>Instalar de todas formas</strong>.",
        "a5": "Abra <strong>Ya Pagó</strong> y siga la guía. Cuando se lo pida, encienda el <strong>acceso a las notificaciones</strong> de Ya Pagó: así oye los avisos de pago de Yappy.",
        "a6": "<strong>Honor / Huawei</strong>: Ajustes → Aplicaciones → <strong>Inicio de aplicaciones</strong>. Busque <strong>Ya Pagó</strong>, apague «Gestionar automáticamente» y deje encendidas las tres opciones (Inicio automático, Inicio secundario, Ejecutar en segundo plano). <strong>Haga lo mismo con la app Yappy.</strong> Si no, el teléfono las congela con la pantalla apagada y los pagos no suenan.",
        "a7": "Batería: deje Ya Pagó en <strong>Sin restricciones</strong> (la guía abre ese ajuste) y también Yappy: Ajustes → Aplicaciones → Yappy → Batería → <strong>Sin restricciones</strong>.",
        "proximamente": "Próximamente", "proximamente_texto": "La versión para Windows estará disponible pronto.",
        "activar": "Activación",
        "activar_texto": "Ya Pagó necesita un <strong>código de activación</strong>. En la guía (o en Ajustes → Activación) toque <strong>Comprar por WhatsApp</strong>, o escríbanos por WhatsApp al <strong>6004-0750</strong>, para pedir una <strong>prueba gratis de 3 días</strong> o comprar la licencia: <strong>$28 al año por teléfono</strong>. Le enviamos un enlace; al tocarlo en el teléfono, Ya Pagó queda activado.",
        "comprobar": "Comprobar la descarga (opcional)", "comprobar_texto": "En una computadora, el SHA-256 del archivo debe ser igual al de arriba: en Windows, PowerShell <code>Get-FileHash archivo</code>; en macOS, <code>shasum -a 256 archivo</code>.",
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
        "titulo": "下载 Ya Pagó", "desc": "Ya Pagó 安卓版的下载与安装步骤。",
        "beta": "测试版 {version}",
        "sub": "Ya Pagó 会把通过 Yappy 收到的付款大声播报出来。几分钟就能自己装好，打开后有向导一步一步带着做。",
        "qr": "想在手机上打开本页，用相机扫这个码。",
        "android": "安卓（手机）", "windows": "Windows（电脑）",
        "bajar_apk": "下载安卓版", "bajar_exe": "下载 Windows 版",
        "version": "版本", "tamano": "大小", "sha": "SHA-256",
        "a1": "点<strong>下载安卓版</strong>。浏览器如果提示文件可能有害，选<strong>仍然下载</strong>。",
        "a2": "打开下载好的文件（浏览器底部，或“下载”文件夹里）。",
        "a3": "手机会问是否允许安装未知来源（浏览器）的应用。按你的手机品牌允许：",
        "a4": "点<strong>安装</strong>。如果 Play Protect 询问，选<strong>仍然安装</strong>。",
        "a5": "打开 <strong>Ya Pagó</strong>，跟着向导做。向导要求时，打开 Ya Pagó 的<strong>通知使用权</strong>：这样它才能听到 Yappy 的收款通知。",
        "a6": "<strong>荣耀 / 华为</strong>：设置 → 应用 → <strong>应用启动管理</strong>。找到 <strong>Ya Pagó</strong>，关掉「自动管理」，把弹出的三个开关（允许自启动、允许关联启动、允许后台活动）全部打开。<strong>对 Yappy 应用也做一样的设置。</strong>否则熄屏后手机会冻结它们，收款就不响。",
        "a7": "电池：把 Ya Pagó 设为<strong>不受限制</strong>（向导会打开这个设置），Yappy 也一样：设置 → 应用 → Yappy → 电池 → <strong>不受限制</strong>。",
        "proximamente": "即将推出", "proximamente_texto": "Windows 版很快就会提供。",
        "activar": "激活",
        "activar_texto": "Ya Pagó 需要<strong>激活码</strong>。在向导里（或 设置 → 激活）点 <strong>用 WhatsApp 购买</strong>（西语界面是 «Comprar por WhatsApp»），或者用 WhatsApp 发消息到 <strong>6004-0750</strong>，申请 <strong>3 天免费试用</strong>或购买：<strong>每部手机每年 $28</strong>。我们会回一个链接，在手机上点一下，Ya Pagó 就激活了。",
        "comprobar": "核对下载的文件（可选）", "comprobar_texto": "在电脑上核对文件的 SHA-256 是否与上面相同：Windows 用 PowerShell 输入 <code>Get-FileHash 文件名</code>；macOS 用 <code>shasum -a 256 文件名</code>。",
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
        "titulo": "Download Ya Pagó", "desc": "How to download and install Ya Pagó for Android, step by step.",
        "beta": "Test version {version}",
        "sub": "Ya Pagó reads out loud the payments you receive through Yappy. Install it yourself in a few minutes: when you open it, a guide walks you through each step.",
        "qr": "To open this page on your phone, point the camera at this code.",
        "android": "Android (phone)", "windows": "Windows (computer)",
        "bajar_apk": "Download for Android", "bajar_exe": "Download for Windows",
        "version": "Version", "tamano": "Size", "sha": "SHA-256",
        "a1": "Tap <strong>Download for Android</strong>. If the browser warns the file may be harmful, choose <strong>Download anyway</strong>.",
        "a2": "Open the downloaded file (at the bottom of the browser, or in the <em>Downloads</em> folder).",
        "a3": "The phone asks whether to allow installing apps from unknown sources (the browser). Allow it for your brand:",
        "a4": "Tap <strong>Install</strong>. If Play Protect asks, choose <strong>Install anyway</strong>.",
        "a5": "Open <strong>Ya Pagó</strong> and follow the guide. When it asks, turn on <strong>notification access</strong> for Ya Pagó: that is how it hears Yappy's payment notices.",
        "a6": "<strong>Honor / Huawei</strong>: Settings → Apps → <strong>App launch</strong>. Find <strong>Ya Pagó</strong>, turn off «Manage automatically» and leave the three options on (Auto-launch, Secondary launch, Run in background). <strong>Do the same for the Yappy app.</strong> Otherwise the phone freezes them with the screen off and payments are not announced.",
        "a7": "Battery: set Ya Pagó to <strong>Unrestricted</strong> (the guide opens that setting) and Yappy too: Settings → Apps → Yappy → Battery → <strong>Unrestricted</strong>.",
        "proximamente": "Coming soon", "proximamente_texto": "The Windows version will be available soon.",
        "activar": "Activation",
        "activar_texto": "Ya Pagó needs an <strong>activation code</strong>. In the guide (or Settings → Activation) tap <strong>Buy on WhatsApp</strong> («Comprar por WhatsApp» in Spanish), or write to us on WhatsApp at <strong>6004-0750</strong>, to ask for a <strong>free 3-day trial</strong> or to buy the licence: <strong>$28 a year per phone</strong>. We send you a link; tap it on the phone and Ya Pagó is activated.",
        "comprobar": "Check the download (optional)", "comprobar_texto": "On a computer, the file's SHA-256 must equal the one above: on Windows, PowerShell <code>Get-FileHash file</code>; on macOS, <code>shasum -a 256 file</code>.",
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
    .idiomas { margin: 0 0 20px; font-size: 0.95rem; }
    .sub { color: #555; font-size: 1.1rem; margin: 0 0 24px; }
    .boton { display: inline-block; background: #1f7a5c; color: #fff; text-decoration: none; font-weight: 700; font-size: 1.15rem; padding: 14px 28px; border-radius: 28px; margin: 8px 0; }
    .datos { color: #555; font-size: 0.9rem; margin: 4px 0 16px; }
    .datos code { word-break: break-all; }
    ol { padding-left: 22px; } ol > li { margin: 10px 0; }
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


def datos(t: dict, d: dict) -> str:
    return (f'<p class="datos">{t["version"]} {html.escape(d["version"])} · {t["tamano"]} {mb(d["bytes"])}<br>'
            f'{t["sha"]}: <code>{d["sha256"].lower()}</code></p>')


def pagina(idioma: str, descargas: dict) -> str:
    t, a, w = T[idioma], descargas["android"], descargas["windows"]
    # Windows: con {"proximamente": true} sale «Próximamente», sin descarga; con los datos del instalador, el botón
    if w.get("proximamente"):
        windows = f'<p><span class="pronto">{t["proximamente"]}</span></p>\n  <p>{t["proximamente_texto"]}</p>'
    else:
        windows = f'<a class="boton" href="{w["url"]}">{t["bajar_exe"]}</a>\n  {datos(t, w)}'
    arriba = "../" if idioma == "es" else "../../"
    idiomas = " · ".join(f"<strong>{n}</strong>" if c == idioma else
                         f'<a href="{SITIO}/descargar/{"" if c == "es" else c + "/"}" lang="{c}" hreflang="{c}">{n}</a>' for c, n in NOMBRES.items())
    alternos = "\n".join(f'  <link rel="alternate" hreflang="{c}" href="{SITIO}/descargar/{"" if c == "es" else c + "/"}">' for c in NOMBRES)
    marcas = "\n".join(f"      <details><summary>{html.escape(m)}</summary><ol>" + "".join(f"<li>{p}</li>" for p in pasos) + "</ol></details>"
                       for m, pasos in t["marcas"].items())
    qr = (f'  <div class="qr"><img src="{SITIO}/descargar/qr.svg" alt="QR"><p>{t["qr"]}</p></div>\n'
          if (RAIZ / "descargar" / "qr.svg").exists() else "")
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
  <p class="beta">{t["beta"].format(version=html.escape(a["version"]))}</p>
  <p class="sub">{t["sub"]}</p>
{qr}
  <h2 id="android">{t["android"]}</h2>
  <a class="boton" href="{a["url"]}">{t["bajar_apk"]}</a>
  {datos(t, a)}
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

  <h2 id="windows">{t["windows"]}</h2>
  {windows}

  <h2>{t["activar"]}</h2>
  <p>{t["activar_texto"]}</p>

  <h2>{t["comprobar"]}</h2>
  <p>{t["comprobar_texto"]}</p>

  <div class="aviso">{t["aviso"]}</div>
  <footer>© 2026 Ya Pagó · <a href="{arriba}">{t["inicio"]}</a> · <a href="{arriba}privacidad/{"" if idioma == "es" else idioma + "/"}">{t["privacidad"]}</a></footer>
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
