import time
import random
import datetime
import threading
import os
import sys
import json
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
#  DATOS DE CADA BOT
# ==========================================
BOT_CONFIGS = {
    "Patched": {
        "url": "https://patched.to/",
        "login_check": "VirusNTO",
        "selectors": {
            "btn_marketplace": "#patched-chat ul.chat-channels > li:nth-child(3) > button",
            "input_box": "#patched-chat form input[type='text']",
            "btn_send": "#patched-chat form > div > div > button"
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

# ==========================================
#  MEMORIA COMPARTIDA (PANEL)
# ==========================================
GLOBAL_STATE = {
    "Patched": { "status": "Iniciando...", "img": "", "cmd": [] },
    "Voided":  { "status": "Iniciando...", "img": "", "cmd": [] }
}

app = Flask(__name__)

HTML_PANEL = """
<!DOCTYPE html>
<html>
<head>
    <title>TWIN-ENGINE BOT V18</title>
    <meta http-equiv="refresh" content="5">
    <style>
        body { font-family: monospace; background: #111; color: #0f0; padding: 10px; display: flex; flex-direction: column; gap: 20px;}
        h2 { text-align: center; margin: 5px; color: #fff; border-bottom: 1px solid #333; }
        .dashboard { display: flex; gap: 20px; justify-content: center; flex-wrap: wrap; }
        .bot-panel { border: 2px solid #333; padding: 10px; width: 45%; background: #000; min-width: 300px; }
        .header { display: flex; justify-content: space-between; align-items: center; }
        .status { font-weight: bold; color: #ff0; }
        img { width: 100%; border: 1px solid #444; margin-top: 10px; height: 300px; object-fit: cover; }
        .controls { display: grid; grid-template-columns: 1fr 1fr; gap: 5px; margin-top: 10px; }
        button { padding: 8px; background: #004400; color: #fff; border: 1px solid #0f0; cursor: pointer; }
        button:hover { background: #007700; }
        .manual-form { margin-top: 10px; border-top: 1px solid #333; padding-top: 10px; }
        input { width: 70%; padding: 5px; background: #222; color: white; border: 1px solid #555; }
    </style>
</head>
<body>
    <h2>🚀 TWIN-ENGINE CONTROL CENTER</h2>
    
    <div class="dashboard">
        <div class="bot-panel">
            <div class="header">
                <span>PATCHED.TO</span>
                <span class="status">{{ p_status }}</span>
            </div>
            {% if p_img %}
                <img src="data:image/png;base64,{{ p_img }}" />
            {% else %}
                <div style="height:300px; display:flex; align-items:center; justify-content:center; border:1px solid #444;">NO SIGNAL</div>
            {% endif %}
            
            <div class="controls">
                <form action="/cmd/Patched" method="post"><input type="hidden" name="action" value="refresh"><button>🔄 Refresh</button></form>
                <form action="/cmd/Patched" method="post"><input type="hidden" name="action" value="click_cf"><button>🖱️ Click CF</button></form>
            </div>
            <div class="manual-form">
                <form action="/manual/Patched" method="post">
                    <input type="text" name="msg" placeholder="Enviar mensaje manual..." required>
                    <button>🚀</button>
                </form>
            </div>
        </div>

        <div class="bot-panel">
            <div class="header">
                <span>VOIDED.TO</span>
                <span class="status">{{ v_status }}</span>
            </div>
            {% if v_img %}
                <img src="data:image/png;base64,{{ v_img }}" />
            {% else %}
                <div style="height:300px; display:flex; align-items:center; justify-content:center; border:1px solid #444;">NO SIGNAL</div>
            {% endif %}
            
            <div class="controls">
                <form action="/cmd/Voided" method="post"><input type="hidden" name="action" value="refresh"><button>🔄 Refresh</button></form>
                <form action="/cmd/Voided" method="post"><input type="hidden" name="action" value="click_cf"><button>🖱️ Click CF</button></form>
            </div>
            <div class="manual-form">
                <form action="/manual/Voided" method="post">
                    <input type="text" name="msg" placeholder="Enviar mensaje manual..." required>
                    <button>🚀</button>
                </form>
            </div>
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
                                  p_status=GLOBAL_STATE["Patched"]["status"],
                                  p_img=GLOBAL_STATE["Patched"]["img"],
                                  v_status=GLOBAL_STATE["Voided"]["status"],
                                  v_img=GLOBAL_STATE["Voided"]["img"])

@app.route('/cmd/<target>', methods=['POST'])
def command(target):
    action = request.form.get('action')
    GLOBAL_STATE[target]["cmd"].append({"action": action})
    return redirect(url_for('panel'))

@app.route('/manual/<target>', methods=['POST'])
def manual_send(target):
    msg = request.form.get('msg')
    GLOBAL_STATE[target]["cmd"].append({"action": "manual_msg", "msg": msg})
    return redirect(url_for('panel'))

# ==========================================
#  FUNCIONES DE SOPORTE (COMUNES)
# ==========================================
def notificar_telegram(msg):
    try:
        import requests
        requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            data={"chat_id": TELEGRAM_CHAT_ID, "text": msg, "parse_mode": "HTML"})
    except: pass

def create_proxy_plugin():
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
                host: "{PROXY_HOST}",
                port: parseInt({PROXY_PORT})
              }},
              bypassList: ["localhost"]
            }}
          }};
    chrome.proxy.settings.set({{value: config, scope: "regular"}}, function() {{}});
    function callbackFn(details) {{
        return {{ authCredentials: {{ username: "{PROXY_USER}", password: "{PROXY_PASS}" }} }};
    }}
    chrome.webRequest.onAuthRequired.addListener(callbackFn, {{urls: ["<all_urls>"]}}, ['blocking']);
    """
    plugin_file = 'proxy_auth_plugin.zip'
    with zipfile.ZipFile(plugin_file, 'w') as zp:
        zp.writestr("manifest.json", manifest_json)
        zp.writestr("background.js", background_js)
    return os.path.abspath(plugin_file)

def inyectar_cookies(driver, raw_cookies, domain_suffix):
    ahora = int(time.time())
    for c in raw_cookies:
        try:
            nueva = c.copy()
            if 'lastvisit' in nueva['name']: nueva['value'] = str(ahora - 300)
            if 'lastactive' in nueva['name']: nueva['value'] = str(ahora)
            
            cookie_limpia = {
                'name': nueva['name'],
                'value': nueva['value'],
                'domain': nueva.get('domain', domain_suffix),
                'path': nueva.get('path', '/'),
                'secure': nueva.get('secure', True)
            }
            if 'expiry' in nueva: cookie_limpia['expiry'] = int(nueva['expiry'])
            elif 'expirationDate' in nueva: cookie_limpia['expiry'] = int(nueva['expirationDate'])
            
            driver.add_cookie(cookie_limpia)
        except: pass

def init_driver():
    chrome_options = Options()
    chrome_options.add_extension(create_proxy_plugin())
    chrome_options.binary_location = "/usr/bin/chromium"
    chrome_options.add_argument("--headless") 
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    # Reducimos un poco la ventana para ahorrar RAM
    chrome_options.add_argument("--window-size=1280,1024") 
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    service = Service("/usr/bin/chromedriver")
    return webdriver.Chrome(service=service, options=chrome_options)

# ==========================================
#  LÓGICA DEL WORKER (HILO)
# ==========================================
def worker_bot(target_name):
    """Esta función corre en un hilo separado para cada foro"""
    config = BOT_CONFIGS[target_name]
    driver = None
    
    def update_status(msg):
        print(f"[{target_name}] {msg}", flush=True)
        GLOBAL_STATE[target_name]["status"] = msg
        if driver:
            try: GLOBAL_STATE[target_name]["img"] = driver.get_screenshot_as_base64()
            except: pass

    while True:
        try:
            if driver is None:
                update_status("🚀 Iniciando Motor...")
                driver = init_driver()
                
                # Contexto inicial
                driver.get(config["url"] + "404_context")
                domain_clean = "." + config["url"].split("//")[1].split("/")[0].replace("www.", "")
                inyectar_cookies(driver, config["cookies"], domain_clean)
                
                driver.get(config["url"])
                update_status("🌍 Página cargada")

            # --- PROCESAR COMANDOS MANUALES ---
            if GLOBAL_STATE[target_name]["cmd"]:
                cmd = GLOBAL_STATE[target_name]["cmd"].pop(0)
                accion = cmd["action"]
                update_status(f"⚙️ Comando: {accion}")
                
                if accion == "refresh": driver.refresh()
                elif accion == "click_cf":
                    try: driver.execute_script("document.querySelector('div').shadowRoot.querySelector('input').click();")
                    except: ActionChains(driver).move_by_offset(100, 200).click().perform()
                elif accion == "manual_msg":
                    # Envío manual inmediato
                    msg = cmd["msg"]
                    update_status(f"🚨 Envío Manual: {msg}")
                    # Lógica de envío reutilizada (copiar de abajo)
                    # ... (Simplificado: solo intentamos inyectar)
                    sels = config["selectors"]
                    wait = WebDriverWait(driver, 10)
                    try:
                        btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["btn_marketplace"])))
                        btn.click()
                        time.sleep(2)
                        inp = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["input_box"])))
                        inp.click()
                        driver.execute_script("""
                            var el = arguments[0]; el.value = arguments[1];
                            var descriptor = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                            if(descriptor) descriptor.call(el, arguments[1]);
                            el.dispatchEvent(new Event('input', {bubbles:true}));
                            el.dispatchEvent(new Event('change', {bubbles:true}));
                        """, inp, msg)
                        time.sleep(1)
                        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["btn_send"]))).click()
                        update_status("✅ Manual Enviado")
                    except Exception as ex:
                        update_status(f"❌ Error Manual: {ex}")
                
                time.sleep(2)
                continue

            # --- LÓGICA AUTOMÁTICA ---
            if config["login_check"] in driver.page_source:
                # Estamos logueados, procedemos a enviar si toca
                # (Aquí implementamos el timer simple)
                
                # Nota: En multihilo, rotamos mensaje localmente o compartimos
                mensaje = next(mensajes_rotativos)
                
                update_status("🤖 Preparando Auto-Envío...")
                
                # ... Copiar lógica de envío ...
                try:
                    sels = config["selectors"]
                    wait = WebDriverWait(driver, 15)
                    
                    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["btn_marketplace"]))).click()
                    time.sleep(2)
                    
                    inp = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["input_box"])))
                    inp.click()
                    
                    driver.execute_script("""
                        var el = arguments[0]; el.value = arguments[1];
                        var descriptor = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                        if(descriptor) descriptor.call(el, arguments[1]);
                        el.dispatchEvent(new Event('input', {bubbles:true}));
                        el.dispatchEvent(new Event('change', {bubbles:true}));
                    """, inp, mensaje)
                    
                    time.sleep(1)
                    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["btn_send"]))).click()
                    
                    update_status("✅ ENVIADO")
                    notificar_telegram(f"✅ <b>{target_name}:</b> Enviado.")
                    
                    # DORMIR
                    mins = random.uniform(MIN_MINUTOS, MAX_MINUTOS)
                    secs = mins * 60
                    target_time = datetime.datetime.now() + datetime.timedelta(seconds=secs)
                    
                    # Loop de espera "despertable"
                    while datetime.datetime.now() < target_time:
                        update_status(f"💤 Durmiendo hasta {target_time.strftime('%H:%M')}")
                        time.sleep(5)
                        # Si entra comando manual, rompemos el sueño
                        if GLOBAL_STATE[target_name]["cmd"]: break
                    
                    driver.refresh()
                    
                except Exception as e:
                    update_status(f"❌ Error Envío: {str(e)[:50]}")
                    time.sleep(30)
            else:
                update_status("⚠️ NO LOGUEADO (Esperando...)")
                time.sleep(10)

        except Exception as e:
            update_status(f"🔥 Crash Hilo: {e}")
            if driver: driver.quit()
            driver = None
            time.sleep(30)

# ==========================================
#  ARRANQUE DE HILOS
# ==========================================
if __name__ != '__main__':
    # HILO 1: Patched
    t1 = threading.Thread(target=worker_bot, args=("Patched",), daemon=True)
    t1.start()
    
    # HILO 2: Voided (Le damos 10 seg de retraso para no saturar CPU al inicio)
    def start_voided_delayed():
        time.sleep(10)
        worker_bot("Voided")
        
    t2 = threading.Thread(target=start_voided_delayed, daemon=True)
    t2.start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
