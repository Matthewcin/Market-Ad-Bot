import time
import random
import datetime
import threading
import os
import sys
import json
import urllib.parse
import base64
from flask import Flask, request, render_template_string, redirect, url_for
from itertools import cycle

# --- LIBRERÍAS ---
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

# ==========================================
#  VARIABLES GLOBALES (Memoria del Bot)
# ==========================================
BOT_STATE = {
    "screenshot_base64": "",   
    "page_source": "",         
    "current_status": "Iniciando...",
    "captcha_solution": None,  
    "waiting_for_user": False  
}

# ==========================================
#  TUS DATOS
# ==========================================
COOKIE_SID = "2b104506353778b844157bbe32b863ce"
COOKIE_2FA = "zQ8UEy1ZpKy6c5MYHmbgu24kqk7Ri4DH"
COOKIE_USER = "63291d2394170570131a75de105a4911a7ae158af8ebd3ffde51489c92b1dd1b199ed1e5c1d71ea3bccc5df2ba9c0e752193d2d25c880b89addbc58948ec4ef9901e1aea35ea639058f01f0bf9738033a3450d7e16359d05"

TELEGRAM_BOT_TOKEN = "8512201629:AAFYKnKttqURljq28VB3yjrdpK4HwFsSf2I" 
TELEGRAM_CHAT_ID = "-5172904911" 

MIN_MINUTOS = 31
MAX_MINUTOS = 36
URL_HOME = "https://patched.to/" 

LISTA_MENSAJES = [
    "🚀 **ONLY $75 USD – LIMITED TIME ➤** Config Cloud + OpenBullet Guide (113 Pages) | Web & App Configs step-by-step from scratch 🔥 **➜** https://t.me/myConfigCloud",
    "🔥🦠 $50 USD LIFETIME! ➤ 140+ Auto-Updating Configs for Openbullet & Silverbullet ➤ Accepting Custom Requests - https://t.me/myConfigCloud",
    "⚡ **START NOW – PAY LATER ➤** Cracking E-Book + Config Cloud | **Learn Web & App configs from 0, sell your own work, get 155+ auto-updated configs** https://t.me/myConfigCloud"
]
mensajes_rotativos = cycle(LISTA_MENSAJES)

# ==========================================
#  SERVIDOR FLASK (PANEL DE CONTROL VISUAL)
# ==========================================
app = Flask(__name__)

HTML_PANEL = """
<!DOCTYPE html>
<html>
<head>
    <title>Panel Cyborg - Patched Bot</title>
    <meta http-equiv="refresh" content="10">
    <style>
        body { font-family: monospace; background: #1a1a1a; color: #0f0; padding: 20px; }
        .box { border: 1px solid #444; padding: 15px; margin-bottom: 20px; background: #222; }
        img { max-width: 100%; border: 2px solid #fff; }
        input, button { padding: 10px; font-size: 16px; }
        button { background: #0f0; color: #000; border: none; cursor: pointer; }
        .alert { color: #f00; font-weight: bold; }
    </style>
</head>
<body>
    <h1>🤖 Estado: {{ status }}</h1>
    
    <div class="box">
        <h3>👁️ Visión del Bot (Screenshot)</h3>
        {% if screenshot %}
            <img src="data:image/png;base64,{{ screenshot }}" />
        {% else %}
            <p>Esperando imagen...</p>
        {% endif %}
    </div>

    {% if waiting %}
    <div class="box" style="border-color: #f00;">
        <h3 class="alert">⚠️ EL BOT NECESITA TU AYUDA</h3>
        <form action="/solve" method="post">
            <input type="text" name="solution" placeholder="Escribe el Captcha aquí..." required>
            <button type="submit">🚀 ENVIAR SOLUCIÓN</button>
        </form>
    </div>
    {% endif %}
</body>
</html>
"""

@app.route('/')
def home():
    return redirect(url_for('panel'))

@app.route('/panel')
def panel():
    return render_template_string(HTML_PANEL, 
                                  status=BOT_STATE["current_status"],
                                  screenshot=BOT_STATE["screenshot_base64"],
                                  waiting=BOT_STATE["waiting_for_user"])

@app.route('/solve', methods=['POST'])
def solve_captcha():
    solucion = request.form.get('solution')
    if solucion:
        BOT_STATE["captcha_solution"] = solucion
        BOT_STATE["current_status"] = "Recibido: " + solucion
        return "<h1>Solución Enviada. Volviendo...</h1><script>setTimeout(function(){window.location.href='/panel'}, 2000);</script>"
    return "Error"

# ==========================================
#  LÓGICA DEL BOT
# ==========================================

