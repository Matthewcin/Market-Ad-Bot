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
#  TARGETS
# ==========================================
TARGETS = {
    "Patched": {
        "url": "https://patched.to/",
        "login_check": "VirusNTO",
        "method": "PHYSICAL_SAFE",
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
        "method": "JS_INJECTION",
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
    },
    "Cracked": {
        "url": "https://cracked.sh/",
        "login_check": "shoutbox", 
        "method": "PHYSICAL_SAFE", 
        "selectors": {
            "btn_marketplace": "#shoutbox > div.shoutbox_header > ul > li:nth-child(2)", 
            "input_box": "#message_input",
            "btn_send": None,
            # SELECTORES 2FA ESPECÍFICOS
            "2fa_input": "#inner-container > table > tbody > tr > td > form > table > tbody > tr:nth-child(3) > td > input",
            "2fa_btn": "#inner-container > table > tbody > tr > td > form > table > tbody > tr:nth-child(4) > td > input"
        },
        "cookies": [
            {"name": "mybb[lastactive]", "value": "1745775239", "domain": ".cracked.sh", "path": "/", "secure": True, "expiry": 1777311240},
            {"name": "sid", "value": "8bceade43ca6667440587aebab3ac607", "domain": ".cracked.sh", "path": "/", "secure": True},
            {"name": "__ddg2_", "value": "PDSKdZjtUVZzTD1j", "domain": ".cracked.sh", "path": "/", "secure": False, "expiry": 1797206102},
            {"name": "loginattempts", "value": "1", "domain": ".cracked.sh", "path": "/", "secure": True, "expiry": 1777311240},
            {"name": "__ddg1_", "value": "AtklYML1bca3KjWfSYf2", "domain": ".cracked.sh", "path": "/", "secure": False, "expiry": 1777138968},
            {"name": "__ddg10_", "value": "1770756065", "domain": ".cracked.sh", "path": "/", "secure": False, "expiry": 1772128838},
            {"name": "__ddg8_", "value": "gsWFlwdcDuJyukuN", "domain": ".cracked.sh", "path": "/", "secure": False, "expiry": 1772128838},
            {"name": "__ddg9_", "value": "131.221.0.8", "domain": ".cracked.sh", "path": "/", "secure": False, "expiry": 1772128838},
            {"name": "__ddgid_", "value": "g8pJPShpedruTKy5", "domain": ".cracked.sh", "path": "/", "secure": False, "expiry": 1792171181},
            {"name": "mybb[announcements]", "value": "0", "domain": ".cracked.sh", "path": "/", "secure": True, "expiry": 1801807325},
            {"name": "mybb[lastvisit]", "value": "1745722043", "domain": ".cracked.sh", "path": "/", "secure": True, "expiry": 1777310565},
            {"name": "mybbuser", "value": "1141637_eaHVLfkB2f7OBQSkeIlpQIMkRlzELo9yKhrqYygnaZxTKlkPGW", "domain": ".cracked.sh", "path": "/", "secure": True, "sameSite": "Lax", "expiry": 1777311240}
        ]
    }
}

# ==========================================
#  MEMORIA DEL BOT
# ==========================================
BOT_STATE = { 
    "status": "Iniciando...", 
    "current_target": "None", 
    "cookies_frescas": { "Patched": [], "Voided": [], "Cracked": [] }, 
    "cmd_queue": [], 
    "waking_up": False,
    "necesita_2fa": False # Bandera para alerta en panel
}

app = Flask(__name__)

