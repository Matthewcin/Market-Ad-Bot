import time
import random
import datetime
import threading
import os
import sys
import json
import urllib.parse
import base64
import zipfile
from flask import Flask, request, render_template_string, redirect, url_for
from itertools import cycle

# --- LIBRERÍAS ---
import tls_client 
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains

# ==========================================
#  DATOS DEL PROXY (SOLO PARA SELENIUM)
# ==========================================
PROXY_HOST = "lite.flashproxy.io"
PROXY_PORT = 6969
PROXY_USER = "Be0FNhDM"
PROXY_PASS = "1sUoEgRq"

# ==========================================
#  COOKIES SEMILLA
# ==========================================
COOKIES_RAW = [
    {"name": "mybb[lastvisit]", "value": "1769977017", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "mybb[lastactive]", "value": "1770496207", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "sid", "value": "2b104506353778b844157bbe32b863ce", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "loginattempts", "value": "1", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "my2fa_token", "value": "zQ8UEy1ZpKy6c5MYHmbgu24kqk7Ri4DH", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "mybbuser", "value": "63291d2394170570131a75de105a4911a7ae158af8ebd3ffde51489c92b1dd1b199ed1e5c1d71ea3bccc5df2ba9c0e752193d2d25c880b89addbc58948ec4ef9901e1aea35ea639058f01f0bf9738033a3450d7e16359d05", "domain": ".patched.to", "path": "/", "secure": True, "sameSite": "Lax"}
]

# ==========================================
#  CONFIGURACIÓN
# ==========================================
TELEGRAM_BOT_TOKEN = "8512201629:AAFYKnKttqURljq28VB3yjrdpK4HwFsSf2I" 
TELEGRAM_CHAT_ID = "-5172904911" 

MIN_MINUTOS = 31
MAX_MINUTOS = 36
URL_HOME = "https://patched.to/" 
URL_API_SEND = "https://chat2.patched.to/message/marketplace"

LISTA_MENSAJES = [
    "🚀 **ONLY $75 USD – LIMITED TIME ➤** Config Cloud + OpenBullet Guide (113 Pages) | Web & App Configs step-by-step from scratch 🔥 **➜** https://t.me/myConfigCloud",
    "🔥🦠 $50 USD LIFETIME! ➤ 140+ Auto-Updating Configs for Openbullet & Silverbullet ➤ Accepting Custom Requests - https://t.me/myConfigCloud",
    "⚡ **START NOW – PAY LATER ➤** Cracking E-Book + Config Cloud | **Learn Web & App configs from 0, sell your own work, get 155+ auto-updated configs** https://t.me/myConfigCloud"
]
mensajes_rotativos = cycle(LISTA_MENSAJES)

# ==========================================
#  MEMORIA DEL BOT
# ==========================================
BOT_STATE = {
    "screenshot_base64": "",   
    "page_source": "",         
    "current_status": "Iniciando...",
    "command_queue": [],
    "active_cookies": {} 
}

app = Flask(__name__)

HTML_PANEL = """
<!DOCTYPE html>
<html>
<head>
    <title>Bot V10 - Telegram Debugger</title>
    <meta http-equiv="refresh" content="10">
    <style>
        body { font-family: monospace; background: #000; color: #0f0; padding: 10px; }
        .monitor { border: 2px solid #0f0; padding: 10px; margin-bottom: 10px; text-align: center; }
        img { max-width: 100%; border: 1px solid #fff; }
        .controls { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
        .box { border: 1px solid #444; padding: 10px; background: #111; }
        button { width: 100%; padding: 10px; background: #004400; color: #fff; border: 1px solid #0f0; cursor: pointer; font-weight: bold; }
        button:hover { background: #007700; }
        input, textarea { width: 95%; padding: 8px; background: #222; color: #fff; border: 1px solid #555; }
        .log { height: 100px; overflow-y: scroll; font-size: 10px; border: 1px solid #333; padding: 5px; color: #aaa; text-align: left;}
    </style>
</head>
<body>
    <h2>🤖 ESTADO: {{ status }}</h2>
    <div class="monitor">
        {% if screenshot %}
            <img src="data:image/png;base64,{{ screenshot }}" />
        {% else %}
            <h3>NO HAY IMAGEN</h3>
        {% endif %}
    </div>
    <div class="controls">
        <div class="box">
            <h3>⚡ Acciones</h3>
            <form action="/cmd" method="post"><input type="hidden" name="action" value="click_cloudflare"><button type="submit">🖱️ Click Cloudflare</button></form>
            <form action="/cmd" method="post"><input type="hidden" name="action" value="refresh"><button type="submit">🔄 Refrescar</button></form>
            <form action="/cmd" method="post"><input type="hidden" name="action" value="reinject_cookies"><button type="submit">🍪 Reiniciar Cookies</button></form>
        </div>
        <div class="box">
            <h3>Info</h3>
            <p>Cookies Activas: {{ cookie_count }}</p>
        </div>
    </div>
    <h3>Log HTML:</h3>
    <div class="log">{{ page_content[-1000:] if page_content else "..." }}</div>
</body>
</html>
"""

