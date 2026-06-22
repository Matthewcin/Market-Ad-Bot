import time
import random
import datetime
import threading
import os
import sys
import json
import zipfile
import requests
from flask import Flask, request, render_template_string, redirect, url_for
from itertools import cycle

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

TELEGRAM_BOT_TOKEN = "8512201629:AAFYKnKttqURljq28VB3yjrdpK4HwFsSf2I" 
TELEGRAM_CHAT_ID = "-5172904911" 

TARGET_CYCLE_MINUTES = 31 
BUMP_INTERVAL = 86400 

VOIDED_PROXY = {
    "host": "191.96.254.138",
    "port": 6185,
    "user": "virusnto",
    "password": "44489347asd"
}

LISTA_MENSAJES = [
    "🚀 **ONLY $100 USD ➤** Config Cloud + OpenBullet Guide (113 Pages) | Web & App Configs step-by-step from scratch 🔥 **➜** https://t.me/myConfigCloud",
    "🔥🦠 $50 USD LIFETIME! ➤ 160+ Auto-Updating Configs for Openbullet & Silverbullet ➤ Accepting Custom Requests - https://t.me/myConfigCloud",
    "⚡ **START NOW – PAY LATER ➤** Cracking E-Book + Config Cloud | **Learn Web & App configs from 0, sell your own work, get 155+ auto-updated configs** https://t.me/myConfigCloud",
    "🤖 **NEED A CUSTOM TELEGRAM BOT? ➤** Shops, Auto-Reply, Management & Tools | **Python High Quality Coding from Scratch** 🔥 **➜** https://t.me/myConfigCloud"
]
mensajes_rotativos = cycle(LISTA_MENSAJES)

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
        "https://voided.to/showthread.php?tid=33544&action=bump",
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
        "https://cracked.st/mod.php?tid=2111907&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.ax/mod.php?tid=1821909&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.ax/mod.php?tid=1952059&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.ax/mod.php?tid=2012279&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.ax/mod.php?tid=2022263&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.ax/mod.php?tid=1693270&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.ax/mod.php?tid=2019478&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.ax/mod.php?tid=2017278&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.ax/mod.php?tid=1946493&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.ax/mod.php?tid=1969062&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.ax/mod.php?tid=1996007&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.ax/mod.php?tid=1800467&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.ax/mod.php?tid=1800482&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.ax/mod.php?tid=2020108&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd"
    ]
}

