import time
import datetime
import threading
import os
import subprocess
import platform
import gc
import faulthandler
import traceback
import requests
import psutil
from flask import Flask, request, render_template_string, redirect, url_for
from itertools import cycle

faulthandler.enable()

enablePatched = True
enableCracked = False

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
    "status": "Initializing...",
    "current_target": "None",
    "cookies_frescas": {"Patched": [], "Cracked": []},
    "cmd_queue": [],
    "next_bump": 0,
    "start_time": time.time(),
    "next_cycle_time": 0,
    "last_heartbeat": time.time(),
    "screenshot_base64": None,     # solo se llena al pulsar PEEK
    "page_source_dump": None,      # solo se llena al pulsar HTML
    "page_source_url": None
}

app = Flask(__name__)

HTML_PANEL = """
<!DOCTYPE html>
<html>
<head>
    <title>Bot V85 — Debug</title>
    <style>
        body { font-family: monospace; background: #000; color: #0f0; padding: 10px; }
        .box { border: 1px solid #444; padding: 10px; background: #111; margin-bottom: 10px; }
        button { width: 100%; padding: 8px; background: #004400; color: #fff; border: 1px solid #0f0; cursor: pointer; font-weight: bold; margin-top: 5px; }
        button:hover { background: #007700; }
        .highlight { color: cyan; font-weight: bold; }
        input, select { width: 100%; padding: 6px; margin: 3px 0; box-sizing: border-box; }
        .row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
        .monitor { border: 2px solid #0f0; padding: 5px; margin-bottom: 10px; text-align: center; }
        .monitor img { max-width: 100%; height: 300px; object-fit: contain; }
        pre { background: #000; color: #0f0; padding: 10px; max-height: 300px; overflow: auto; border: 1px solid #333; font-size: 11px; white-space: pre-wrap; }
    </style>
</head>
<body>
    <div class="box">
        💓 <span class="highlight">{{ heartbeat }}s</span> | ⏱️ <span class="highlight">{{ uptime }}</span>
        <br>⏰ CYCLE: <span class="highlight">{{ next_cycle }}</span> | BUMP: <span class="highlight">{{ bump_time }}</span>
    </div>
    <div class="box">
        🎯 TARGET: <span class="highlight">{{ target }}</span>
        <br>📝 STATUS: {{ status }}
        <br>💾 RAM: <span class="highlight">{{ ram }} MB</span>
    </div>

    <div class="row">
        <div class="box">
            <h3>👁️ PEEK</h3>
            <form action="/peek/Cracked" method="post"><button style="background:#004">📷 CRACKED</button></form>
            <form action="/peek/Patched" method="post"><button style="background:#004">📷 PATCHED</button></form>
        </div>
        <div class="box">
            <h3>📄 HTML</h3>
            <form action="/dump/Cracked" method="post"><button style="background:#440">HTML CRACKED</button></form>
            <form action="/dump/Patched" method="post"><button style="background:#440">HTML PATCHED</button></form>
        </div>
    </div>

    {% if screenshot %}
    <div class="monitor">
        <h3>📷 SCREENSHOT</h3>
        <img src="data:image/png;base64,{{ screenshot }}" />
    </div>
    {% endif %}

    {% if page_source %}
    <div class="box">
        <h3>📄 PAGE SOURCE ({{ page_source_url }})</h3>
        <pre>{{ page_source }}</pre>
    </div>
    {% endif %}

    <div class="row">
        <div class="box">
            <h3>🔐 2FA</h3>
            <form action="/solve_2fa" method="post">
                <input type="text" name="code" placeholder="Code...">
                <button type="submit">🔓 SEND</button>
            </form>
        </div>
        <div class="box">
            <h3>⚡ SYSTEM</h3>
            <form action="/cmd" method="post">
                <input type="hidden" name="action" value="click_cloudflare">
                <button type="submit" style="background:#800">🖱️ CF CLICK</button>
            </form>
            <form action="/restart" method="post">
                <button type="submit" style="background:#a00">💀 KILL & RESTART</button>
            </form>
        </div>
    </div>
    <div class="box">
        <h3>📝 MANUAL SEND</h3>
        <form action="/manual" method="post">
            <select name="target">
                <option value="Patched">Patched</option>
                <option value="Cracked">Cracked</option>
            </select>
            <input type="text" name="msg" placeholder="Message...">
            <button type="submit">🚀 SEND</button>
        </form>
    </div>
</body>
</html>
"""