def notificar_telegram(msg):
    try:
        import requests
        requests.get(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={msg}")
    except: pass

def update_debug_info(driver, status_msg):
    print(status_msg, flush=True)
    BOT_STATE["current_status"] = status_msg
    if driver:
        try:
            BOT_STATE["screenshot_base64"] = driver.get_screenshot_as_base64()
        except: pass

def generar_cookies_frescas():
    ahora = int(time.time())
    return [
        {"name": "mybb[lastvisit]", "value": str(ahora - 300), "domain": ".patched.to", "path": "/", "secure": True},
        {"name": "mybb[lastactive]", "value": str(ahora), "domain": ".patched.to", "path": "/", "secure": True},
        {"name": "sid", "value": COOKIE_SID, "domain": ".patched.to", "path": "/", "secure": True},
        {"name": "loginattempts", "value": "1", "domain": ".patched.to", "path": "/", "secure": True},
        {"name": "my2fa_token", "value": COOKIE_2FA, "domain": ".patched.to", "path": "/", "secure": True},
        {"name": "mybbuser", "value": COOKIE_USER, "domain": ".patched.to", "path": "/", "secure": True}
    ]

def iniciar_navegador_docker():
    print("🚀 Iniciando Chrome en Docker...", flush=True)
    chrome_options = Options()
    chrome_options.binary_location = "/usr/bin/chromium"
    chrome_options.add_argument("--headless") 
    chrome_options.add_argument("--no-sandbox") 
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--remote-debugging-port=9222")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    chrome_options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})
    
    service = Service("/usr/bin/chromedriver")
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

def buscar_token_en_logs(driver):
    logs = driver.get_log('performance')
    for entry in logs:
        try:
            log_json = json.loads(entry['message'])['message']
            if log_json['method'] == 'Network.requestWillBeSent':
                request_url = log_json['params']['request']['url']
                if "chat.patched.to/subscribe" in request_url and "token=" in request_url:
                    parsed = urllib.parse.urlparse(request_url)
                    return urllib.parse.parse_qs(parsed.query)['token'][0]
        except: continue
    return None

def enviar_mensaje_desde_navegador(driver, token, mensaje):
    """
    Inyecta JavaScript en el navegador para enviar el mensaje.
    Esto evita el Error 530 porque usa la misma sesión del navegador.
    """
    script_js = f"""
    var xhr = new XMLHttpRequest();
    xhr.open("POST", "https://chat2.patched.to/message/marketplace", false);
    xhr.setRequestHeader("accept", "application/json, text/plain, */*");
    xhr.setRequestHeader("authorization", "{token}");
    xhr.setRequestHeader("content-type", "application/json");
    xhr.setRequestHeader("x-api-key", "28c58f7376e44cdfb0f012039a82d13f");
    
    xhr.send(JSON.stringify({{"data": "{mensaje}"}}));
    return xhr.status + "|" + xhr.responseText;
    """
    try:
        resultado = driver.execute_script(script_js)
        status, texto = resultado.split("|", 1)
        return int(status), texto
    except Exception as e:
        return 0, str(e)

# ==========================================
#  CEREBRO DEL BOT
# ==========================================
def run_bot_logic():
    time.sleep(5)
    driver = None
    ultimo_token = None
    
    while True:
        try:
            if driver is None:
                update_debug_info(None, "Iniciando Navegador...")
                driver = iniciar_navegador_docker()
                
                driver.get("https://patched.to/404_page_does_not_exist") 
                for cookie in generar_cookies_frescas():
                    driver.add_cookie(cookie)

            update_debug_info(driver, "Cargando Home...")
            driver.get(URL_HOME)
            time.sleep(20)
            
            # --- VERIFICACIÓN DE LOGIN ---
            if "VirusNTO" in driver.page_source or "Sign Out" in driver.page_source:
                update_debug_info(driver, "✅ Login OK.")
            else:
                update_debug_info(driver, "⚠️ LOGIN FALLIDO o CAPTCHA")
                notificar_telegram("⚠️ Ayuda requerida. Ve al Panel.")
                BOT_STATE["waiting_for_user"] = True
                
                while BOT_STATE["captcha_solution"] is None:
                    time.sleep(2)
                
                solucion = BOT_STATE["captcha_solution"]
                BOT_STATE["waiting_for_user"] = False
                BOT_STATE["captcha_solution"] = None
                
                # Intentar aplicar solución (ajustar selector si es necesario)
                try:
                    driver.execute_script(f"document.querySelector('input[name*=\"captcha\"]').value = '{solucion}';")
                    driver.find_element(By.CSS_SELECTOR, "input[type='submit']").click()
                    time.sleep(10)
                except: pass

            # --- BUSCAR TOKEN ---
            nuevo_token = buscar_token_en_logs(driver)
            if nuevo_token:
                ultimo_token = nuevo_token
                update_debug_info(driver, "💎 Token capturado.")
            else:
                if not ultimo_token:
                    update_debug_info(driver, "⚠️ Sin token. Reintentando...")
                    if driver: driver.quit()
                    driver = None
                    continue

            # --- ENVIAR MENSAJE (VÍA INYECCIÓN JS) ---
            if ultimo_token:
                mensaje = next(mensajes_rotativos)
                
                # AQUÍ ESTÁ EL CAMBIO CLAVE PARA EVITAR ERROR 530
                status, resp = enviar_mensaje_desde_navegador(driver, ultimo_token, mensaje)
                
                if status in [200, 201]:
                    update_debug_info(driver, "✅ Mensaje Enviado (JS Inject).")
                    notificar_telegram("✅ Shout Enviado")
                elif status == 401:
                    update_debug_info(driver, "❌ Token 401. Reiniciando.")
                    ultimo_token = None
                    if driver: driver.quit()
                    driver = None
                    continue
                else:
                     update_debug_info(driver, f"⚠️ Error JS: {status}")

            update_debug_info(driver, "💤 Hibernando...")
            # NO CERRAMOS EL DRIVER PARA MANTENER LA SESIÓN ACTIVA Y EVITAR 530
            # Solo dormimos
            
            minutos = random.uniform(MIN_MINUTOS, MAX_MINUTOS)
            time.sleep(minutos * 60)

        except Exception as e:
            update_debug_info(driver, f"🔥 Error: {e}")
            if driver:
                try: driver.quit()
                except: pass
            driver = None
            time.sleep(60)

if __name__ != '__main__':
    try:
        hilo = threading.Thread(target=run_bot_logic)
        hilo.daemon = True
        hilo.start()
    except: pass

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
