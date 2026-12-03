import time
import random
import datetime
import threading
import os
import sys
import json
import subprocess
import platform
import requests
import gc
from flask import Flask, request, render_template_string, redirect, url_for
from itertools import cycle

enablePatched = True
enableCracked = True

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

TELEGRAM_BOT_TOKEN = "8767532527:AAEcx5b8OaspRKPZYD7Q0O3QG7YgO96oosU"
TELEGRAM_CHAT_ID = "6832426042"
USE_TELEGRAM = True

TARGET_CYCLE_MINUTES = 31
BUMP_INTERVAL = 86400

WATCHDOG_TIMEOUT_SECONDS = 180
WATCHDOG_CHECK_INTERVAL = 30

BUMP_STATE_FILE = "/tmp/bump_state.json"

LISTA_MENSAJES = [
    "🔥🚀 STOP WASTING TIME! ➤ Get 170+ Auto-Updating Configs for OpenBullet & SilverBullet | $50 USD LIFETIME ACCESS ➤ See what's included & get started TODAY! https://t.me/myConfigCloud2",
    "⚡ WANT TO LEARN CRACKING AND MAKE MONEY? ➤ Get the Complete E-Book + Config Cloud Access | 170+ Auto-Updated Configs & Practical Knowledge ➤ ASK FOR DETAILS! https://t.me/myConfigCloud2",
    "🤖 GOT AN IDEA FOR A TELEGRAM BOT? ➤ I'll Turn It Into Reality! Custom Shops, Automation, Auto-Reply, Management & More | High-Quality Python Development from Scratch ➤ https://t.me/whois_tyler",
    "🔥 50% OFF — DON'T MISS THIS! ➤ The Complete Cracking Guide | Learn Web & App Config Development, Understand How It Works & Build Your Own Projects ➤ https://t.me/whois_tyler"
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
    "Cracked": [
        "https://cracked.st/mod.php?tid=2187575&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=2185350&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=2111907&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=1821909&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=1952059&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=2012279&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=2022263&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=1693270&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=2019478&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=2017278&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=1946493&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=1969062&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=1996007&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=1800467&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=1800482&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd",
        "https://cracked.st/mod.php?tid=2020108&action=bump_thread&my_post_key=222e41810bbc750c218b317ed4cb03fd"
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
    {"name": "mybb[lastvisit]", "value": "1794112352", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "mybb[lastactive]", "value": "1794217331", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "sid", "value": "f8e6788376a47229c35b9f02f9e278e5", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "loginattempts", "value": "1", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "my2fa_token", "value": "GFL8vc5AlpaIrf19ikqbVbYtMIT65a9j", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "mybbuser", "value": "99d79bd994ebac344a8e2badb24f869e62fa66ecedda6a9337c905702f68212518b13da1b4daa05a2847f5321fc2ec9e9ed273bed3caac9644c884983f5d85032f8bfe9b55e2f69cdb2825bd6d33de776b79c005128f6c66", "domain": ".patched.to", "path": "/", "secure": True, "sameSite": "Lax"}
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
    {"name": "mybb[lastactive]", "value": "1792261762", "domain": ".cracked.st", "path": "/", "secure": True},
    {"name": "sid", "value": "94f6aed2fc8a26dd1be84f408bb53776", "domain": ".cracked.st", "path": "/", "secure": True},
    {"name": "loginattempts", "value": "1", "domain": ".cracked.st", "path": "/", "secure": True},
    {"name": "__ddg1_", "value": "XiVswnm2N5f60ofC0SRP", "domain": ".cracked.st", "path": "/", "secure": False},
    {"name": "mybb[threadread]", "value": "a%3A2%3A%7Bi%3A2111907%3Bi%3A1794216994%3Bi%3A2185350%3Bi%3A1794217581%3B%7D", "domain": ".cracked.st", "path": "/", "secure": True},
    {"name": "mybb[forumread]", "value": "a%3A1%3A%7Bi%3A54%3Bi%3A1794217581%3B%7D", "domain": ".cracked.st", "path": "/", "secure": True},
    {"name": "__ddg10_", "value": "1794217582", "domain": ".cracked.st", "path": "/", "secure": False},
    {"name": "__ddg8_", "value": "oDKatper6MwuHVke", "domain": ".cracked.st", "path": "/", "secure": False},
    {"name": "__ddg9_", "value": "191.85.196.107", "domain": ".cracked.st", "path": "/", "secure": False},
    {"name": "mybb[announcements]", "value": "0", "domain": ".cracked.st", "path": "/", "secure": True},
    {"name": "mybb[lastvisit]", "value": "1792261689", "domain": ".cracked.st", "path": "/", "secure": True},
    {"name": "mybbuser", "value": "1141637_eaHVLfkB2f7OBQSkeIlpQIMkRlzELo9yKhrqYygnaZxTKlkPGW", "domain": ".cracked.st", "path": "/", "secure": True, "sameSite": "Lax"}
    ]
    }
}