@app.route('/')
def panel():
    bump_str = datetime.datetime.fromtimestamp(BOT_STATE["next_bump"]).strftime("%H:%M:%S") if BOT_STATE["next_bump"] > 0 else "Pending"
    cycle_str = datetime.datetime.fromtimestamp(BOT_STATE["next_cycle_time"]).strftime("%H:%M:%S") if BOT_STATE["next_cycle_time"] > 0 else "Working"
    uptime = str(datetime.timedelta(seconds=int(time.time() - BOT_STATE["start_time"])))
    heartbeat = int(time.time() - BOT_STATE.get("last_heartbeat", time.time()))
    try:
        ram = round(psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024, 1)
    except:
        ram = "?"
    return render_template_string(
        HTML_PANEL,
        status=BOT_STATE["status"],
        target=BOT_STATE["current_target"],
        bump_time=bump_str,
        next_cycle=cycle_str,
        uptime=uptime,
        heartbeat=heartbeat,
        ram=ram,
        screenshot=BOT_STATE.get("screenshot_base64"),
        page_source=BOT_STATE.get("page_source_dump"),
        page_source_url=BOT_STATE.get("page_source_url"),
    )

@app.route('/cmd', methods=['POST'])
def command():
    BOT_STATE["cmd_queue"].append({"action": request.form.get('action')})
    return redirect(url_for('panel'))

@app.route('/peek/<target>', methods=['POST'])
def peek(target):
    BOT_STATE["cmd_queue"].insert(0, {"action": "peek", "target": target})
    return redirect(url_for('panel'))

@app.route('/dump/<target>', methods=['POST'])
def dump(target):
    BOT_STATE["cmd_queue"].insert(0, {"action": "dump", "target": target})
    return redirect(url_for('panel'))

@app.route('/manual', methods=['POST'])
def manual():
    BOT_STATE["cmd_queue"].append({"action": "manual", "target": request.form.get('target'), "msg": request.form.get('msg')})
    return redirect(url_for('panel'))

@app.route('/solve_2fa', methods=['POST'])
def solve_2fa():
    BOT_STATE["cmd_queue"].append({"action": "solve_2fa", "code": request.form.get('code')})
    return redirect(url_for('panel'))

@app.route('/restart', methods=['POST'])
def restart():
    BOT_STATE["status"] = "💀 KILL & RESTART..."
    matar_procesos_chrome()
    BOT_STATE["last_heartbeat"] = 0
    return redirect(url_for('panel'))

def remove_emojis_linux(text):
    return "".join(c for c in text if ord(c) < 65536)

def notificar_telegram(msg):
    if not USE_TELEGRAM:
        return
    try:
        requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
                      data={"chat_id": TELEGRAM_CHAT_ID, "text": msg, "parse_mode": "HTML"}, timeout=10)
    except:
        pass

def update_monitor(driver, status, target=None, force_screenshot=False, dump_html=False):
    BOT_STATE["status"] = status
    BOT_STATE["last_heartbeat"] = time.time()
    if target:
        BOT_STATE["current_target"] = target
    if driver and force_screenshot:
        try:
            BOT_STATE["screenshot_base64"] = driver.get_screenshot_as_base64()
        except Exception as e:
            BOT_STATE["screenshot_base64"] = None
            print(f"Screenshot fail: {e}", flush=True)
    if driver and dump_html:
        try:
            html = driver.page_source
            BOT_STATE["page_source_dump"] = html[:8000]
            BOT_STATE["page_source_url"] = driver.current_url
        except Exception as e:
            BOT_STATE["page_source_dump"] = f"ERROR: {e}"
            BOT_STATE["page_source_url"] = "?"

def log_ram(tag=""):
    try:
        mb = round(psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024, 1)
        print(f"💾 RAM {tag}: {mb} MB", flush=True)
        return mb
    except:
        return 0

def inyectar_cookies(driver, target_name):
    cookies = BOT_STATE["cookies_frescas"][target_name] or TARGETS[target_name]["cookies"]
    for c in cookies:
        try:
            domain = c.get('domain', f".{target_name.lower()}.to" if target_name != "Cracked" else ".cracked.st")
            cookie = {'name': c['name'], 'value': c['value'], 'domain': domain, 'path': '/', 'secure': c.get('secure', True)}
            if 'expiry' in c:
                cookie['expiry'] = int(c['expiry'])
            driver.add_cookie(cookie)
        except:
            pass

def guardar_cookies(driver, target_name):
    try:
        c = driver.get_cookies()
        if c:
            BOT_STATE["cookies_frescas"][target_name] = c
    except:
        pass