TARGETS = {
    "Patched": {
        "url": "https://patched.to/",
        "login_check": "VirusNTO",
        "selectors": {
            "btn_marketplace": "ul.chat-channels button",
            "input_box": ".chat-form-input-editable", 
            "btn_send": ".chat-form-controls-send" 
        },
        "cookies": [
    {"name": "mybb[lastvisit]", "value": "1778371677", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "mybb[lastactive]", "value": "1781036273", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "cf_clearance", "value": "eGCajUxqYF8VemiveCJqvxxYeb8SUlBe2fcnDBa0_bw-1782155583-1.2.1.1-Ngm0ANJSNprp5c4zGnbyYbtP0u3h8pWbJiDdK3taEpCXtmyTHqNL0Mb3liltD7rtABbwHHs3Qhe2uZDmH.Vsmou0twq3u9OoxBxWTYNKnS5O2llyI.8bH1y7.YA7Y.1.9O9nT80EMLXzrinxgHYhNRfH.Tze2bdOSFaerr6KsHij6c8JKQvz3U1q1pYHkPNBG2cfBWlAajGK1GFKJZ8hTVoFPlhZkPMzA0S88E0t8okOTIpJay7Ri0SB43WEO4FiERf47xAIqrTknTVrSabeM2Dy2VGf6.J1qpjinVVlC.aNckjBdahBAcMcf1MOdhP_sYUCOPyTISQaGRYIRZeBljQjT4Zcjl33MniwcjBNVjH23ZENQQCIYhCh0rYplBz0cgym2lN1bjOmmkcb.58shy8qgERlPIWFMZOkzr3og6dhCClDQhpLuLVUQBqFa5v4", "domain": ".patched.to", "path": "/", "secure": True, "sameSite": "no_restriction"},
    {"name": "sid", "value": "129d101708698bdf8c163089bb109e7f", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "loginattempts", "value": "1", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "my2fa_token", "value": "Zm2TlWunszNH5cEjnESDJdtavLxAVXSF", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "mybb[announcements]", "value": "0", "domain": ".patched.to", "path": "/", "secure": True},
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
            {"name": "cf_clearance", "value": "PEGA_AQUI_EL_VALOR_DE_LA_COOKIE", "domain": ".voided.to", "path": "/", "secure": True},
            {"name": "sid", "value": "fa24df1c8668c6cd600c7886d7810054", "domain": ".voided.to", "path": "/", "secure": True},
            {"name": "_ga_9LQJ188TZ4", "value": "GS2.1.s1776732676$o7$g1$t1776732766$j59$l0$h0", "domain": ".voided.to", "path": "/", "secure": False, "expiry": 1811292766},
            {"name": "loginattempts", "value": "1", "domain": ".voided.to", "path": "/", "secure": True, "expiry": 1806106562},
            {"name": "mybb[lastactive]", "value": "1774570583", "domain": ".voided.to", "path": "/", "secure": True, "expiry": 1806106583},
            {"name": "_ga", "value": "GA1.1.1388349078.1774570532", "domain": ".voided.to", "path": "/", "secure": False, "expiry": 1811292766},
            {"name": "_ga_67071HEX29", "value": "GS2.1.s1776732676$o53$g1$t1776732766$j59$l0$h0", "domain": ".voided.to", "path": "/", "secure": False, "expiry": 1811292766},
            {"name": "_ga_LZC54FKDFM", "value": "GS2.1.s1776732673$o6$g1$t1776732765$j60$l0$h0", "domain": ".voided.to", "path": "/", "secure": False, "expiry": 1811292766},
            {"name": "my2fa_token", "value": "grCgT8QmPnl9bYaFVvRTIE4ErRRMZ7GN", "domain": ".voided.to", "path": "/", "secure": True, "expiry": 1809130584},
            {"name": "mybb[lastvisit]", "value": "1774570529", "domain": ".voided.to", "path": "/", "secure": True, "expiry": 1806106530},
            {"name": "mybbuser", "value": "155_DF1Gmf2mftZOoyfzEE50mTHJ4lCyqtGKc0Lc14WbY9s4iGoog6", "domain": ".voided.to", "path": "/", "secure": True, "sameSite": "Lax", "expiry": 1806106562}
        ]
    },
    "Cracked": {
        "url": "https://cracked.st/",
        "login_check": "shoutbox", 
        "selectors": {
            "btn_marketplace": "#shoutbox > div.shoutbox_header > ul > li:nth-child(2)", 
            "input_box": "#message_input", 
            "btn_send": None,
            "2fa_input": "#inner-container > table > tbody > tr > td > form > table > tbody > tr:nth-child(3) > td > input",
            "2fa_btn": "#inner-container > table > tbody > tr > td > form > table > tbody > tr:nth-child(4) > td > input"
        },
        "cookies": [
    {"name": "mybb[lastactive]", "value": "1779055718", "domain": ".cracked.st", "path": "/", "secure": True, "expiry": 1810591721},
    {"name": "sid", "value": "32e759fb9985fe68309a571a493ded34", "domain": ".cracked.st", "path": "/", "secure": True},
    {"name": "loginattempts", "value": "1", "domain": ".cracked.st", "path": "/", "secure": True, "expiry": 1810591721},
    {"name": "__ddg1_", "value": "KwCh2AP8ktULivCKO8pS", "domain": ".cracked.st", "path": "/", "secure": False, "expiry": 1809980003},
    {"name": "__ddg10_", "value": "1779057005", "domain": ".cracked.st", "path": "/", "secure": False, "expiry": 1780022242},
    {"name": "__ddg8_", "value": "yE6pvJVMaHOBz9uN", "domain": ".cracked.st", "path": "/", "secure": False, "expiry": 1780022242},
    {"name": "__ddg9_", "value": "181.29.113.4", "domain": ".cracked.st", "path": "/", "secure": False, "expiry": 1780022242},
    {"name": "mybb[lastvisit]", "value": "1778444017", "domain": ".cracked.st", "path": "/", "secure": True, "expiry": 1810591566},
    {"name": "mybbuser", "value": "1141637_eaHVLfkB2f7OBQSkeIlpQIMkRlzELo9yKhrqYygnaZxTKlkPGW", "domain": ".cracked.st", "path": "/", "secure": True, "sameSite": "Lax", "expiry": 1810591721}
]
    }
}

