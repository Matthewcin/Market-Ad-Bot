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

# --- CONFIGURACIÓN DE TIEMPO ESTRICTA ---
TARGET_CYCLE_MINUTES = 31  # <--- EXACTAMENTE 31 MINUTOS DE CICLO
BUMP_INTERVAL = 86400 

LISTA_MENSAJES = [
    "🚀 **ONLY $75 USD – LIMITED TIME ➤** Config Cloud + OpenBullet Guide (113 Pages) | Web & App Configs step-by-step from scratch 🔥 **➜** https://t.me/myConfigCloud",
    "🔥🦠 $50 USD LIFETIME! ➤ 140+ Auto-Updating Configs for Openbullet & Silverbullet ➤ Accepting Custom Requests - https://t.me/myConfigCloud",
    "⚡ **START NOW – PAY LATER ➤** Cracking E-Book + Config Cloud | **Learn Web & App configs from 0, sell your own work, get 155+ auto-updated configs** https://t.me/myConfigCloud",
    "🤖 **NEED A CUSTOM TELEGRAM BOT? ➤** Shops, Auto-Reply, Management & Tools | **Python High Quality Coding from Scratch** 🔥 **➜** https://t.me/MateoDev",
    "🌐 **ELITE PROXY SOLUTIONS ➤** All Proxy Types Under One Roof! | Residential, Mobile & Datacenter | **Use code 20OFF for 20% OFF** ➜ https://coreproxy.io/"
]
mensajes_rotativos = cycle(LISTA_MENSAJES)

# ==========================================
#  LISTAS DE BUMP
# ==========================================
BUMP_LISTS = {
    "Patched": [
        "https://patched.to/showthread.php?tid=248122&action=bump",
        "https://patched.to/showthread.php?tid=127146&action=bump",
        "https://patched.to/showthread.php?tid=128149&action=bump",
        "https://patched.to/showthread.php?tid=127145&action=bump",
        "https://patched.to/showthread.php?tid=213836&action=bump",
        "https://patched.to/showthread.php?tid=256139&action=bump",
        "https://patched.to/showthread.php?tid=260547&action=bump",
        "https://patched.to/showthread.php?tid=136404&action=bump",
        "https://patched.to/showthread.php?tid=232065&action=bump",
        "https://patched.to/showthread.php?tid=124406&action=bump",
        "https://patched.to/showthread.php?tid=258542&action=bump",
        "https://patched.to/showthread.php?tid=207170&action=bump",
        "https://patched.to/showthread.php?tid=124409&action=bump",
        "https://patched.to/showthread.php?tid=259546&action=bump",
        "https://patched.to/showthread.php?tid=247377&action=bump",
        "https://patched.to/showthread.php?tid=259559&action=bump"
    ],
    "Voided": [
        "https://voided.to/showthread.php?tid=20230&action=bump",
        "https://voided.to/showthread.php?tid=11359&action=bump",
        "https://voided.to/showthread.php?tid=541&action=bump",
        "https://voided.to/showthread.php?tid=21964&action=bump",
        "https://voided.to/showthread.php?tid=21319&action=bump",
        "https://voided.to/showthread.php?tid=22060&action=bump",
        "https://voided.to/showthread.php?tid=16812&action=bump",
        "https://voided.to/showthread.php?tid=17924&action=bump",
        "https://voided.to/showthread.php?tid=544&action=bump",
        "https://voided.to/showthread.php?tid=212&action=bump",
        "https://voided.to/showthread.php?tid=209&action=bump",
        "https://voided.to/showthread.php?tid=21770&action=bump",
        "https://voided.to/showthread.php?tid=21966&action=bump",
        "https://voided.to/showthread.php?tid=16342&action=bump"
    ],
    "Cracked": [
        "https://cracked.sh/mod.php?tid=1821909&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.sh/Thread-E-Bank-Patagonia-API-W-C",
        "https://cracked.sh/mod.php?tid=1952059&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.sh/mod.php?tid=2012279&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.sh/mod.php?tid=2022263&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.sh/mod.php?tid=1693270&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.sh/mod.php?tid=2019478&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.sh/mod.php?tid=2017278&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.sh/mod.php?tid=1946493&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.sh/mod.php?tid=1969062&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.sh/mod.php?tid=1996007&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.sh/mod.php?tid=1800467&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.sh/mod.php?tid=1800482&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.sh/mod.php?tid=2020108&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd"
    ]
}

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
    "next_bump": 0,
    "necesita_2fa": False,
    "start_time": time.time(),
    "next_cycle_time": 0
}

app = Flask(__name__)