def matar_procesos_chrome():
    try:
        if platform.system() == "Windows":
            subprocess.run(["taskkill", "/F", "/IM", "chrome.exe", "/T"], capture_output=True, shell=True)
            subprocess.run(["taskkill", "/F", "/IM", "chromedriver.exe", "/T"], capture_output=True, shell=True)
        else:
            subprocess.run(["pkill", "-9", "-f", "chrome"], capture_output=True)
            subprocess.run(["pkill", "-9", "-f", "chromedriver"], capture_output=True)
            subprocess.run(["pkill", "-9", "-f", "chromium"], capture_output=True)
        time.sleep(1)
    except:
        pass

def init_driver():
    matar_procesos_chrome()
    options = uc.ChromeOptions()

    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=800,600")
    options.add_argument("--blink-settings=imagesEnabled=false")
    options.add_argument("--js-flags=--max-old-space-size=96")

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

    options.add_argument("--renderer-process-limit=2")
    options.add_argument("--aggressive-cache-discard")
    options.add_argument("--disable-application-cache")
    options.add_argument("--disk-cache-size=1")
    options.add_argument("--media-cache-size=1")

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

def get_driver(current_driver):
    if current_driver is None:
        current_driver = init_driver()
    return current_driver

def ejecutar_accion_foro(driver, target_name, mensaje):
    """LÓGICA DE ENVÍO — SIN CAMBIOS."""
    config = TARGETS[target_name]
    msg_clean = remove_emojis_linux(mensaje)

    try:
        update_monitor(driver, "🖱️ Marketplace...", target_name)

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
                    raise Exception("Marketplace button not found")
                time.sleep(2)
                is_active = driver.execute_script("""
                    var b = document.querySelector('ul.chat-channels button.active');
                    return !!(b && b.textContent.indexOf('Marketplace') !== -1);
                """)
                if is_active:
                    market_active = True
                    break
            if not market_active:
                raise Exception("Marketplace not activated")

        elif target_name == "Cracked":
            WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, config["selectors"]["btn_marketplace"]))
            ).click()

        time.sleep(3)
        update_monitor(driver, "🚀 Sending...", target_name)

        if target_name == "Patched":
            script = """
                try {
                    var b = document.querySelector('ul.chat-channels button.active');
                    if(!b || b.textContent.indexOf('Marketplace') === -1) return false;
                    var box = document.querySelector('.chat-form-input-editable');
                    if(!box) return false;
                    box.focus();
                    document.execCommand('insertText', false, arguments[0]);
                    setTimeout(function() {
                        var s = document.querySelector('.chat-form-controls-send');
                        if(s) s.click();
                    }, 500);
                    return true;
                } catch(e) { return false; }
            """
            if not driver.execute_script(script, msg_clean):
                raise Exception("JS write blocked")

        elif target_name == "Cracked":
            inp = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, config["selectors"]["input_box"]))
            )
            inp.click()
            inp.clear()
            for char in msg_clean:
                inp.send_keys(char)
                time.sleep(0.01)
            time.sleep(0.5)
            inp.send_keys(Keys.RETURN)

        time.sleep(3)
        return True, "Sent"
    except Exception as e:
        return False, str(e)

def procesar_bumps_requests(target_name):
    """Bumps SIN Selenium. Sin navegaciones."""
    if target_name not in BUMP_LISTS:
        return 0
    links = BUMP_LISTS[target_name]
    total = len(links)
    cookies = BOT_STATE["cookies_frescas"][target_name] or TARGETS[target_name]["cookies"]

    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    })
    for c in cookies:
        try:
            domain = c.get('domain', f".{target_name.lower()}.to" if target_name != "Cracked" else ".cracked.st")
            session.cookies.set(c['name'], c['value'], domain=domain, path='/')
        except:
            pass

    print(f"🔄 {target_name}: {total} bumps via HTTP...", flush=True)
    notificar_telegram(f"🔄 <b>{target_name}:</b> {total} bumps via HTTP")

    ok = 0
    for i, link in enumerate(links):
        try:
            update_monitor(None, f"🔄 HTTP {i+1}/{total}", target_name)
            r = session.get(link, timeout=15, allow_redirects=True)
            if r.status_code < 400:
                ok += 1
            time.sleep(1.5)
        except Exception as e:
            print(f"Bump {i+1} fail: {e}", flush=True)

    print(f"✅ {target_name}: {ok}/{total} bumps OK", flush=True)
    notificar_telegram(f"✅ <b>{target_name}:</b> {ok}/{total} bumps OK")
    session.close()
    return ok