BOT_STATE = { 
    "status": "Initializing...", 
    "current_target": "None", 
    "cookies_frescas": { "Patched": [], "Voided": [], "Cracked": [] }, 
    "cmd_queue": [], 
    "waking_up": False, 
    "next_bump": 0, 
    "necesita_2fa": False, 
    "start_time": time.time(), 
    "next_cycle_time": 0,
    "screenshot_base64": None
}

app = Flask(__name__)

HTML_PANEL = """
<!DOCTYPE html>
<html>
<head>
    <title>Bot V74 - Stealth Engine</title>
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
        .bump-status { background: #002200; padding: 5px; text-align: center; border: 1px solid #0f0; margin-bottom: 5px;}
    </style>
</head>
<body>
    <div class="bump-status">
        ⏰ NEXT CYCLE: <span class="highlight">{{ next_cycle }}</span> | BUMP: <span class="highlight">{{ bump_time }}</span>
    </div>
    <h2>🎯 TARGET NOW: <span class="highlight">{{ target }}</span></h2>
    <h3>STATUS: {{ status }}</h3>
    <div class="monitor">
        {% if screenshot %}
            <img src="data:image/png;base64,{{ screenshot }}" />
        {% else %}
            <h3>NO IMAGE</h3>
        {% endif %}
    </div>
    <div class="box">
        <h3>👁️ SPYGLASS VIEW</h3>
        <div style="display:flex; gap:5px;">
            <form action="/peek/Patched" method="post" style="flex:1"><button style="background:#004">PATCHED</button></form>
            <form action="/peek/Voided" method="post" style="flex:1"><button style="background:#004">VOIDED</button></form>
            <form action="/peek/Cracked" method="post" style="flex:1"><button style="background:#004">CRACKED</button></form>
        </div>
    </div>
    <div class="box" style="border-color:red;">
        <h3>🔐 2FA SOLUTION</h3>
        <form action="/solve_2fa" method="post">
            <input type="text" name="code" placeholder="Code..." style="width:70%; padding:8px;">
            <button type="submit" style="width:25%;">🔓</button>
        </form>
    </div>
    <div class="controls" style="margin-top:10px;">
        <div class="box">
            <h3>📝 Manual Send</h3>
            <form action="/manual" method="post">
                <select name="target" style="width:100%; margin-bottom:5px;">
                    <option value="Patched">Patched</option>
                    <option value="Voided">Voided</option>
                    <option value="Cracked">Cracked</option>
                </select>
                <input type="text" name="msg" placeholder="Msg..." style="width:90%; padding:5px;">
                <button type="submit">🚀</button>
            </form>
        </div>
        <div class="box">
            <h3>⚡ System</h3>
            <form action="/cmd" method="post"><input type="hidden" name="action" value="click_cloudflare"><button type="submit" style="background:#800">🖱️ CF CLICK</button></form>
            <form action="/cmd" method="post" style="margin-top:5px;"><input type="hidden" name="action" value="refresh"><button type="submit">🔄 Refresh</button></form>
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def panel():
    if BOT_STATE["next_bump"] > 0:
        bump_str = datetime.datetime.fromtimestamp(BOT_STATE["next_bump"]).strftime("%H:%M:%S")
    else:
        bump_str = "Pending..."

    if BOT_STATE["next_cycle_time"] > 0:
        cycle_str = datetime.datetime.fromtimestamp(BOT_STATE["next_cycle_time"]).strftime("%H:%M:%S")
    else:
        cycle_str = "Working..."

    uptime = str(datetime.timedelta(seconds=int(time.time() - BOT_STATE["start_time"])))
    return render_template_string(HTML_PANEL, status=BOT_STATE["status"], target=BOT_STATE["current_target"], screenshot=BOT_STATE["screenshot_base64"], bump_time=bump_str, next_cycle=cycle_str, uptime=uptime)

@app.route('/cmd', methods=['POST'])
def command():
    BOT_STATE["cmd_queue"].append({"action": request.form.get('action')})
    BOT_STATE["waking_up"] = True 
    return redirect(url_for('panel'))

@app.route('/peek/<target>', methods=['POST'])
def peek(target):
    BOT_STATE["cmd_queue"].insert(0, {"action": "peek", "target": target})
    BOT_STATE["waking_up"] = True 
    return redirect(url_for('panel'))

@app.route('/manual', methods=['POST'])
def manual():
    BOT_STATE["cmd_queue"].append({"action": "manual", "target": request.form.get('target'), "msg": request.form.get('msg')})
    BOT_STATE["waking_up"] = True 
    return redirect(url_for('panel'))

@app.route('/solve_2fa', methods=['POST'])
def solve_2fa():
    BOT_STATE["cmd_queue"].append({"action": "solve_2fa", "code": request.form.get('code')})
    BOT_STATE["waking_up"] = True
    return redirect(url_for('panel'))

def remove_emojis_linux(text): return "".join(c for c in text if ord(c) < 65536)

def notificar_telegram(msg):
    try: 
        res = requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage", data={"chat_id": TELEGRAM_CHAT_ID, "text": msg, "parse_mode": "HTML"}, timeout=10)
        if res.status_code != 200:
            print(f"Telegram API Error: {res.status_code} - {res.text}", flush=True)
    except Exception as e: 
        print(f"Telegram Connection Error: {e}", flush=True)

def update_monitor(driver, status, target=None):
    BOT_STATE["status"] = status
    if target: BOT_STATE["current_target"] = target
    if driver:
        try: BOT_STATE["screenshot_base64"] = driver.get_screenshot_as_base64()
        except: pass

def create_proxy_auth_extension(proxy_host, proxy_port, proxy_username, proxy_password):
    manifest_json = """{"version": "1.0.0", "manifest_version": 2, "name": "Chrome Proxy", "permissions": ["proxy", "tabs", "unlimitedStorage", "storage", "<all_urls>", "webRequest", "webRequestBlocking"], "background": {"scripts": ["background.js"]}, "minimum_chrome_version":"22.0.0"}"""
    background_js = f"""var config = {{mode: "fixed_servers", rules: {{singleProxy: {{scheme: "http", host: "{proxy_host}", port: parseInt({proxy_port})}}, bypassList: ["localhost"]}}}}; chrome.proxy.settings.set({{value: config, scope: "regular"}}, function() {{}}); function callbackFn(details) {{return {{authCredentials: {{username: "{proxy_username}", password: "{proxy_password}"}}}};}} chrome.webRequest.onAuthRequired.addListener(callbackFn, {{urls: ["<all_urls>"]}}, ['blocking']);"""
    plugin_file = 'proxy_auth_plugin.zip'
    with zipfile.ZipFile(plugin_file, 'w') as zp:
        zp.writestr("manifest.json", manifest_json); zp.writestr("background.js", background_js)
    return os.path.abspath(plugin_file)

def inyectar_cookies(driver, target_name):
    cookies = BOT_STATE["cookies_frescas"][target_name] or TARGETS[target_name]["cookies"]
    for c in cookies:
        try:
            domain = c.get('domain', f".{target_name.lower()}.to" if target_name != "Cracked" else ".cracked.ax")
            if target_name == "Voided": domain = ".voided.to"
            cookie = {'name': c['name'], 'value': c['value'], 'domain': domain, 'path': '/', 'secure': c.get('secure', True)}
            if 'expiry' in c: cookie['expiry'] = int(c['expiry'])
            driver.add_cookie(cookie)
        except: pass

def guardar_cookies(driver, target_name):
    c = driver.get_cookies()
    if c: BOT_STATE["cookies_frescas"][target_name] = c

def init_driver(target_name="Direct"):
    options = Options()
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    if target_name == "Voided":
        plugin_file = create_proxy_auth_extension(VOIDED_PROXY["host"], VOIDED_PROXY["port"], VOIDED_PROXY["user"], VOIDED_PROXY["password"])
        options.add_extension(plugin_file)
        
    driver = webdriver.Chrome(service=Service("/usr/bin/chromedriver"), options=options)
    
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined});"
    })
    
    return driver

def get_driver(target_name, current_driver, current_env):
    env_needed = "Voided" if target_name == "Voided" else "Direct"
    if current_driver is None or current_env != env_needed:
        if current_driver:
            try: current_driver.quit()
            except: pass
        current_driver = init_driver(target_name)
        current_env = env_needed
    return current_driver, current_env

def ejecutar_accion_foro(driver, target_name, mensaje):
    config = TARGETS[target_name]
    msg_clean = remove_emojis_linux(mensaje)
    
    try:
        update_monitor(driver, "🖱️ Targeting Marketplace...", target_name)
        try:
            if target_name == "Patched":
                market_active = False
                for _ in range(10):
                    clicked = driver.execute_script("""
                        var btns = document.querySelectorAll('ul.chat-channels button');
                        for(var i=0; i<btns.length; i++){
                            if(btns[i].textContent.indexOf('Marketplace') !== -1){
                                btns[i].click(); 
                                return true;
                            }
                        }
                        return false;
                    """)
                    if not clicked:
                        raise Exception("CRITICO: Boton Marketplace no encontrado.")
                    
                    time.sleep(2)
                    
                    is_active = driver.execute_script("""
                        var activeBtn = document.querySelector('ul.chat-channels button.active');
                        if(activeBtn && activeBtn.textContent.indexOf('Marketplace') !== -1){
                            return true;
                        }
                        return false;
                    """)
                    
                    if is_active:
                        market_active = True
                        break
                        
                if not market_active:
                    raise Exception("CRITICO: El boton Marketplace no logro estar 'active' tras varios intentos. Abortando.")
                    
            elif target_name == "Voided":
                driver.execute_script("var btn = document.querySelector('a[data-shoutbox-room=\"#market\"]'); if(btn) btn.click();")
            elif target_name == "Cracked":
                WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.CSS_SELECTOR, config["selectors"]["btn_marketplace"]))).click()
        except Exception as e: 
            print(f"MKP Click Error {target_name}: {e}")
            raise Exception(str(e))
        
        time.sleep(3)
        update_monitor(driver, "🚀 Injecting JS Payload...", target_name)
        
        if target_name == "Patched":
            script = """
                try {
                    var activeBtn = document.querySelector('ul.chat-channels button.active');
                    if(!activeBtn || activeBtn.textContent.indexOf('Marketplace') === -1){
                        return false; 
                    }
                    var chatBox = document.querySelector('.chat-form-input-editable');
                    if(chatBox) {
                        chatBox.focus();
                        document.execCommand('insertText', false, arguments[0]);
                        setTimeout(function() {
                            var sendBtn = document.querySelector('.chat-form-controls-send');
                            if(sendBtn) sendBtn.click();
                        }, 500);
                        return true;
                    }
                    return false;
                } catch(e) { return false; }
            """
            res = driver.execute_script(script, msg_clean)
            if not res: raise Exception("CRITICO: Intento de escritura en sala incorrecta evitado por el candado JS.")
            
        elif target_name == "Voided":
            script = """
                try {
                    let chatBox = document.getElementById('messageInput');
                    if(chatBox) {
                        let nativeInputValueSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                        nativeInputValueSetter.call(chatBox, arguments[0]);
                        chatBox.dispatchEvent(new Event('input', { bubbles: true }));
                        setTimeout(function() {
                            let btn = document.getElementById('sendMessageButton');
                            if(btn) btn.click();
                        }, 500);
                        return true;
                    }
                    return false;
                } catch(e) { return false; }
            """
            res = driver.execute_script(script, msg_clean)
            if not res: raise Exception("Chatbox not found on Voided")
            
        elif target_name == "Cracked":
            try:
                inp = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, config["selectors"]["input_box"])))
                inp.click()
                inp.clear()
                for char in msg_clean:
                    inp.send_keys(char)
                    time.sleep(0.01)
                time.sleep(0.5)
                driver.execute_script('try { var e = jQuery.Event("keypress"); e.which = 13; e.keyCode = 13; $("#message_input").trigger(e); } catch(err) {}')
            except: pass
            
        time.sleep(3)
        return True, "Payload delivered"
    except Exception as e: 
        return False, str(e)

def procesar_bumps(driver, target_name):
    if target_name in BUMP_LISTS:
        links = BUMP_LISTS[target_name]; count = len(links)
        notificar_telegram(f"🔄 <b>{target_name}:</b> Bumping {count}...")
        for i, link in enumerate(links):
            try:
                update_monitor(driver, f"🔄 {i+1}/{count}", target_name); driver.get(link)
                time.sleep(10 if target_name == "Cracked" else 5)
            except: pass
        notificar_telegram(f"✅ <b>{target_name}:</b> Bumps OK.")

def procesar_comandos(driver):
    if BOT_STATE["cmd_queue"]:
        cmd = BOT_STATE["cmd_queue"].pop(0); act = cmd["action"]
        if act == "peek":
            tgt = cmd["target"]; config = TARGETS[tgt]; driver.delete_all_cookies()
            if tgt == "Cracked": driver.get(config["url"]); time.sleep(3)
            driver.get(config["url"] + "404"); inyectar_cookies(driver, tgt); driver.get(config["url"])
            update_monitor(driver, f"👀 Viewing {tgt}...", tgt); time.sleep(5); return True
        elif act == "solve_2fa":
            try:
                inp = driver.find_element(By.CSS_SELECTOR, TARGETS["Cracked"]["selectors"]["2fa_input"])
                inp.clear(); inp.send_keys(cmd["code"]); inp.send_keys(Keys.RETURN)
                time.sleep(8); guardar_cookies(driver, "Cracked")
            except: pass
            return True
        elif act == "click_cloudflare":
            update_monitor(driver, "🖱️ Clicking CF...", BOT_STATE["current_target"])
            try:
                iframes = driver.find_elements(By.TAG_NAME, "iframe")
                for iframe in iframes:
                    if "cloudflare" in iframe.get_attribute("src").lower() or "turnstile" in iframe.get_attribute("src").lower():
                        driver.switch_to.frame(iframe)
                        try:
                            cb = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='checkbox'], .mark")))
                            ActionChains(driver).move_to_element(cb).click().perform()
                        except: pass
                        driver.switch_to.default_content()
                        break
                time.sleep(5)
                update_monitor(driver, "👀 Checking CF Bypass...", BOT_STATE["current_target"])
            except Exception as e:
                driver.switch_to.default_content()
                print(f"CF Error: {e}")
            return True
        elif act == "manual":
            tgt = cmd["target"]; config = TARGETS[tgt]; driver.delete_all_cookies(); driver.get(config["url"] + "404"); inyectar_cookies(driver, tgt); driver.get(config["url"])
            time.sleep(5); ejecutar_accion_foro(driver, tgt, cmd["msg"]); return True
        elif act == "refresh": driver.refresh(); return True
    return False

def run_bot_logic():
    time.sleep(5)
    notificar_telegram("🤖 <b>Bot Updated... Running V74 (Stealth Engine)</b>")
    driver = None
    current_env = None
    
    while True:
        try:
            mensaje = next(mensajes_rotativos); start_cycle_time = time.time()
            hacer_bump = (time.time() >= BOT_STATE["next_bump"] and BOT_STATE["next_bump"] > 0)
            if BOT_STATE["next_bump"] == 0: hacer_bump = True
            
            for target_name in ["Patched", "Voided", "Cracked"]:
                
                while BOT_STATE["cmd_queue"]:
                    cmd = BOT_STATE["cmd_queue"][0]
                    tgt = cmd.get("target") or BOT_STATE["current_target"] or "Patched"
                    driver, current_env = get_driver(tgt, driver, current_env)
                    procesar_comandos(driver)
                
                driver, current_env = get_driver(target_name, driver, current_env)
                
                config = TARGETS[target_name]
                update_monitor(driver, "🌍 Loading...", target_name)
                driver.delete_all_cookies()
                if target_name == "Cracked": driver.get(config["url"]); time.sleep(5)
                driver.get(config["url"] + "404_c"); inyectar_cookies(driver, target_name); driver.get(config["url"])
                time.sleep(5)
                
                if "Just a moment..." in driver.page_source or "cf-turnstile" in driver.page_source or "Verify you are human" in driver.page_source:
                    start_hold = time.time()
                    while time.time() - start_hold < 60:
                        update_monitor(driver, "🛡️ CF DETECTED - USE PANEL BUTTON", target_name)
                        while BOT_STATE["cmd_queue"]:
                            cmd = BOT_STATE["cmd_queue"][0]
                            tgt = cmd.get("target") or BOT_STATE["current_target"] or "Patched"
                            driver, current_env = get_driver(tgt, driver, current_env)
                            procesar_comandos(driver)
                        time.sleep(2)
                    time.sleep(5)
                
                if target_name == "Cracked" and "Two-Factor Authentication" in driver.page_source:
                    start_hold = time.time()
                    while time.time() - start_hold < 600:
                        update_monitor(driver, "🔐 2FA WAITING...", target_name)
                        while BOT_STATE["cmd_queue"]:
                            cmd = BOT_STATE["cmd_queue"][0]
                            tgt = cmd.get("target") or BOT_STATE["current_target"] or "Patched"
                            driver, current_env = get_driver(tgt, driver, current_env)
                            procesar_comandos(driver)
                        time.sleep(2)
                
                if config["login_check"] in driver.page_source:
                    guardar_cookies(driver, target_name)
                    exito, log = ejecutar_accion_foro(driver, target_name, mensaje)
                    if exito: 
                        notificar_telegram(f"✅ <b>{target_name}</b>: Sent.\n<code>{log}</code>")
                    else: 
                        update_monitor(driver, f"❌ {log}", target_name)
                        notificar_telegram(f"❌ <b>{target_name}</b>: Failed.\n<code>{log}</code>")
                    if hacer_bump: procesar_bumps(driver, target_name); driver.get(config["url"]); time.sleep(3)
                else: 
                    update_monitor(driver, "⚠️ LOGIN FAIL", target_name)
                    notificar_telegram(f"⚠️ <b>{target_name}</b>: Login Failed (Check Panel).")
            
            if hacer_bump: BOT_STATE["next_bump"] = time.time() + BUMP_INTERVAL
            elapsed = time.time() - start_cycle_time
            actual_sleep = (TARGET_CYCLE_MINUTES * 60) - elapsed
            if actual_sleep < 10: actual_sleep = 10
            BOT_STATE["next_cycle_time"] = time.time() + actual_sleep
            update_monitor(driver, f"💤 Sleep {actual_sleep/60:.1f}m", "System")
            
            st = time.time()
            while time.time() - st < actual_sleep:
                while BOT_STATE["cmd_queue"]:
                    cmd = BOT_STATE["cmd_queue"][0]
                    tgt = cmd.get("target") or BOT_STATE["current_target"] or "Patched"
                    driver, current_env = get_driver(tgt, driver, current_env)
                    procesar_comandos(driver)
                time.sleep(10)
        except Exception as e:
            update_monitor(driver, f"🔥 Error: {e}", "System")
            if driver: driver.quit(); driver = None; current_env = None
            time.sleep(30)

if __name__ == '__main__': 
    threading.Thread(target=run_bot_logic, daemon=True).start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