HTML_PANEL = """
<!DOCTYPE html>
<html>
<head>
    <title>Bot V43 - Strict 31m & New Ad</title>
    <meta http-equiv="refresh" content="8">
    <style>
        body { font-family: monospace; background: #000; color: #0f0; padding: 10px; }
        .monitor { border: 2px solid #0f0; padding: 10px; margin-bottom: 10px; text-align: center; position: relative;}
        img { max-width: 100%; border: 1px solid #fff; height: 350px; object-fit: contain; }
        .controls { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
        .box { border: 1px solid #444; padding: 10px; background: #111; }
        button { width: 100%; padding: 10px; background: #004400; color: #fff; border: 1px solid #0f0; cursor: pointer; font-weight: bold; }
        button:hover { background: #007700; }
        .highlight { color: cyan; font-weight: bold; }
        .alert-2fa { border: 2px solid #f00; background: #300; }
        .spy-controls { display: flex; gap: 5px; margin-bottom: 10px; }
        .spy-btn { background: #000044; border-color: #00f; }
        .spy-btn:hover { background: #000088; }
        .bump-status { background: #002200; padding: 5px; text-align: center; border: 1px solid #0f0; margin-bottom: 5px;}
    </style>
</head>
<body>
    <div class="bump-status">
        ⏰ PRÓXIMO CICLO: <span class="highlight">{{ next_cycle }}</span> | BUMP: <span class="highlight">{{ bump_time }}</span> | UPTIME: <span class="highlight">{{ uptime }}</span>
    </div>

    <h2>🎯 VISTO AHORA: <span class="highlight">{{ target }}</span></h2>
    <h3>ESTADO: {{ status }}</h3>
    
    <div class="monitor">
        {% if screenshot %}
            <img src="data:image/png;base64,{{ screenshot }}" />
        {% else %}
            <h3>NO HAY IMAGEN</h3>
        {% endif %}
    </div>

    <div class="box">
        <h3>👁️ CAMBIAR VISTA (SPYGLASS)</h3>
        <div class="spy-controls">
            <form action="/peek/Patched" method="post" style="flex:1"><button class="spy-btn">PATCHED</button></form>
            <form action="/peek/Voided" method="post" style="flex:1"><button class="spy-btn">VOIDED</button></form>
            <form action="/peek/Cracked" method="post" style="flex:1"><button class="spy-btn">CRACKED</button></form>
        </div>
    </div>

    <div class="box alert-2fa">
        <h3>🔐 SOLUCIÓN 2FA</h3>
        <form action="/solve_2fa" method="post">
            <input type="text" name="code" placeholder="Código (ej: 123456)" style="width:80%; padding:8px;" required>
            <button type="submit" style="width:auto;">🔓 ENVIAR</button>
        </form>
    </div>

    <div class="controls" style="margin-top:10px;">
        <div class="box">
            <h3>📝 Envío Manual</h3>
            <form action="/manual" method="post">
                <select name="target" style="width:100%; padding:5px; margin-bottom:5px;">
                    <option value="Patched">Patched.to</option>
                    <option value="Voided">Voided.to</option>
                    <option value="Cracked">Cracked.sh</option>
                </select>
                <input type="text" name="msg" placeholder="Mensaje..." style="width:95%; padding:5px;" required>
                <button type="submit">🚀 ENVIAR</button>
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
    bump_dt = datetime.datetime.fromtimestamp(BOT_STATE["next_bump"])
    uptime = str(datetime.timedelta(seconds=int(time.time() - BOT_STATE["start_time"])))
    
    if BOT_STATE["next_cycle_time"] > 0:
        cycle_dt = datetime.datetime.fromtimestamp(BOT_STATE["next_cycle_time"])
        cycle_str = cycle_dt.strftime("%H:%M:%S")
    else:
        cycle_str = "Trabajando..."
        
    return render_template_string(HTML_PANEL, 
                                  status=BOT_STATE["status"],
                                  target=BOT_STATE["current_target"],
                                  screenshot=BOT_STATE["screenshot_base64"],
                                  bump_time=bump_dt.strftime("%H:%M:%S"),
                                  uptime=uptime,
                                  next_cycle=cycle_str)

@app.route('/cmd', methods=['POST'])
def command():
    action = request.form.get('action')
    BOT_STATE["cmd_queue"].append({"action": action})
    BOT_STATE["waking_up"] = True 
    return redirect(url_for('panel'))

@app.route('/peek/<target>', methods=['POST'])
def peek(target):
    BOT_STATE["cmd_queue"].insert(0, {"action": "peek", "target": target})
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
    
    for c in cookies:
        try:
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
    if c: BOT_STATE["cookies_frescas"][target_name] = c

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
        try:
            update_monitor(driver, "🖱️ Buscando botón...", target_name)
            wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["btn_marketplace"]))).click()
            time.sleep(2)
        except:
            update_monitor(driver, "⚠️ No botón MKP (Saltando)", target_name)
        
        update_monitor(driver, f"📝 Escribiendo...", target_name)
        
        try:
            inp = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["input_box"])))
        except:
            try: inp = driver.find_element(By.NAME, "shout")
            except: inp = driver.find_element(By.TAG_NAME, "input")
            
        inp.click()
        time.sleep(0.5)
        inp.clear() # Limpiar
        
        if method == "PHYSICAL_SAFE":
            msg_clean = remove_emojis_linux(mensaje)
            
            for char in msg_clean:
                inp.send_keys(char)
                time.sleep(0.01)
            time.sleep(0.5)
            
            if target_name == "Cracked":
                update_monitor(driver, "🚀 Disparando jQuery Trigger...", target_name)
                driver.execute_script("""
                    var e = jQuery.Event("keypress");
                    e.which = 13;
                    e.keyCode = 13;
                    $("#message_input").trigger(e);
                """)
                
            else:
                inp.send_keys(Keys.RETURN)
                if not sels["btn_send"]:
                    try: driver.execute_script("arguments[0].form.submit();", inp)
                    except: pass
            
        else:
            driver.execute_script("""
                var el = arguments[0]; el.value = arguments[1];
                var descriptor = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                if(descriptor) descriptor.call(el, arguments[1]);
                el.dispatchEvent(new Event('input', {bubbles:true}));
                el.dispatchEvent(new Event('change', {bubbles:true}));
            """, inp, mensaje)
        
        time.sleep(2)
        
        if sels["btn_send"]:
            update_monitor(driver, "🚀 Click Enviar...", target_name)
            try:
                wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sels["btn_send"]))).click()
            except:
                driver.execute_script("document.querySelector(arguments[0]).click()", sels["btn_send"])
        
        time.sleep(2)
        texto_remanente = inp.get_attribute("value")
        if texto_remanente and len(texto_remanente) > 0:
            return False, "Texto remanente (Fallo Envío)"
            
        return True, "Enviado"

    except Exception as e:
        return False, str(e)

def procesar_bumps(driver, target_name):
    if target_name in BUMP_LISTS:
        links = BUMP_LISTS[target_name]
        count = len(links)
        notificar_telegram(f"🔄 <b>{target_name}:</b> Iniciando Bump de {count} hilos...")
        
        for i, link in enumerate(links):
            try:
                update_monitor(driver, f"🔄 Bumping {i+1}/{count}...", target_name)
                driver.get(link)
                
                if target_name == "Cracked":
                    time.sleep(10)
                else:
                    time.sleep(random.uniform(3, 5))
                    
            except Exception as e:
                print(f"Error Bump {link}: {e}")
        
        update_monitor(driver, "✅ BUMPS FINALIZADOS", target_name)
        notificar_telegram(f"✅ <b>{target_name}:</b> Bumps completados.")

def procesar_comandos(driver):
    if BOT_STATE["cmd_queue"]:
        cmd = BOT_STATE["cmd_queue"].pop(0)
        action = cmd["action"]
        
        if action == "peek":
            tgt = cmd["target"]
            update_monitor(driver, f"👀 MOVIENDO A: {tgt}", tgt)
            config = TARGETS[tgt]
            driver.delete_all_cookies()
            if tgt == "Cracked":
                driver.get(config["url"])
                time.sleep(3)
            driver.get(config["url"] + "404_pre")
            inyectar_cookies(driver, tgt)
            driver.get(config["url"])
            
            update_monitor(driver, f"👀 OBSERVANDO {tgt} (5s)...", tgt)
            time.sleep(5)
            update_monitor(driver, f"👀 OBSERVANDO {tgt} (Listo)", tgt)
            return True

        elif action == "solve_2fa":
            code = cmd["code"]
            tgt = "Cracked"
            config = TARGETS[tgt]
            sels = config["selectors"]
            
            update_monitor(driver, f"🔓 Escribiendo Código: {code}...", tgt)
            try:
                try: inp = driver.find_element(By.CSS_SELECTOR, sels["2fa_input"])
                except: inp = driver.find_element(By.TAG_NAME, "input")
                
                inp.clear()
                inp.send_keys(code)
                time.sleep(1)
                inp.send_keys(Keys.RETURN)
                
                try: driver.find_element(By.CSS_SELECTOR, sels["2fa_btn"]).click()
                except: pass
                
                update_monitor(driver, "⌛ Verificando...", tgt)
                time.sleep(8) 
                
                guardar_cookies(driver, tgt)
                
                if config["login_check"] in driver.page_source:
                    update_monitor(driver, "✅ 2FA LOGRADO", tgt)
                    notificar_telegram("✅ <b>CRACKED:</b> 2FA Superado.")
                else:
                    update_monitor(driver, "❌ CÓDIGO INCORRECTO", tgt)
            except Exception as e:
                update_monitor(driver, f"❌ Error 2FA: {str(e)[:50]}", tgt)
            time.sleep(2)
            return True

        elif action == "manual":
            tgt = cmd["target"]
            msg = cmd["msg"]
            update_monitor(driver, f"🚨 MANUAL: {tgt}", tgt)
            config = TARGETS[tgt]
            driver.delete_all_cookies()
            driver.get(config["url"] + "404_pre")
            inyectar_cookies(driver, tgt)
            driver.get(config["url"])
            time.sleep(5)
            
            exito, log = ejecutar_accion_foro(driver, tgt, msg)
            if exito: 
                update_monitor(driver, f"✅ OK ({log})", tgt)
                notificar_telegram(f"⚡ <b>MANUAL {tgt}</b>: OK")
            else: 
                update_monitor(driver, f"❌ ERROR: {log}", tgt)
            time.sleep(3)
            return True
            
        elif action == "refresh":
             driver.refresh()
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
            
            # --- START CYCLE TIMER ---
            start_cycle_time = time.time()
            BOT_STATE["next_cycle_time"] = 0 # Mostramos "Trabajando..." en el panel
            
            ahora = time.time()
            hacer_bump = False
            if ahora >= BOT_STATE["next_bump"]:
                hacer_bump = True
                print("⏰ ES HORA DE HACER BUMPS", flush=True)
            
            for target_name in ["Patched", "Voided", "Cracked"]:
                if procesar_comandos(driver): continue

                config = TARGETS[target_name]
                update_monitor(driver, "🌍 Cargando...", target_name)
                
                driver.delete_all_cookies()
                if target_name == "Cracked":
                    driver.get(config["url"])
                    time.sleep(5)
                
                driver.get(config["url"] + "404_context")
                inyectar_cookies(driver, target_name)
                driver.get(config["url"])
                
                time.sleep(5)
                
                if target_name == "Cracked" and "Two-Factor Authentication" in driver.page_source:
                    notificar_telegram("🔐 <b>CRACKED:</b> Pide 2FA. Bot detenido.")
                    start_hold = time.time()
                    while time.time() - start_hold < 600: 
                        update_monitor(driver, "🔐 ESPERANDO CÓDIGO...", target_name)
                        if procesar_comandos(driver): break 
                        time.sleep(2)
                
                if config["login_check"] in driver.page_source:
                    guardar_cookies(driver, target_name)
                    exito, log = ejecutar_accion_foro(driver, target_name, mensaje)
                    
                    if exito:
                        guardar_cookies(driver, target_name)
                        update_monitor(driver, f"✅ ENVIADO", target_name)
                        notificar_telegram(f"✅ <b>{target_name}</b>: Enviado.")
                    else:
                        update_monitor(driver, f"❌ ERROR: {log}", target_name)
                        notificar_telegram(f"❌ <b>{target_name}</b>: Fallo.\n<code>{log}</code>")
                    
                    if hacer_bump and target_name in BUMP_LISTS:
                        procesar_bumps(driver, target_name)
                        driver.get(config["url"])
                        time.sleep(3)

                else:
                    if target_name != "Cracked":
                        update_monitor(driver, "⚠️ NO LOGUEADO", target_name)
                
                time.sleep(5)

            if hacer_bump:
                BOT_STATE["next_bump"] = time.time() + BUMP_INTERVAL
                notificar_telegram(f"📅 Próxima ronda de Bumps: en 24 horas.")

            # --- SUEÑO COMPENSATORIO ESTRICTO (31 MINUTOS) ---
            elapsed_time = time.time() - start_cycle_time
            target_sleep_seconds = TARGET_CYCLE_MINUTES * 60  # 31 min * 60 = 1860 segundos
            
            # Restamos exactamente el tiempo que tardó en trabajar
            actual_sleep = target_sleep_seconds - elapsed_time
            
            if actual_sleep < 0: 
                actual_sleep = 10 # Fallback de seguridad si el trabajo tardó más de 31 mins
                
            BOT_STATE["next_cycle_time"] = time.time() + actual_sleep
            
            update_monitor(driver, f"💤 Ciclo en {elapsed_time/60:.1f}m. Duerme {actual_sleep/60:.1f}m para llegar a 31m.", "System")
            
            start_sleep = time.time()
            while time.time() - start_sleep < actual_sleep:
                if procesar_comandos(driver): break
                time.sleep(5) # Revisión rápida para comandos manuales

        except Exception as e:
            update_monitor(driver, f"🔥 Crash: {e}", "System")
            if driver: driver.quit()
            driver = None
            time.sleep(30)

if __name__ != '__main__':
    threading.Thread(target=run_bot_logic, daemon=True).start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