def procesar_comandos(driver):
    if not BOT_STATE["cmd_queue"]:
        return
    cmd = BOT_STATE["cmd_queue"].pop(0)
    act = cmd["action"]

    if act == "peek":
        tgt = cmd["target"]
        config = TARGETS[tgt]
        try:
            driver.delete_all_cookies()
        except:
            pass
        if tgt == "Cracked":
            try:
                driver.get(config["url"])
            except:
                pass
            time.sleep(3)
        try:
            driver.get(config["url"] + "404")
        except:
            pass
        inyectar_cookies(driver, tgt)
        try:
            driver.get(config["url"])
        except:
            pass
        time.sleep(5)
        update_monitor(driver, f"👀 Peek {tgt}", tgt, force_screenshot=True, dump_html=True)

    elif act == "dump":
        tgt = cmd["target"]
        config = TARGETS[tgt]
        try:
            driver.delete_all_cookies()
        except:
            pass
        if tgt == "Cracked":
            try:
                driver.get(config["url"])
            except:
                pass
            time.sleep(3)
        try:
            driver.get(config["url"] + "404")
        except:
            pass
        inyectar_cookies(driver, tgt)
        try:
            driver.get(config["url"])
        except:
            pass
        time.sleep(5)
        update_monitor(driver, f"📄 Dump {tgt}", tgt, dump_html=True)

    elif act == "solve_2fa":
        try:
            inp = driver.find_element(By.CSS_SELECTOR, TARGETS["Cracked"]["selectors"]["2fa_input"])
            inp.clear()
            inp.send_keys(cmd["code"])
            inp.send_keys(Keys.RETURN)
            time.sleep(8)
            guardar_cookies(driver, "Cracked")
        except:
            pass

    elif act == "click_cloudflare":
        update_monitor(driver, "🖱️ CF...", BOT_STATE["current_target"])
        try:
            iframes = driver.find_elements(By.TAG_NAME, "iframe")
            for iframe in iframes:
                src = (iframe.get_attribute("src") or "").lower()
                if "cloudflare" in src or "turnstile" in src:
                    driver.switch_to.frame(iframe)
                    try:
                        cb = WebDriverWait(driver, 5).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='checkbox'], .mark"))
                        )
                        ActionChains(driver).move_to_element(cb).click().perform()
                    except:
                        pass
                    driver.switch_to.default_content()
                    break
            time.sleep(5)
        except:
            try:
                driver.switch_to.default_content()
            except:
                pass

    elif act == "manual":
        tgt = cmd["target"]
        config = TARGETS[tgt]
        try:
            driver.delete_all_cookies()
        except:
            pass
        try:
            driver.get(config["url"] + "404")
        except:
            pass
        inyectar_cookies(driver, tgt)
        try:
            driver.get(config["url"])
        except:
            pass
        time.sleep(5)
        ejecutar_accion_foro(driver, tgt, cmd["msg"])

def watchdog_thread():
    time.sleep(60)
    while True:
        try:
            time.sleep(WATCHDOG_CHECK_INTERVAL)
            now = time.time()
            elapsed = now - BOT_STATE.get("last_heartbeat", now)
            if elapsed > WATCHDOG_TIMEOUT_SECONDS:
                print(f"🚨 WATCHDOG: {int(elapsed)}s sin heartbeat. Matando Chrome.", flush=True)
                notificar_telegram(f"🚨 WATCHDOG: {int(elapsed)}s colgado. Matando Chrome.")
                BOT_STATE["status"] = f"🚨 WATCHDOG ({int(elapsed)}s)"
                BOT_STATE["last_heartbeat"] = now
                matar_procesos_chrome()
        except Exception as e:
            print(f"WD err: {e}", flush=True)
            time.sleep(30)

