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
#  DEFINICIÓN DE FOROS (TARGETS)
# ==========================================
TARGETS = {
    "Patched": {
        "url": "https://patched.to/",
        "login_check": "VirusNTO", # Texto para saber si estamos logueados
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
        "login_check": "messageInput", # Si vemos el input, estamos logueados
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
#  MEMORIA DEL BOT
# ==========================================
BOT_STATE = {
    "screenshot_base64": "",   
    "page_source": "",         
    "current_status": "Iniciando...",
    "command_queue": [],
    "cookies_frescas": { "Patched": [], "Voided": [] } # Almacén separado
}

app = Flask(__name__)

HTML_PANEL = """
<!DOCTYPE html>
<html>
<head>
    <title>Bot V14 - MultiTarget</title>
    <meta http-equiv="refresh" content="10">
    <style>
        body { font-family: monospace; background: #000; color: #0f0; padding: 10px; }
        .monitor { border: 2px solid #0f0; padding: 10px; margin-bottom: 10px; text-align: center; }
        img { max-width: 100%; border: 1px solid #fff; }
        .controls { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
        .box { border: 1px solid #444; padding: 10px; background: #111; }
        button { width: 100%; padding: 10px; background: #004400; color: #fff; border: 1px solid #0f0; cursor: pointer; font-weight: bold; }
        button:hover { background: #007700; }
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
        </div>
        <div class="box">
            <h3>🧠 Memoria</h3>
            <p>Patched Cookies: {{ p_cookies }}</p>
            <p>Voided Cookies: {{ v_cookies }}</p>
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
                                  status=BOT_STATE["current_status"],
                                  screenshot=BOT_STATE["screenshot_base64"],
                                  p_cookies=len(BOT_STATE["cookies_frescas"]["Patched"]),
                                  v_cookies=len(BOT_STATE["cookies_frescas"]["Voided"]))

@app.route('/cmd', methods=['POST'])
def command():
    action = request.form.get('action')
    BOT_STATE["command_queue"].append({"action": action})
    return redirect(url_for('panel'))

# ==========================================
#  LÓGICA
# ==========================================

def notificar_telegram(msg):
    try:
        import requests
        requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            data={"chat_id": TELEGRAM_CHAT_ID, "text": msg, "parse_mode": "HTML"})
    except: pass

def update_monitor(driver, status):
    print(status, flush=True)
    BOT_STATE["current_status"] = status
    if driver:
        try:
            BOT_STATE["screenshot_base64"] = driver.get_screenshot_as_base64()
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

def guardar_cookies_frescas(driver, nombre_foro):
    cookies = driver.get_cookies()
    if len(cookies) > 0:
        BOT_STATE["cookies_frescas"][nombre_foro] = cookies
        print(f"💾 {nombre_foro}: Cosechadas {len(cookies)} cookies frescas.", flush=True)

def inyectar_cookies(driver, nombre_foro):
    """Lógica inteligente: Usa frescas si hay, si no, usa semilla"""
    cookies_a_usar = []
    
    if len(BOT_STATE["cookies_frescas"][nombre_foro]) > 0:
        print(f"🍪 {nombre_foro}: Usando Cookies FRESCAS (Memoria)...", flush=True)
        cookies_a_usar = BOT_STATE["cookies_frescas"][nombre_foro]
    else:
        print(f"🍪 {nombre_foro}: Usando Cookies SEMILLA (Config)...", flush=True)
        raw = TARGETS[nombre_foro]["cookies"]
        ahora = int(time.time())
        for c in raw:
            nueva = c.copy()
            if 'lastvisit' in nueva['name']: nueva['value'] = str(ahora - 300)
            if 'lastactive' in nueva['name']: nueva['value'] = str(ahora)
            cookies_a_usar.append(nueva)

    for c in cookies_a_usar:
        try:
            cookie_limpia = {
                'name': c['name'],
                'value': c['value'],
                'domain': c.get('domain', f".{nombre_foro.lower()}.to"),
                'path': c.get('path', '/'),
                'secure': c.get('secure', True)
            }
            if 'expiry' in c: cookie_limpia['expiry'] = int(c['expiry'])
            driver.add_cookie(cookie_limpia)
        except: pass

def iniciar_navegador_docker():
    print("🚀 Iniciando Chrome...", flush=True)
    chrome_options = Options()
    proxy_plugin = create_proxy_auth_extension(PROXY_HOST, PROXY_PORT, PROXY_USER, PROXY_PASS)
    chrome_options.add_extension(proxy_plugin)
    chrome_options.binary_location = "/usr/bin/chromium"
    chrome_options.add_argument("--headless") 
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    service = Service("/usr/bin/chromedriver")
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

def ejecutar_shout(driver, nombre_foro, mensaje):
    config = TARGETS[nombre_foro]
    sels = config["selectors"]
    
    try:
        wait = WebDriverWait(driver, 15)
        
        # 1. CLICK CANAL MARKETPLACE
        update_monitor(driver, f"[{nombre_foro}] 🖱️ Buscando botón Marketplace...")
        btn_marketplace = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["btn_marketplace"])))
        btn_marketplace.click()
        time.sleep(2) 
        
        # 2. ESCRIBIR
        update_monitor(driver, f"[{nombre_foro}] 📝 Escribiendo...") 
        input_box = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["input_box"])))
        input_box.click()
        input_box.clear()
        
        for letra in mensaje:
            input_box.send_keys(letra)
            time.sleep(random.uniform(0.01, 0.05))
        time.sleep(0.5)
        
        # 3. ENVIAR
        update_monitor(driver, f"[{nombre_foro}] 🚀 Click Enviar...")
        btn_enviar = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["btn_send"])))
        btn_enviar.click()
        
        return True, "Enviado"
    except Exception as e:
        return False, str(e)

def procesar_comandos_usuario(driver):
    if BOT_STATE["command_queue"]:
        cmd = BOT_STATE["command_queue"].pop(0)
        accion = cmd["action"]
        update_monitor(driver, f"⚙️ Comando: {accion}")
        try:
            if accion == "refresh": driver.refresh()
            elif accion == "click_cloudflare":
                try: driver.execute_script("document.querySelector('div').shadowRoot.querySelector('input').click();")
                except: ActionChains(driver).move_by_offset(100, 200).click().perform()
        except: pass
        time.sleep(3)
        return True
    return False

# ==========================================
#  BUCLE PRINCIPAL (MULTI-TARGET)
# ==========================================
def run_bot_logic():
    time.sleep(5)
    driver = None
    
    while True:
        try:
            if driver is None:
                driver = iniciar_navegador_docker()

            # BUCLE PARA CADA FORO
            mensaje_ciclo = next(mensajes_rotativos)
            
            for nombre_foro, config in TARGETS.items():
                update_monitor(driver, f"🌍 Iniciando ciclo: {nombre_foro}")
                
                # 1. Preparar Contexto
                driver.delete_all_cookies()
                driver.get(config["url"] + "404_page_context") # Ir al dominio para poder poner cookies
                inyectar_cookies(driver, nombre_foro)
                
                # 2. Ir al Home
                driver.get(config["url"])
                
                # 3. Espera breve por Cloudflare
                time.sleep(5)
                procesar_comandos_usuario(driver) # Oportunidad para clickar si sale CF
                
                # 4. Verificar Login
                login_ok = False
                if config["login_check"] in driver.page_source:
                    login_ok = True
                else:
                    # Intento extra de espera
                    time.sleep(5)
                    if config["login_check"] in driver.page_source: login_ok = True

                if login_ok:
                    guardar_cookies_frescas(driver, nombre_foro)
                    
                    exito, log = ejecutar_shout(driver, nombre_foro, mensaje_ciclo)
                    
                    if exito:
                        guardar_cookies_frescas(driver, nombre_foro) # Guardar por si rotaron
                        update_monitor(driver, f"✅ {nombre_foro}: ENVIADO")
                        notificar_telegram(f"✅ <b>SHOUT ENVIADO: {nombre_foro}</b>")
                    else:
                        update_monitor(driver, f"❌ {nombre_foro} Fallo: {log}")
                        # Captura de pantalla del error
                        try: BOT_STATE["screenshot_base64"] = driver.get_screenshot_as_base64()
                        except: pass
                else:
                    update_monitor(driver, f"⚠️ {nombre_foro}: NO LOGUEADO (Revisar Panel)")
                    # Damos tiempo para intervención manual si es necesario
                    time.sleep(5)

                # Pequeña pausa entre foros
                time.sleep(10)

            # FIN DEL CICLO COMPLETO
            tiempo_dormir = random.uniform(MIN_MINUTOS, MAX_MINUTOS) * 60
            proximo = datetime.datetime.now() + datetime.timedelta(seconds=tiempo_dormir)
            update_monitor(driver, f"💤 Ciclo terminado. Durmiendo {tiempo_dormir/60:.1f} min. Próximo: {proximo.strftime('%H:%M')}")
            
            # Mantener driver vivo pero durmiendo
            time.sleep(tiempo_dormir)

        except Exception as e:
            update_monitor(driver, f"🔥 Crash General: {e}")
            if driver: driver.quit()
            driver = None
            time.sleep(60)

if __name__ != '__main__':
    threading.Thread(target=run_bot_logic, daemon=True).start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