@app.route('/')
def home(): return redirect(url_for('panel'))

@app.route('/panel')
def panel():
    return render_template_string(HTML_PANEL, 
                                  status=BOT_STATE["current_status"],
                                  screenshot=BOT_STATE["screenshot_base64"],
                                  page_content=BOT_STATE["page_source"],
                                  cookie_count=len(BOT_STATE["active_cookies"]))

@app.route('/cmd', methods=['POST'])
def command():
    action = request.form.get('action')
    BOT_STATE["command_queue"].append({"action": action, "payload": None})
    return redirect(url_for('panel'))

# ==========================================
#  LÓGICA
# ==========================================

def notificar_telegram(msg):
    """Envía mensaje a Telegram. Soporta HTML básico."""
    try:
        import requests
        # Usamos POST para soportar mensajes largos
        requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            data={
                "chat_id": TELEGRAM_CHAT_ID,
                "text": msg,
                "parse_mode": "HTML"
            }
        )
    except: pass

def update_monitor(driver, status):
    print(status, flush=True)
    BOT_STATE["current_status"] = status
    if driver:
        try:
            BOT_STATE["screenshot_base64"] = driver.get_screenshot_as_base64()
            BOT_STATE["page_source"] = driver.page_source
        except: pass

def create_proxy_auth_extension(proxy_host, proxy_port, proxy_username, proxy_password):
    manifest_json = """
    {
        "version": "1.0.0",
        "manifest_version": 2,
        "name": "Chrome Proxy",
        "permissions": ["proxy", "tabs", "unlimitedStorage", "storage", "<all_urls>", "webRequest", "webRequestBlocking"],
        "background": {"scripts": ["background.js"]},
        "minimum_chrome_version":"22.0.0"
    }
    """
    background_js = f"""
    var config = {{
            mode: "fixed_servers",
            rules: {{
              singleProxy: {{
                scheme: "http",
                host: "{proxy_host}",
                port: parseInt({proxy_port})
              }},
              bypassList: ["localhost"]
            }}
          }};
    chrome.proxy.settings.set({{value: config, scope: "regular"}}, function() {{}});
    function callbackFn(details) {{
        return {{ authCredentials: {{ username: "{proxy_username}", password: "{proxy_password}" }} }};
    }}
    chrome.webRequest.onAuthRequired.addListener(callbackFn, {{urls: ["<all_urls>"]}}, ['blocking']);
    """
    plugin_file = 'proxy_auth_plugin.zip'
    with zipfile.ZipFile(plugin_file, 'w') as zp:
        zp.writestr("manifest.json", manifest_json)
        zp.writestr("background.js", background_js)
    return os.path.abspath(plugin_file)

def inyectar_cookies_semilla(driver):
    print("🍪 Inyectando cookies semilla...", flush=True)
    ahora = int(time.time())
    for c in COOKIES_RAW:
        nueva = c.copy()
        if 'lastvisit' in nueva['name']: nueva['value'] = str(ahora - 300)
        if 'lastactive' in nueva['name']: nueva['value'] = str(ahora)
        if 'expirationDate' in nueva: nueva['expiry'] = int(nueva.pop('expirationDate'))
        try: driver.add_cookie(nueva)
        except: pass

def cosechar_cookies_frescas(driver):
    cookies_browser = driver.get_cookies()
    cookies_dict = {}
    for c in cookies_browser:
        cookies_dict[c['name']] = c['value']
    BOT_STATE["active_cookies"] = cookies_dict
    return cookies_dict

def iniciar_navegador_docker():
    print("🚀 Iniciando Chrome (CON PROXY para Login)...", flush=True)
    chrome_options = Options()
    proxy_plugin = create_proxy_auth_extension(PROXY_HOST, PROXY_PORT, PROXY_USER, PROXY_PASS)
    chrome_options.add_extension(proxy_plugin)
    chrome_options.binary_location = "/usr/bin/chromium"
    chrome_options.add_argument("--headless") 
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1280,1024") 
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    chrome_options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})
    service = Service("/usr/bin/chromedriver")
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