def run_bot_logic():
    time.sleep(3)
    print("🤖 Bot V85 — starting", flush=True)
    notificar_telegram("🤖 <b>Bot V85</b> — starting")
    log_ram("boot")

    driver = None

    while True:
        try:
            mensaje = next(mensajes_rotativos)
            start_cycle_time = time.time()
            BOT_STATE["last_heartbeat"] = time.time()

            hacer_bump = (BOT_STATE["next_bump"] == 0) or (time.time() >= BOT_STATE["next_bump"])

            targets_activos = []
            if enablePatched:
                targets_activos.append("Patched")
            if enableCracked:
                targets_activos.append("Cracked")

            for target_name in targets_activos:
                print(f"▶️ {target_name}...", flush=True)

                while BOT_STATE["cmd_queue"]:
                    driver = get_driver(driver)
                    procesar_comandos(driver)

                driver = get_driver(driver)
                config = TARGETS[target_name]
                update_monitor(driver, "🌍 Loading...", target_name)

                try:
                    driver.delete_all_cookies()
                except:
                    pass

                if target_name == "Cracked":
                    try:
                        driver.get(config["url"])
                    except:
                        pass
                    time.sleep(4)

                BOT_STATE["last_heartbeat"] = time.time()

                try:
                    driver.get(config["url"] + "404_c")
                except:
                    pass

                BOT_STATE["last_heartbeat"] = time.time()

                inyectar_cookies(driver, target_name)

                try:
                    driver.get(config["url"])
                except:
                    pass

                time.sleep(4)
                BOT_STATE["last_heartbeat"] = time.time()

                try:
                    ps = driver.page_source
                except:
                    ps = ""

                if "Just a moment..." in ps or "cf-turnstile" in ps or "Verify you are human" in ps:
                    start_hold = time.time()
                    while time.time() - start_hold < 60:
                        update_monitor(driver, "🛡️ CF detected", target_name)
                        while BOT_STATE["cmd_queue"]:
                            procesar_comandos(driver)
                        time.sleep(2)
                    time.sleep(4)

                try:
                    ps = driver.page_source
                except:
                    ps = ""

                if target_name == "Cracked" and "Two-Factor Authentication" in ps:
                    start_hold = time.time()
                    while time.time() - start_hold < 600:
                        update_monitor(driver, "🔐 2FA WAIT", target_name)
                        while BOT_STATE["cmd_queue"]:
                            procesar_comandos(driver)
                        time.sleep(2)

                if config["login_check"] in ps:
                    guardar_cookies(driver, target_name)
                    exito, log = ejecutar_accion_foro(driver, target_name, mensaje)

                    if exito:
                        print(f"✅ {target_name}: sent", flush=True)
                        notificar_telegram(f"✅ <b>{target_name}</b>: sent")
                        if hacer_bump:
                            procesar_bumps_requests(target_name)
                    else:
                        update_monitor(driver, f"❌ {log}", target_name)
                        print(f"❌ {target_name}: {log}", flush=True)
                        notificar_telegram(f"❌ <b>{target_name}</b>: {log}")
                        if "HTTPConnectionPool" in log or "timeout" in log.lower() or "not found" in log.lower():
                            try:
                                driver.quit()
                            except:
                                pass
                            driver = None
                else:
                    update_monitor(driver, "⚠️ LOGIN FAIL", target_name)
                    print(f"⚠️ {target_name}: login fail — dumping HTML", flush=True)
                    notificar_telegram(f"⚠️ <b>{target_name}</b>: login fail")
                    # Auto-dump del HTML cuando falla login, para que lo veas en el panel
                    update_monitor(driver, "⚠️ LOGIN FAIL — ver HTML", target_name, dump_html=True)

                if driver:
                    try:
                        driver.quit()
                    except:
                        pass
                    driver = None
                matar_procesos_chrome()
                gc.collect()
                print(f"♻️ Freed after {target_name}", flush=True)
                log_ram(f"after {target_name}")

            if hacer_bump:
                BOT_STATE["next_bump"] = time.time() + BUMP_INTERVAL

            elapsed = time.time() - start_cycle_time
            actual_sleep = (TARGET_CYCLE_MINUTES * 60) - elapsed
            if actual_sleep < 10:
                actual_sleep = 10
            BOT_STATE["next_cycle_time"] = time.time() + actual_sleep
            update_monitor(None, f"💤 {actual_sleep/60:.1f}m", "Sleep")
            log_ram("pre-sleep")

            st = time.time()
            while time.time() - st < actual_sleep:
                BOT_STATE["last_heartbeat"] = time.time()
                while BOT_STATE["cmd_queue"]:
                    driver = get_driver(driver)
                    procesar_comandos(driver)
                time.sleep(10)

            if driver:
                try:
                    driver.quit()
                except:
                    pass
                driver = None
            matar_procesos_chrome()
            gc.collect()

        except Exception as e:
            BOT_STATE["status"] = f"🔥 {e}"
            BOT_STATE["last_heartbeat"] = time.time()
            print(f"💥 EXCEPCIÓN EN CICLO PRINCIPAL:", flush=True)
            traceback.print_exc()
            notificar_telegram(f"💥 <b>Excepción</b>:\n<code>{e}</code>")
            if driver:
                try:
                    driver.quit()
                except:
                    pass
                driver = None
            matar_procesos_chrome()
            gc.collect()
            time.sleep(30)

if __name__ == '__main__':
    threading.Thread(target=watchdog_thread, daemon=True).start()
    threading.Thread(target=run_bot_logic, daemon=True).start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, threaded=True)