BOT_STATE = {
    "status": "Initializing Engine...",
    "current_target": "None",
    "cookies_frescas": { "Patched": [], "Cracked": [] },
    "cmd_queue": [],
    "waking_up": False,
    "next_bump": 0,
    "necesita_2fa": False,
    "start_time": time.time(),
    "next_cycle_time": 0,
    "screenshot_base64": None,
    "last_heartbeat": time.time(),
    "bump_progress": {"Patched": 0, "Cracked": 0},
    "bumps_per_cycle": 4
}

app = Flask(__name__)

HTML_PANEL = """
<!DOCTYPE html>
<html>
<head>
    <title>Bot V82 - Anti-OOM Engine</title>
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
    <div class="bump-status">
        💓 HEARTBEAT: <span class="highlight">{{ heartbeat_ago }}s</span> | UPTIME: <span class="highlight">{{ uptime }}</span> | BUMPS: P{{ bp_p }}/{{ total_p }} C{{ bp_c }}/{{ total_c }}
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
            <form action="/restart" method="post" style="margin-top:5px;"><button type="submit" style="background:#a00">💀 KILL & RESTART</button></form>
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
    heartbeat_ago = int(time.time() - BOT_STATE.get("last_heartbeat", time.time()))
    bp = BOT_STATE.get("bump_progress", {"Patched": 0, "Cracked": 0})
    return render_template_string(
        HTML_PANEL,
        status=BOT_STATE["status"],
        target=BOT_STATE["current_target"],
        screenshot=BOT_STATE["screenshot_base64"],
        bump_time=bump_str,
        next_cycle=cycle_str,
        uptime=uptime,
        heartbeat_ago=heartbeat_ago,
        bp_p=bp.get("Patched", 0),
        bp_c=bp.get("Cracked", 0),
        total_p=len(BUMP_LISTS["Patched"]),
        total_c=len(BUMP_LISTS["Cracked"]),
    )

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

@app.route('/restart', methods=['POST'])
def restart():
    BOT_STATE["status"] = "💀 KILL & RESTART solicitado..."
    matar_procesos_chrome()
    BOT_STATE["last_heartbeat"] = 0
    return redirect(url_for('panel'))

def remove_emojis_linux(text): return "".join(c for c in text if ord(c) < 65536)

def notificar_telegram(msg):
    if not USE_TELEGRAM:
        return
    try:
        requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage", data={"chat_id": TELEGRAM_CHAT_ID, "text": msg, "parse_mode": "HTML"}, timeout=10)
    except Exception:
        pass

def load_bump_state():
    try:
        with open(BUMP_STATE_FILE, 'r') as f:
            return json.load(f)
    except Exception:
        return {"Patched": 0, "Cracked": 0}

def save_bump_state():
    try:
        with open(BUMP_STATE_FILE, 'w') as f:
            json.dump(BOT_STATE["bump_progress"], f)
    except Exception:
        pass

def update_monitor(driver, status, target=None):
    BOT_STATE["status"] = status
    BOT_STATE["last_heartbeat"] = time.time()
    if target: BOT_STATE["current_target"] = target
    if driver:
        try: BOT_STATE["screenshot_base64"] = driver.get_screenshot_as_base64()
        except: pass

def inyectar_cookies(driver, target_name):
    cookies = BOT_STATE["cookies_frescas"][target_name] or TARGETS[target_name]["cookies"]
    for c in cookies:
        try:
            domain = c.get('domain', f".{target_name.lower()}.to" if target_name != "Cracked" else ".cracked.st")
            cookie = {'name': c['name'], 'value': c['value'], 'domain': domain, 'path': '/', 'secure': c.get('secure', True)}
            if 'expiry' in c: cookie['expiry'] = int(c['expiry'])
            driver.add_cookie(cookie)
        except: pass

def guardar_cookies(driver, target_name):
    c = driver.get_cookies()
    if c: BOT_STATE["cookies_frescas"][target_name] = c

def matar_procesos_chrome():
    try:
        if platform.system() == "Windows":
            subprocess.run(["taskkill", "/F", "/IM", "chrome.exe", "/T"], capture_output=True, shell=True)
            subprocess.run(["taskkill", "/F", "/IM", "chromedriver.exe", "/T"], capture_output=True, shell=True)
        else:
            subprocess.run(["pkill", "-9", "-f", "chrome"], capture_output=True)
            subprocess.run(["pkill", "-9", "-f", "chromedriver"], capture_output=True)
            subprocess.run(["pkill", "-9", "-f", "chromium"], capture_output=True)
        time.sleep(2)
    except: pass

def init_driver(target_name="Direct"):
    matar_procesos_chrome()
    options = uc.ChromeOptions()

    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=800,600")
    options.add_argument("--blink-settings=imagesEnabled=false")
    options.add_argument("--js-flags=--max-old-space-size=128")

    options.add_argument("--disable-extensions")
    options.add_argument("--disable-software-rasterizer")
    options.add_argument("--disable-features=Translate,BackForwardCache,AcceptCHFrame,MediaRouter,OptimizationHints")
    options.add_argument("--disable-default-apps")
    options.add_argument("--mute-audio")
    options.add_argument("--disable-infobars")
    options.add_argument("--disable-background-networking")
    options.add_argument("--disable-breakpad")
    options.add_argument("--disable-client-side-phishing-detection")
    options.add_argument("--disable-component-update")
    options.add_argument("--disable-hang-monitor")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-prompt-on-repost")
    options.add_argument("--disable-sync")
    options.add_argument("--metrics-recording-only")
    options.add_argument("--no-first-run")
    options.add_argument("--safebrowsing-disable-auto-update")

    options.add_argument("--disable-renderer-backgrounding")
    options.add_argument("--disable-backgrounding-occluded-windows")
    options.add_argument("--disable-ipc-flooding-protection")

    options.page_load_strategy = 'eager'

    if platform.system() != "Windows":
        options.add_argument("--headless=new")
        options.binary_location = "/usr/bin/chromium"
        driver = uc.Chrome(options=options, driver_executable_path="/usr/bin/chromedriver")
    else:
        driver = uc.Chrome(options=options)

    driver.set_page_load_timeout(30)
    driver.set_script_timeout(15)

    return driver

def get_driver(target_name, current_driver, current_env):
    if current_driver is None:
        current_driver = init_driver(target_name)
        current_env = "Direct"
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
            elif target_name == "Cracked":
                WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, config["selectors"]["btn_marketplace"]))).click()
        except Exception as e:
            raise Exception(f"Market click error: {str(e)}")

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
            if not res: raise Exception("CRITICO: Intento de escritura evitado por candado JS.")

        elif target_name == "Cracked":
            try:
                inp = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, config["selectors"]["input_box"])))
                inp.click()
                inp.clear()
                for char in msg_clean:
                    inp.send_keys(char)
                    time.sleep(0.01)
                time.sleep(0.5)
                inp.send_keys(Keys.RETURN)
            except Exception as e:
                raise Exception(f"Input error: {str(e)}")

        time.sleep(3)
        return True, "Payload delivered"
    except Exception as e:
        return False, str(e)

def procesar_bumps(driver, target_name):
    """Bumpea solo un lote por ciclo para no reventar la RAM."""
    if target_name not in BUMP_LISTS:
        return
    links = BUMP_LISTS[target_name]
    total = len(links)
    per_cycle = BOT_STATE.get("bumps_per_cycle", 4)
    progress = BOT_STATE.get("bump_progress", {"Patched": 0, "Cracked": 0})
    start = progress.get(target_name, 0)
    if start >= total:
        start = 0
    end = min(start + per_cycle, total)
    batch = links[start:end]

    print(f"🔄 {target_name}: Bumping {start+1}-{end}/{total}...")
    notificar_telegram(f"🔄 <b>{target_name}:</b> Bumping {start+1}-{end}/{total}")

    for i, link in enumerate(batch):
        try:
            update_monitor(driver, f"🔄 {start+i+1}/{total}", target_name)
            driver.get(link)
            time.sleep(4)
        except Exception as e:
            print(f"Skip bump: {e}")

    BOT_STATE["bump_progress"][target_name] = end if end < total else 0
    save_bump_state()

    if end >= total:
        print(f"✅ {target_name}: All {total} bumps done.")
        notificar_telegram(f"✅ <b>{target_name}:</b> All {total} bumps done.")
    else:
        print(f"✅ {target_name}: Lote {start+1}-{end} OK. Restan {total-end}.")
        notificar_telegram(f"✅ <b>{target_name}:</b> Lote {start+1}-{end} OK. Restan {total-end}.")

def procesar_comandos(driver):
    if BOT_STATE["cmd_queue"]:
        cmd = BOT_STATE["cmd_queue"].pop(0); act = cmd["action"]
        if act == "peek":
            tgt = cmd["target"]; config = TARGETS[tgt]
            try: driver.delete_all_cookies()
            except: pass
            if tgt == "Cracked":
                try: driver.get(config["url"])
                except: pass
                time.sleep(3)
            try: driver.get(config["url"] + "404")
            except: pass
            inyectar_cookies(driver, tgt)
            try: driver.get(config["url"])
            except: pass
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
            except Exception:
                driver.switch_to.default_content()
            return True
        elif act == "manual":
            tgt = cmd["target"]; config = TARGETS[tgt]
            try: driver.delete_all_cookies()
            except: pass
            try: driver.get(config["url"] + "404")
            except: pass
            inyectar_cookies(driver, tgt)
            try: driver.get(config["url"])
            except: pass
            time.sleep(5); ejecutar_accion_foro(driver, tgt, cmd["msg"]); return True
        elif act == "refresh":
            try: driver.refresh()
            except: pass
            return True
    return False

def watchdog_thread():
    """Monitorea el heartbeat del bot. Si se cuelga, mata Chrome."""
    time.sleep(60)
    while True:
        try:
            time.sleep(WATCHDOG_CHECK_INTERVAL)
            now = time.time()
            last = BOT_STATE.get("last_heartbeat", now)
            elapsed = now - last
            if elapsed > WATCHDOG_TIMEOUT_SECONDS:
                print(f"🚨 WATCHDOG: Sin heartbeat hace {int(elapsed)}s. Matando Chrome...")
                notificar_telegram(f"🚨 <b>WATCHDOG</b>: Bot colgado {int(elapsed)}s. Matando Chrome.")
                BOT_STATE["status"] = f"🚨 WATCHDOG: Matando Chrome colgado ({int(elapsed)}s)"
                BOT_STATE["last_heartbeat"] = now
                matar_procesos_chrome()
        except Exception as e:
            print(f"Watchdog error: {e}")
            time.sleep(30)

def run_bot_logic():
    time.sleep(5)
    print("🤖 Bot Updated... Running V82 (Anti-OOM Engine)")
    notificar_telegram("🤖 <b>Bot Updated... Running V82 (Anti-OOM Engine)</b>")

    # Recuperar progreso de bumps persistido
    BOT_STATE["bump_progress"] = load_bump_state()
    print(f"📊 Bump progress recuperado: {BOT_STATE['bump_progress']}")

    driver = None
    current_env = None

    while True:
        try:
            mensaje = next(mensajes_rotativos); start_cycle_time = time.time()
            BOT_STATE["last_heartbeat"] = time.time()

            hacer_bump = (time.time() >= BOT_STATE["next_bump"] and BOT_STATE["next_bump"] > 0)
            if BOT_STATE["next_bump"] == 0: hacer_bump = True

            targets_activos = []
            if enablePatched: targets_activos.append("Patched")
            if enableCracked: targets_activos.append("Cracked")

            for target_name in targets_activos:
                print(f"▶️ Procesando {target_name}...")

                while BOT_STATE["cmd_queue"]:
                    cmd = BOT_STATE["cmd_queue"][0]
                    tgt = cmd.get("target") or BOT_STATE["current_target"] or "Cracked"
                    driver, current_env = get_driver(tgt, driver, current_env)
                    procesar_comandos(driver)

                driver, current_env = get_driver(target_name, driver, current_env)
                config = TARGETS[target_name]
                update_monitor(driver, "🌍 Loading...", target_name)

                try: driver.delete_all_cookies()
                except: pass

                if target_name == "Cracked":
                    try: driver.get(config["url"])
                    except: pass
                    time.sleep(5)

                BOT_STATE["last_heartbeat"] = time.time()

                try: driver.get(config["url"] + "404_c")
                except: pass

                BOT_STATE["last_heartbeat"] = time.time()

                inyectar_cookies(driver, target_name)

                try: driver.get(config["url"])
                except: pass

                time.sleep(5)
                BOT_STATE["last_heartbeat"] = time.time()

                if "Just a moment..." in driver.page_source or "cf-turnstile" in driver.page_source or "Verify you are human" in driver.page_source:
                    start_hold = time.time()
                    while time.time() - start_hold < 60:
                        update_monitor(driver, "🛡️ CF DETECTED - USE PANEL BUTTON", target_name)
                        while BOT_STATE["cmd_queue"]:
                            cmd = BOT_STATE["cmd_queue"][0]
                            tgt = cmd.get("target") or BOT_STATE["current_target"] or "Cracked"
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
                            tgt = cmd.get("target") or BOT_STATE["current_target"] or "Cracked"
                            driver, current_env = get_driver(tgt, driver, current_env)
                            procesar_comandos(driver)
                        time.sleep(2)

                if config["login_check"] in driver.page_source:
                    guardar_cookies(driver, target_name)
                    exito, log = ejecutar_accion_foro(driver, target_name, mensaje)

                    if exito:
                        print(f"✅ {target_name}: Sent. {log}")
                        notificar_telegram(f"✅ <b>{target_name}</b>: Sent.\n<code>{log}</code>")

                        if hacer_bump:
                            procesar_bumps(driver, target_name)
                            BOT_STATE["last_heartbeat"] = time.time()
                            try: driver.get(config["url"])
                            except: pass
                            BOT_STATE["last_heartbeat"] = time.time()
                            time.sleep(3)
                    else:
                        update_monitor(driver, f"❌ {log}", target_name)
                        print(f"❌ {target_name}: Failed. {log}")
                        notificar_telegram(f"❌ <b>{target_name}</b>: Failed.\n<code>{log}</code>")

                        if "HTTPConnectionPool" in log or "timeout" in log.lower() or "not found" in log.lower():
                            if driver:
                                try: driver.quit()
                                except: pass
                                driver = None
                                current_env = None
                else:
                    update_monitor(driver, "⚠️ LOGIN FAIL", target_name)
                    print(f"⚠️ {target_name}: Login Failed (Check Panel).")
                    notificar_telegram(f"⚠️ <b>{target_name}</b>: Login Failed (Check Panel).")

                # 🔥 CLAVE ANTI-OOM: liberar TODO entre Patched y Cracked
                if driver:
                    try: driver.quit()
                    except: pass
                    driver = None
                    current_env = None
                matar_procesos_chrome()
                gc.collect()
                print(f"♻️ RAM liberada tras {target_name}.")
                time.sleep(2)

            if hacer_bump: BOT_STATE["next_bump"] = time.time() + BUMP_INTERVAL
            elapsed = time.time() - start_cycle_time
            actual_sleep = (TARGET_CYCLE_MINUTES * 60) - elapsed
            if actual_sleep < 10: actual_sleep = 10
            BOT_STATE["next_cycle_time"] = time.time() + actual_sleep
            update_monitor(driver, f"💤 Sleep {actual_sleep/60:.1f}m", "System")

            st = time.time()
            while time.time() - st < actual_sleep:
                BOT_STATE["last_heartbeat"] = time.time()
                while BOT_STATE["cmd_queue"]:
                    cmd = BOT_STATE["cmd_queue"][0]
                    tgt = cmd.get("target") or BOT_STATE["current_target"] or "Cracked"
                    driver, current_env = get_driver(tgt, driver, current_env)
                    procesar_comandos(driver)
                time.sleep(10)

            # Aseguramos limpieza final del driver tras el sleep
            if driver:
                try: driver.quit()
                except: pass
                driver = None
                current_env = None
            matar_procesos_chrome()
            gc.collect()

        except Exception as e:
            BOT_STATE["status"] = f"🔥 Error: {str(e)}"
            BOT_STATE["last_heartbeat"] = time.time()
            if driver:
                try: driver.quit()
                except: pass
                driver = None
                current_env = None
            matar_procesos_chrome()
            gc.collect()
            time.sleep(30)

if __name__ == '__main__':
    # En Render: gunicorn app:app --workers 1 --threads 4 --timeout 1200
    threading.Thread(target=watchdog_thread, daemon=True).start()
    threading.Thread(target=run_bot_logic, daemon=True).start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, threaded=True)
