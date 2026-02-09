import time
import random
import datetime
import threading
import os
import sys
import json
import urllib.parse
from flask import Flask
from itertools import cycle

# --- LIBRERÍAS ---
import tls_client # Para enviar el mensaje
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# --- TUS DATOS ---
# TUS COOKIES (Las que me pasaste)
RAW_COOKIES = [
    {"name": "mybb[lastvisit]", "value": "1769977017", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "mybb[lastactive]", "value": "1770496207", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "sid", "value": "2b104506353778b844157bbe32b863ce", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "loginattempts", "value": "1", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "my2fa_token", "value": "zQ8UEy1ZpKy6c5MYHmbgu24kqk7Ri4DH", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "mybbuser", "value": "63291d2394170570131a75de105a4911a7ae158af8ebd3ffde51489c92b1dd1b199ed1e5c1d71ea3bccc5df2ba9c0e752193d2d25c880b89addbc58948ec4ef9901e1aea35ea639058f01f0bf9738033a3450d7e16359d05", "domain": ".patched.to", "path": "/", "secure": True}
]

TELEGRAM_BOT_TOKEN = "8512201629:AAFYKnKttqURljq28VB3yjrdpK4HwFsSf2I" 
TELEGRAM_CHAT_ID = "-5172904911" 

# Tiempos
MIN_MINUTOS = 31
MAX_MINUTOS = 36

URL_HOME = "https://patched.to/" 
URL_API_SEND = "https://chat2.patched.to/message/marketplace" # Endpoint para enviar

LISTA_MENSAJES = [
    "🚀 **ONLY $75 USD – LIMITED TIME ➤** Config Cloud + OpenBullet Guide (113 Pages) | Web & App Configs step-by-step from scratch 🔥 **➜** https://t.me/myConfigCloud",
    "🔥🦠 $50 USD LIFETIME! ➤ 140+ Auto-Updating Configs for Openbullet & Silverbullet ➤ Accepting Custom Requests - https://t.me/myConfigCloud",
    "⚡ **START NOW – PAY LATER ➤** Cracking E-Book + Config Cloud | **Learn Web & App configs from 0, sell your own work, get 155+ auto-updated configs** https://t.me/myConfigCloud"
]
mensajes_rotativos = cycle(LISTA_MENSAJES)

# --- SERVIDOR WEB ---
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot Sniffer Activo - Token Capture System Online"