def enviar_via_api(token, mensaje):
    print(f"🚀 Enviando API (SIN PROXY)...", flush=True)
    session = tls_client.Session(client_identifier="chrome_120", random_tls_extension_order=True)
    
    if BOT_STATE["active_cookies"]:
        session.cookies.update(BOT_STATE["active_cookies"])
    
    headers = {
        "accept": "application/json, text/plain, */*",
        "authorization": token, 
        "content-type": "application/json",
        "origin": "https://patched.to",
        "referer": "https://patched.to/",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "x-api-key": "28c58f7376e44cdfb0f012039a82d13f"
    }
    
    try:
        resp = session.post(URL_API_SEND, headers=headers, json={"data": mensaje}, timeout_seconds=30)
        return resp.status_code, resp.text
    except Exception as e:
        return 0, str(e)

def procesar_comandos_usuario(driver):
    if BOT_STATE["command_queue"]:
        cmd = BOT_STATE["command_queue"].pop(0)
        accion = cmd["action"]
        update_monitor(driver, f"⚙️ Comando: {accion}")
        
        try:
            if accion == "refresh": 
                driver.refresh()
                cosechar_cookies_frescas(driver) 
            elif accion == "click_cloudflare":
                try: driver.execute_script("document.querySelector('div').shadowRoot.querySelector('input').click();")
                except: ActionChains(driver).move_by_offset(100, 200).click().perform()
            elif accion == "reinject_cookies":
                driver.get("https://patched.to/404_page_does_not_exist")
                inyectar_cookies_semilla(driver)
                driver.get(URL_HOME)
        except Exception as e:
            update_monitor(driver, f"❌ Error comando: {e}")
        time.sleep(3)
        return True
    return False

# ==========================================
#  BUCLE PRINCIPAL
# ==========================================
def run_bot_logic():
    time.sleep(5)
    driver = None
    ultimo_token = None
    
    while True:
        try:
            if driver is None:
                driver = iniciar_navegador_docker()
                driver.get("https://patched.to/404_page_does_not_exist")
                inyectar_cookies_semilla(driver)
                driver.get("https://patched.to/")
                cosechar_cookies_frescas(driver)

            if procesar_comandos_usuario(driver): continue

            # Buscar Token
            logs = driver.get_log('performance')
            for entry in logs:
                if "chat.patched.to/subscribe" in str(entry) and "token=" in str(entry):
                    try:
                        msg = json.loads(entry['message'])['message']
                        url = msg['params']['request']['url']
                        parsed = urllib.parse.urlparse(url)
                        nuevo_token = urllib.parse.parse_qs(parsed.query)['token'][0]
                        if nuevo_token != ultimo_token:
                            notificar_telegram(f"💎 <b>Token Nuevo:</b>\n<code>{nuevo_token[:20]}...</code>")
                            ultimo_token = nuevo_token
                    except: pass

            # Chequeo Login y Envío
            if "VirusNTO" in driver.page_source:
                cosechar_cookies_frescas(driver) 

                if ultimo_token:
                    mensaje = next(mensajes_rotativos)
                    
                    # --- AVISO DE INTENTO ---
                    update_monitor(driver, "⚡ Intentando enviar mensaje...")
                    notificar_telegram("⚡ <b>Iniciando Envío (Directo/Sin Proxy)...</b>")
                    
                    status, respuesta = enviar_via_api(ultimo_token, mensaje)
                    
                    if status in [200, 201]:
                        update_monitor(driver, "✅ ENVIADO")
                        notificar_telegram("✅ <b>MENSAJE ENVIADO CON ÉXITO</b>")
                        
                        # DORMIR (Éxito)
                        tiempo_dormir = random.uniform(MIN_MINUTOS, MAX_MINUTOS) * 60
                        time.sleep(tiempo_dormir)

                    else:
                        # --- REPORTE DE ERROR DETALLADO A TELEGRAM ---
                        # Limpiamos el HTML para que no rompa el formato de Telegram
                        resp_limpia = str(respuesta).replace("<", "&lt;").replace(">", "&gt;")[:600]
                        
                        error_msg = f"❌ <b>ERROR AL ENVIAR</b>\n"
                        error_msg += f"<b>Status:</b> <code>{status}</code>\n"
                        error_msg += f"<b>Log:</b>\n<pre>{resp_limpia}</pre>"
                        
                        notificar_telegram(error_msg)
                        update_monitor(driver, f"❌ Error API: {status}")
                        
                        # Si es 530/401, refrescamos token
                        if status in [401, 530]:
                            ultimo_token = None
                            driver.refresh()
                            
                        time.sleep(30) # Esperar antes de reintentar
                else:
                    update_monitor(driver, "⚠️ Logueado. Esperando Token...")
                    time.sleep(5)
            else:
                update_monitor(driver, "⚠️ NO LOGUEADO")
                time.sleep(10)

        except Exception as e:
            update_monitor(driver, f"🔥 Crash: {e}")
            if driver: driver.quit()
            driver = None
            time.sleep(60)

if __name__ != '__main__':
    threading.Thread(target=run_bot_logic, daemon=True).start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