HTML_PANEL = """
<!DOCTYPE html>
<html>
<head>
    <title>Bot V28 - 2FA Solver</title>
    <meta http-equiv="refresh" content="5">
    <style>
        body { font-family: monospace; background: #000; color: #0f0; padding: 10px; }
        .monitor { border: 2px solid #0f0; padding: 10px; margin-bottom: 10px; text-align: center; position: relative;}
        img { max-width: 100%; border: 1px solid #fff; height: 350px; object-fit: contain; }
        .controls { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
        .box { border: 1px solid #444; padding: 10px; background: #111; }
        button { width: 100%; padding: 10px; background: #004400; color: #fff; border: 1px solid #0f0; cursor: pointer; font-weight: bold; }
        button:hover { background: #007700; }
        .highlight { color: cyan; font-weight: bold; }
        .alert-2fa { border: 2px solid red; background: #200; animation: blink 1s infinite; }
        @keyframes blink { 50% { border-color: yellow; } }
    </style>
</head>
<body>
    <h2>🎯 TARGET: <span class="highlight">{{ target }}</span></h2>
    <h3>ESTADO: {{ status }}</h3>
    
    <div class="monitor">
        {% if screenshot %}
            <img src="data:image/png;base64,{{ screenshot }}" />
        {% else %}
            <h3>NO HAY IMAGEN</h3>
        {% endif %}
    </div>

    {% if necesita_2fa %}
    <div class="box alert-2fa" style="grid-column: span 2;">
        <h3>🔐 CRACKED PIDE 2FA</h3>
        <p>Escribe el código de tu App/Correo abajo:</p>
        <form action="/solve_2fa" method="post">
            <input type="text" name="code" placeholder="Código 2FA (ej: 123456)" style="width:70%; padding:10px; font-size:16px;" required>
            <button type="submit" style="width:25%;">🔓 DESBLOQUEAR</button>
        </form>
    </div>
    {% endif %}

    <div class="controls">
        <div class="box">
            <h3>📝 Envío Manual</h3>
            <form action="/manual" method="post">
                <select name="target" style="width:100%; padding:5px; margin-bottom:5px;">
                    <option value="Patched">Patched.to</option>
                    <option value="Voided">Voided.to</option>
                    <option value="Cracked">Cracked.sh</option>
                </select>
                <input type="text" name="msg" placeholder="Mensaje..." style="width:95%; padding:5px;" required>
                <button type="submit" style="margin-top:5px;">🚀 ENVIAR</button>
            </form>
        </div>
        <div class="box">
            <h3>⚡ Acciones</h3>
            <form action="/cmd" method="post"><input type="hidden" name="action" value="click_cloudflare"><button type="submit">🖱️ Click Cloudflare</button></form>
            <form action="/cmd" method="post"><input type="hidden" name="action" value="refresh"><button type="submit">🔄 Refrescar</button></form>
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
                                  necesita_2fa=BOT_STATE["necesita_2fa"])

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

@app.route('/solve_2fa', methods=['POST'])
def solve_2fa():
    code = request.form.get('code')
    BOT_STATE["cmd_queue"].append({"action": "solve_2fa", "code": code})
    BOT_STATE["waking_up"] = True
    BOT_STATE["necesita_2fa"] = False # Ocultar alerta mientras procesa
    return redirect(url_for('panel'))

# ==========================================
#  UTILIDADES
# ==========================================

def remove_emojis_linux(text):
    return "".join(c for c in text if ord(c) < 65536)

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
            # Determinamos el dominio
            domain = c.get('domain', '')
            if not domain:
                domain = f".{target_name.lower()}.to"
                if target_name == "Cracked": domain = ".cracked.sh"

            cookie = {
                'name': c['name'],
                'value': c['value'],
                'domain': domain,
                'path': '/',
                'secure': c.get('secure', True)
            }
            if 'expiry' in c: cookie['expiry'] = int(c['expiry'])
            elif 'expirationDate' in c: cookie['expiry'] = int(c['expirationDate'])
            driver.add_cookie(cookie)
        except: pass

def guardar_cookies(driver, target_name):
    c = driver.get_cookies()
    if c: 
        BOT_STATE["cookies_frescas"][target_name] = c
        print(f"🍪 {target_name}: Cookies actualizadas y guardadas.")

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
    return webdriver.Chrome(service=Service("/usr/bin/chromedriver"), options=options)

def ejecutar_accion_foro(driver, target_name, mensaje):
    config = TARGETS[target_name]
    sels = config["selectors"]
    method = config["method"]
    wait = WebDriverWait(driver, 15)

    try:
        # 1. MARKETPLACE
        try:
            update_monitor(driver, "🖱️ Buscando botón...", target_name)
            wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["btn_marketplace"]))).click()
            time.sleep(2)
        except:
            update_monitor(driver, "⚠️ No botón MKP (Saltando)", target_name)
        
        # 2. ESCRIBIR
        update_monitor(driver, f"📝 Escribiendo...", target_name)
        inp = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["input_box"])))
        inp.click()
        
        if method == "PHYSICAL_SAFE":
            msg_clean = remove_emojis_linux(mensaje)
            inp.clear()
            for char in msg_clean:
                inp.send_keys(char)
                time.sleep(0.01)
            time.sleep(0.5)
            inp.send_keys(Keys.RETURN)
        else:
            driver.execute_script("""
                var el = arguments[0]; el.value = arguments[1];
                var descriptor = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                if(descriptor) descriptor.call(el, arguments[1]);
                el.dispatchEvent(new Event('input', {bubbles:true}));
                el.dispatchEvent(new Event('change', {bubbles:true}));
            """, inp, mensaje)
        
        time.sleep(1)
        
        # 3. ENVIAR
        if sels["btn_send"]:
            update_monitor(driver, "🚀 Click Enviar...", target_name)
            try:
                wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["btn_send"]))).click()
            except:
                driver.execute_script("document.querySelector(arguments[0]).click()", sels["btn_send"])
        else:
             update_monitor(driver, "🚀 Enviando (Enter Key)...", target_name)
            
        return True, "Enviado"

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
        
        # --- NUEVA ACCIÓN: SOLVE 2FA ---
        elif act == "solve_2fa":
            code = cmd["code"]
            tgt = "Cracked"
            config = TARGETS[tgt]
            sels = config["selectors"]
            
            update_monitor(driver, f"🔓 INTENTANDO 2FA ({code})...", tgt)
            try:
                # 1. Escribir código
                inp = driver.find_element(By.CSS_SELECTOR, sels["2fa_input"])
                inp.clear()
                inp.send_keys(code)
                time.sleep(1)
                
                # 2. Clic en Verificar
                btn = driver.find_element(By.CSS_SELECTOR, sels["2fa_btn"])
                btn.click()
                
                update_monitor(driver, "⌛ Verificando...", tgt)
                time.sleep(5) # Esperar recarga
                
                # 3. Guardar cookies nuevas (¡CRUCIAL!)
                guardar_cookies(driver, tgt)
                
                # 4. Verificar éxito
                if config["login_check"] in driver.page_source:
                    update_monitor(driver, "✅ 2FA EXITOSO", tgt)
                    notificar_telegram("✅ <b>CRACKED:</b> 2FA Superado. Sesión guardada.")
                else:
                    update_monitor(driver, "❌ 2FA FALLÓ (Código o Error)", tgt)
            except Exception as e:
                update_monitor(driver, f"❌ Error 2FA: {e}", tgt)
            
            time.sleep(3)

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
            
            for target_name in ["Patched", "Voided", "Cracked"]:
                config = TARGETS[target_name]
                update_monitor(driver, "🌍 Cargando...", target_name)
                
                driver.delete_all_cookies()
                if target_name == "Cracked":
                    driver.get(config["url"]) # Pre-carga
                    time.sleep(5)
                
                driver.get(config["url"] + "404_context")
                inyectar_cookies(driver, target_name)
                driver.get(config["url"])
                
                for _ in range(3):
                    if procesar_comandos(driver): break
                    time.sleep(2)
                
                # --- CHECK LOGIN Y 2FA ---
                page_source = driver.page_source
                
                # 1. ¿Logueado Correctamente?
                if config["login_check"] in page_source:
                    guardar_cookies(driver, target_name)
                    exito, log = ejecutar_accion_foro(driver, target_name, mensaje)
                    if exito:
                        guardar_cookies(driver, target_name)
                        update_monitor(driver, f"✅ ENVIADO", target_name)
                        notificar_telegram(f"✅ <b>{target_name}</b>: Enviado.")
                    else:
                        update_monitor(driver, f"❌ ERROR: {log}", target_name)
                        notificar_telegram(f"❌ <b>{target_name}</b>: Fallo.\n<code>{log}</code>")
                
                # 2. ¿Pide 2FA? (Caso Cracked)
                elif target_name == "Cracked" and "Two-Factor Authentication" in page_source:
                    update_monitor(driver, "🔐 ESPERANDO CÓDIGO 2FA", target_name)
                    notificar_telegram(f"🔐 <b>CRACKED:</b> Pide 2FA. Ve al panel para resolverlo.")
                    BOT_STATE["necesita_2fa"] = True
                    
                    # Entramos en un bucle de espera hasta que el usuario resuelva
                    start_wait = time.time()
                    while time.time() - start_wait < 300: # Esperar 5 min max
                        if procesar_comandos(driver): # Aquí procesará el 'solve_2fa'
                            break
                        time.sleep(2)
                    
                    BOT_STATE["necesita_2fa"] = False # Limpiar alerta si pasa el tiempo
                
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