def notificar_telegram(msg):
    try:
        import requests
        requests.get(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={msg}")
    except:
        pass

# --- LÓGICA DE INTERCEPCIÓN ---

def iniciar_navegador_sniffer():
    chrome_options = Options()
    chrome_options.add_argument("--headless") 
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    # IMPORTANTE: Habilitar logs de performance (CDP) para ver la red
    chrome_options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    return driver

def buscar_token_en_logs(driver):
    """Revisa el tráfico de red del navegador buscando el token"""
    print("🕵️ Escaneando tráfico de red...", flush=True)
    logs = driver.get_log('performance') # Obtiene todos los eventos de red
    
    for entry in logs:
        try:
            log_message = json.loads(entry['message'])['message']
            
            # Buscamos eventos de "Network.requestWillBeSent"
            if log_message['method'] == 'Network.requestWillBeSent':
                request_url = log_message['params']['request']['url']
                
                # LA CLAVE: Buscamos la URL que descubriste
                if "chat.patched.to/subscribe" in request_url and "token=" in request_url:
                    print(f"🎯 URL INTERCEPTADA: {request_url[:60]}...", flush=True)
                    
                    # Parsear la URL para sacar el parametro 'token'
                    parsed = urllib.parse.urlparse(request_url)
                    captured_token = urllib.parse.parse_qs(parsed.query)['token'][0]
                    
                    return captured_token
        except:
            continue
            
    return None

def enviar_mensaje_api(token, mensaje):
    """Usa el token capturado para enviar mensaje vía API (más estable)"""
    session = tls_client.Session(client_identifier="chrome_120", random_tls_extension_order=True)
    
    headers = {
        "accept": "application/json, text/plain, */*",
        "authorization": token, # <--- EL TOKEN CAPTURADO
        "content-type": "application/json",
        "origin": "https://patched.to",
        "referer": "https://patched.to/",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "x-api-key": "28c58f7376e44cdfb0f012039a82d13f"
    }
    
    try:
        resp = session.post(URL_API_SEND, headers=headers, json={"data": mensaje})
        return resp.status_code, resp.text
    except Exception as e:
        return 0, str(e)

def run_bot_logic():
    print("🤖 Iniciando Bot Sniffer...", flush=True)
    time.sleep(5)
    
    driver = None
    ultimo_token_valido = None
    
    while True:
        try:
            # 1. GESTIÓN DEL NAVEGADOR (SOLO PARA LOGIN Y TOKEN)
            if driver is None:
                driver = iniciar_navegador_sniffer()
                
                # Inyectar Cookies
                print("🍪 Inyectando cookies...", flush=True)
                driver.get("https://patched.to/404")
                for cookie in RAW_COOKIES:
                    driver.add_cookie(cookie)
            
            # 2. REFRESCAR PÁGINA PARA GENERAR TRÁFICO
            print("🔄 Cargando Shoutbox para provocar generación de token...", flush=True)
            driver.get(URL_HOME)
            time.sleep(15) # Damos tiempo a que el chat cargue y haga la petición /subscribe
            
            # 3. INTERCEPTAR EL TOKEN
            token_encontrado = buscar_token_en_logs(driver)
            
            if token_encontrado:
                print(f"💎 ¡TOKEN CAPTURADO! (Empieza por {token_encontrado[:15]}...)", flush=True)
                ultimo_token_valido = token_encontrado
                notificar_telegram("💎 <b>Token Capturado Exitosamente.</b> Login verificado.")
            else:
                print("⚠️ No se encontró el token en los logs de red. ¿Quizás login fallido?", flush=True)
                if ultimo_token_valido:
                    print("   -> Usando último token conocido por ahora.", flush=True)
                else:
                    print("   -> Reintentando ciclo de navegador...", flush=True)
                    driver.quit()
                    driver = None
                    time.sleep(5)
                    continue

            # 4. ENVIAR MENSAJE (USANDO API + TOKEN CAPTURADO)
            if ultimo_token_valido:
                mensaje_actual = next(mensajes_rotativos)
                print(f"📨 Enviando mensaje vía API...", flush=True)
                
                status, respuesta = enviar_mensaje_api(ultimo_token_valido, mensaje_actual)
                
                if status in [200, 201]:
                    print(f"✅ ENVIADO EXITOSO: {mensaje_actual[:30]}...", flush=True)
                    notificar_telegram(f"✅ <b>Mensaje Enviado</b> (Token Automático)")
                elif status == 401:
                    print("❌ El token capturado expiró o es inválido (401). Forzando reinicio de navegador.", flush=True)
                    driver.quit()
                    driver = None
                    ultimo_token_valido = None
                    continue # Reiniciar bucle ya
                else:
                    print(f"⚠️ Error API: {status} - {respuesta}", flush=True)

            # 5. ESPERA
            # Cerramos el driver para ahorrar RAM en Render mientras esperamos
            # (Opcional: puedes dejarlo abierto, pero cerrarlo es más seguro para evitar crash)
            # driver.quit() 
            # driver = None 
            
            minutos = random.uniform(MIN_MINUTOS, MAX_MINUTOS)
            print(f"⏳ Durmiendo {minutos:.2f} mins...", flush=True)
            time.sleep(minutos * 60)

        except Exception as e:
            print(f"🔥 Error Crítico: {e}", flush=True)
            if driver:
                try: driver.quit()
                except: pass
            driver = None
            time.sleep(60)

# --- ARRANQUE ---
if __name__ != '__main__':
    try:
        hilo = threading.Thread(target=run_bot_logic)
        hilo.daemon = True
        hilo.start()
    except:
        pass

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
