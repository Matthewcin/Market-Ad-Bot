import time
import random
import datetime
import threading
import os
import sys
import json
import urllib.parse
import zipfile
from flask import Flask, request, render_template_string, redirect, url_for
from itertools import cycle

# --- LIBRERÍAS SELENIUM ---
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ==========================================
#  CONFIGURACIÓN GLOBAL
# ==========================================
TELEGRAM_BOT_TOKEN = "8512201629:AAFYKnKttqURljq28VB3yjrdpK4HwFsSf2I" 
TELEGRAM_CHAT_ID = "-5172904911" 

PROXY_HOST = "lite.flashproxy.io"
PROXY_PORT = 6969
PROXY_USER = "Be0FNhDM"
PROXY_PASS = "1sUoEgRq"

MIN_MINUTOS = 31
MAX_MINUTOS = 36

LISTA_MENSAJES = [
    "🚀 **ONLY $75 USD – LIMITED TIME ➤** Config Cloud + OpenBullet Guide (113 Pages) | Web & App Configs step-by-step from scratch 🔥 **➜** https://t.me/myConfigCloud",
    "🔥🦠 $50 USD LIFETIME! ➤ 140+ Auto-Updating Configs for Openbullet & Silverbullet ➤ Accepting Custom Requests - https://t.me/myConfigCloud",
    "⚡ **START NOW – PAY LATER ➤** Cracking E-Book + Config Cloud | **Learn Web & App configs from 0, sell your own work, get 155+ auto-updated configs** https://t.me/myConfigCloud"
]
mensajes_rotativos = cycle(LISTA_MENSAJES)

# ==========================================
#  TARGETS
# ==========================================
TARGETS = {
    "Patched": {
        "url": "https://patched.to/",
        "login_check": "VirusNTO",
        "method": "HYBRID_API", # <--- NUEVO MÉTODO
        "api_url": "https://chat2.patched.to/message/marketplace",
        "api_key": "28c58f7376e44cdfb0f012039a82d13f", # Key pública del frontend
        "selectors": {
            # Solo usados para referencia visual si fuera necesario
            "btn_marketplace": "#patched-chat ul.chat-channels > li:nth-child(3) > button"
        },
        "cookies": [
            {"name": "mybb[lastvisit]", "value": "1769977017", "domain": ".patched.to", "path": "/", "secure": True},
            {"name": "mybb[lastactive]", "value": "1770496207", "domain": ".patched.to", "path": "/", "secure": True},
            {"name": "sid", "value": "2b104506353778b844157bbe32b863ce", "domain": ".patched.to", "path": "/", "secure": True},
            {"name": "loginattempts", "value": "1", "domain": ".patched.to", "path": "/", "secure": True},
            {"name": "my2fa_token", "value": "zQ8UEy1ZpKy6c5MYHmbgu24kqk7Ri4DH", "domain": ".patched.to", "path": "/", "secure": True},
            {"name": "mybbuser", "value": "63291d2394170570131a75de105a4911a7ae158af8ebd3ffde51489c92b1dd1b199ed1e5c1d71ea3bccc5df2ba9c0e752193d2d25c880b89addbc58948ec4ef9901e1aea35ea639058f01f0bf9738033a3450d7e16359d05", "domain": ".patched.to", "path": "/", "secure": True, "sameSite": "Lax"}
        ]
    },
    "Voided": {
        "url": "https://voided.to/",
        "login_check": "messageInput",
        "method": "JS_INJECTION", # Voided sigue igual
        "selectors": {
            "btn_marketplace": "#shoutbox > div.body > div.tab-container > a:nth-child(2)",
            "input_box": "#messageInput",
            "btn_send": "#sendMessageButton"
        },
        "cookies": [
            {"name": "sid", "value": "40b546d6915a752b674bfcd94c1fb47a", "domain": ".voided.to", "path": "/", "secure": True},
            {"name": "loginattempts", "value": "1", "domain": ".voided.to", "path": "/", "secure": True},
            {"name": "mybb[lastactive]", "value": "1770578867", "domain": ".voided.to", "path": "/", "secure": True},
            {"name": "my2fa_token", "value": "2cQdoJooJo1xpQolMKntZYHxgKzySp5R", "domain": ".voided.to", "path": "/", "secure": True},
            {"name": "mybb[lastvisit]", "value": "1770577785", "domain": ".voided.to", "path": "/", "secure": True},
            {"name": "mybbuser", "value": "155_4nU0HMQWpYNek2yeaHEYB4YyVTUzqjZg9v5dKZ2CmBE7mvxK72", "domain": ".voided.to", "path": "/", "secure": True, "sameSite": "Lax"}
        ]
    }
}

BOT_STATE = { "status": "Iniciando...", "current_target": "None", "last_code": "N/A", "cookies_frescas": { "Patched": [], "Voided": [] }, "cmd_queue": [], "waking_up": False, "token_patched": None }

app = Flask(__name__)

HTML_PANEL = """
<!DOCTYPE html>
<html>
<head>
    <title>Bot V23 - Hybrid API</title>
    <meta http-equiv="refresh" content="5">
    <style>
        body { font-family: monospace; background: #000; color: #0f0; padding: 10px; }
        .monitor { border: 2px solid #0f0; padding: 10px; margin-bottom: 10px; text-align: center; position: relative;}
        img { max-width: 100%; border: 1px solid #fff; height: 400px; object-fit: contain; }
        .controls { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
        .box { border: 1px solid #444; padding: 10px; background: #111; }
        button { width: 100%; padding: 10px; background: #004400; color: #fff; border: 1px solid #0f0; cursor: pointer; font-weight: bold; }
        button:hover { background: #007700; }
        .highlight { color: cyan; font-weight: bold; }
        .token-box { word-break: break-all; font-size: 10px; color: #aaa; }
    </style>
</head>
<body>
    <h2>🎯 TARGET: <span class="highlight">{{ target }}</span></h2>
    <h3>ESTADO: {{ status }}</h3>
    {% if token %}
        <div class="box token-box">🔑 Token Capturado: {{ token[:20] }}...</div>
    {% endif %}
    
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
        </div>
        <div class="box">
            <h3>📝 Envío Manual</h3>
            <form action="/manual" method="post">
                <select name="target" style="width:100%; padding:5px; margin-bottom:5px;">
                    <option value="Patched">Patched.to</option>
                    <option value="Voided">Voided.to</option>
                </select>
                <input type="text" name="msg" placeholder="Mensaje..." style="width:95%; padding:5px;" required>
                <button type="submit" style="margin-top:5px;">🚀 ENVIAR AHORA</button>
            </form>
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def home(): return redirect(url_for('panel'))

@app.route('/panel')
def panel():
    return render_template_string(HTML_PANEL, 
                                  status=BOT_STATE["status"],
                                  target=BOT_STATE["current_target"],
                                  screenshot=BOT_STATE["screenshot_base64"],
                                  token=BOT_STATE["token_patched"])

@app.route('/cmd', methods=['POST'])
def command():
    action = request.form.get('action')
    BOT_STATE["cmd_queue"].append({"action": action})
    BOT_STATE["waking_up"] = True 
    return redirect(url_for('panel'))

@app.route('/manual', methods=['POST'])
def manual():
    target = request.form.get('target')
    msg = request.form.get('msg')
    BOT_STATE["cmd_queue"].append({"action": "manual", "target": target, "msg": msg})
    BOT_STATE["waking_up"] = True 
    return redirect(url_for('panel'))

# ==========================================
#  UTILIDADES
# ==========================================

def notificar_telegram(msg):
    try:
        import requests
        requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            data={"chat_id": TELEGRAM_CHAT_ID, "text": msg, "parse_mode": "HTML"})
    except: pass

def update_monitor(driver, status, target=None):
    print(f"[{target or 'System'}] {status}", flush=True)
    BOT_STATE["status"] = status
    if target: BOT_STATE["current_target"] = target
    if driver:
        try: BOT_STATE["screenshot_base64"] = driver.get_screenshot_as_base64()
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

def inyectar_cookies(driver, target_name):
    if BOT_STATE["cookies_frescas"][target_name]:
        cookies = BOT_STATE["cookies_frescas"][target_name]
    else:
        cookies = TARGETS[target_name]["cookies"]
    ahora = int(time.time())
    for c in cookies:
        try:
            cookie = {
                'name': c['name'],
                'value': str(ahora - 300) if 'lastvisit' in c['name'] else str(ahora) if 'lastactive' in c['name'] else c['value'],
                'domain': c.get('domain', f".{target_name.lower()}.to"),
                'path': '/',
                'secure': c.get('secure', True)
            }
            if 'expiry' in c: cookie['expiry'] = int(c['expiry'])
            elif 'expirationDate' in c: cookie['expiry'] = int(c['expirationDate'])
            driver.add_cookie(cookie)
        except: pass

def guardar_cookies(driver, target_name):
    c = driver.get_cookies()
    if c: BOT_STATE["cookies_frescas"][target_name] = c

# --- CAPTURADOR DE TOKEN (CRUCIAL PARA PATCHED) ---
def buscar_token_en_logs(driver):
    """Busca el token de autorización en las peticiones de red"""
    try:
        logs = driver.get_log('performance')
        for entry in reversed(logs):
            try:
                msg = json.loads(entry['message'])['message']
                # Buscamos la conexión al chat que contiene el token en la URL
                if 'request' in msg['params']:
                    url = msg['params']['request']['url']
                    if 'chat.patched.to/subscribe' in url and 'token=' in url:
                        parsed = urllib.parse.urlparse(url)
                        token = urllib.parse.parse_qs(parsed.query)['token'][0]
                        BOT_STATE["token_patched"] = token
                        print(f"🔑 TOKEN CAPTURADO: {token[:15]}...", flush=True)
                        return token
            except: pass
    except: pass
    return BOT_STATE["token_patched"] # Retorna el último conocido si falla

def init_driver():
    print("🚀 Levantando Chrome...", flush=True)
    options = Options()
    options.add_extension(create_proxy_auth_extension(PROXY_HOST, PROXY_PORT, PROXY_USER, PROXY_PASS))
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})
    return webdriver.Chrome(service=Service("/usr/bin/chromedriver"), options=options)

def ejecutar_accion_foro(driver, target_name, mensaje):
    config = TARGETS[target_name]
    sels = config["selectors"]
    method = config["method"]
    wait = WebDriverWait(driver, 15)

    try:
        # --- CASO ESPECIAL: PATCHED (HYBRID API) ---
        if method == "HYBRID_API":
            update_monitor(driver, "🔑 Buscando Token de Sesión...", target_name)
            
            # 1. Esperar y Capturar Token
            token = None
            for _ in range(5):
                token = buscar_token_en_logs(driver)
                if token: break
                time.sleep(1)
            
            if not token:
                return False, "No se pudo capturar el Token del chat"
            
            # 2. Ejecutar Fetch Injection (JS)
            update_monitor(driver, "🚀 Inyectando Petición API...", target_name)
            
            script_js = f"""
            var callback = arguments[0];
            fetch('{config['api_url']}', {{
                method: 'POST',
                headers: {{
                    'authorization': '{token}',
                    'content-type': 'application/json',
                    'x-api-key': '{config['api_key']}'
                }},
                body: JSON.stringify({{ data: `{mensaje}` }})
            }})
            .then(response => response.status)
            .then(code => callback(code))
            .catch(err => callback("Error: " + err));
            """
            
            # Selenium Async Execution para recibir la respuesta del fetch
            status_code = driver.execute_async_script(script_js)
            
            if str(status_code) in ['200', '201']:
                return True, f"API OK ({status_code})"
            else:
                return False, f"API Error: {status_code}"

        # --- CASO STANDARD: VOIDED (UI) ---
        else:
            update_monitor(driver, "🖱️ Buscando botón...", target_name)
            wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["btn_marketplace"]))).click()
            time.sleep(2)
            
            update_monitor(driver, f"📝 Escribiendo...", target_name)
            inp = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["input_box"])))
            inp.click()
            
            # JS Injection para Voided (Funciona bien y permite emojis)
            driver.execute_script("""
                var el = arguments[0]; el.value = arguments[1];
                var descriptor = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                if(descriptor) descriptor.call(el, arguments[1]);
                el.dispatchEvent(new Event('input', {bubbles:true}));
                el.dispatchEvent(new Event('change', {bubbles:true}));
            """, inp, mensaje)
            
            time.sleep(1)
            update_monitor(driver, "🚀 Enviando...", target_name)
            try:
                wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["btn_send"]))).click()
            except:
                driver.execute_script("document.querySelector(arguments[0]).click()", sels["btn_send"])
            
            return True, "Enviado UI"

    except Exception as e:
        return False, str(e)

# --- SMART SLEEP ---
def dormir_inteligente(driver, segundos):
    start = time.time()
    while (time.time() - start) < segundos:
        if BOT_STATE["waking_up"]:
            BOT_STATE["waking_up"] = False
            return True
        if procesar_comandos(driver): return True 
        time.sleep(2)
    return False

def procesar_comandos(driver):
    if BOT_STATE["cmd_queue"]:
        cmd = BOT_STATE["cmd_queue"].pop(0)
        act = cmd["action"]
        
        if act == "refresh": driver.refresh()
        elif act == "click_cloudflare":
            try: driver.execute_script("document.querySelector('div').shadowRoot.querySelector('input').click();")
            except: ActionChains(driver).move_by_offset(100, 200).click().perform()
        
        elif act == "manual":
            tgt = cmd["target"]
            msg = cmd["msg"]
            update_monitor(driver, f"🚨 MANUAL: {tgt}", tgt)
            config = TARGETS[tgt]
            driver.delete_all_cookies()
            driver.get(config["url"] + "404_pre")
            inyectar_cookies(driver, tgt)
            driver.get(config["url"])
            time.sleep(5)
            # Buscamos Token si es Patched
            if tgt == "Patched": buscar_token_en_logs(driver)
            
            if config["login_check"] in driver.page_source:
                exito, log = ejecutar_accion_foro(driver, tgt, msg)
                if exito: 
                    update_monitor(driver, f"✅ OK ({log})", tgt)
                    notificar_telegram(f"⚡ <b>MANUAL {tgt}</b>: OK")
                else: 
                    update_monitor(driver, f"❌ ERROR: {log}", tgt)
            else:
                update_monitor(driver, "❌ MANUAL: No Login", tgt)
            time.sleep(3)
        return True
    return False

def run_bot_logic():
    time.sleep(5)
    driver = None
    
    while True:
        try:
            if driver is None:
                driver = init_driver()

            mensaje = next(mensajes_rotativos)
            
            for target_name in ["Patched", "Voided"]:
                config = TARGETS[target_name]
                update_monitor(driver, "🌍 Cargando...", target_name)
                
                driver.delete_all_cookies()
                driver.get(config["url"] + "404_context")
                inyectar_cookies(driver, target_name)
                driver.get(config["url"])
                
                for _ in range(4): # Esperar un poco más para que cargue el chat/token
                    if procesar_comandos(driver): break
                    time.sleep(2)
                
                # Check Login
                if config["login_check"] in driver.page_source:
                    guardar_cookies(driver, target_name)
                    
                    # Ejecutar Acción (Hybrid API o UI)
                    exito, log = ejecutar_accion_foro(driver, target_name, mensaje)
                    
                    if exito:
                        guardar_cookies(driver, target_name)
                        update_monitor(driver, f"✅ ÉXITO ({log})", target_name)
                        notificar_telegram(f"✅ <b>{target_name}</b>: Enviado.\n<code>{log}</code>")
                    else:
                        update_monitor(driver, f"❌ ERROR: {log}", target_name)
                        notificar_telegram(f"❌ <b>{target_name}</b>: Fallo.\n<code>{log}</code>")
                else:
                    update_monitor(driver, "⚠️ NO LOGUEADO", target_name)
                    notificar_telegram(f"⚠️ <b>{target_name}</b>: Cookies Vencidas.")
                
                time.sleep(5)

            mins = random.uniform(MIN_MINUTOS, MAX_MINUTOS)
            update_monitor(driver, f"💤 Durmiendo {mins:.1f} mins...", "System")
            dormir_inteligente(driver, mins * 60)

        except Exception as e:
            update_monitor(driver, f"🔥 Crash: {e}", "System")
            if driver: driver.quit()
            driver = None
            time.sleep(30)

if __name__ != '__main__':
    threading.Thread(target=run_bot_logic, daemon=True).start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)