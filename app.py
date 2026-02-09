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
import tls_client 
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

# ==========================================
#  CONFIGURACIÓN Y DATOS
# ==========================================

# 1. TUS COOKIES FIJAS (Autenticación)
# Estas claves no cambian. El script generará los timestamps dinámicamente.
COOKIE_SID = "2b104506353778b844157bbe32b863ce"
COOKIE_2FA = "zQ8UEy1ZpKy6c5MYHmbgu24kqk7Ri4DH"
COOKIE_USER = "63291d2394170570131a75de105a4911a7ae158af8ebd3ffde51489c92b1dd1b199ed1e5c1d71ea3bccc5df2ba9c0e752193d2d25c880b89addbc58948ec4ef9901e1aea35ea639058f01f0bf9738033a3450d7e16359d05"

# 2. TELEGRAM
TELEGRAM_BOT_TOKEN = "8512201629:AAFYKnKttqURljq28VB3yjrdpK4HwFsSf2I" 
TELEGRAM_CHAT_ID = "-5172904911" 

# 3. TIEMPOS (Minutos)
MIN_MINUTOS = 31
MAX_MINUTOS = 36

# 4. URLs
URL_HOME = "https://patched.to/" 
URL_API_SEND = "https://chat2.patched.to/message/marketplace" 

# 5. MENSAJES
LISTA_MENSAJES = [
    "🚀 **ONLY $75 USD – LIMITED TIME ➤** Config Cloud + OpenBullet Guide (113 Pages) | Web & App Configs step-by-step from scratch 🔥 **➜** https://t.me/myConfigCloud",
    "🔥🦠 $50 USD LIFETIME! ➤ 140+ Auto-Updating Configs for Openbullet & Silverbullet ➤ Accepting Custom Requests - https://t.me/myConfigCloud",
    "⚡ **START NOW – PAY LATER ➤** Cracking E-Book + Config Cloud | **Learn Web & App configs from 0, sell your own work, get 155+ auto-updated configs** https://t.me/myConfigCloud"
]
mensajes_rotativos = cycle(LISTA_MENSAJES)

# ==========================================
#  SERVIDOR FLASK (Para UptimeRobot)
# ==========================================
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot Docker Sniffer Activo 24/7"

# ==========================================
#  FUNCIONES DEL BOT
# ==========================================

def notificar_telegram(msg):
    try:
        import requests
        requests.get(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={msg}")
    except:
        pass

def generar_cookies_frescas():
    """Genera el paquete de cookies con timestamps actualizados al momento actual"""
    ahora = int(time.time())
    hace_poco = ahora - 300 # 5 minutos atrás
    
    return [
        # Timestamps dinámicos para parecer activo AHORA
        {"name": "mybb[lastvisit]", "value": str(hace_poco), "domain": ".patched.to", "path": "/", "secure": True},
        {"name": "mybb[lastactive]", "value": str(ahora), "domain": ".patched.to", "path": "/", "secure": True},
        
        # Credenciales fijas
        {"name": "sid", "value": COOKIE_SID, "domain": ".patched.to", "path": "/", "secure": True},
        {"name": "loginattempts", "value": "1", "domain": ".patched.to", "path": "/", "secure": True},
        {"name": "my2fa_token", "value": COOKIE_2FA, "domain": ".patched.to", "path": "/", "secure": True},
        {"name": "mybbuser", "value": COOKIE_USER, "domain": ".patched.to", "path": "/", "secure": True}
    ]

def iniciar_navegador_docker():
    """Configuración específica para Docker/Linux"""
    print("🚀 Iniciando configuración de Chrome en Docker...", flush=True)
    chrome_options = Options()
    
    # RUTA DEL BINARIO DE CHROME (Instalado por Dockerfile)
    chrome_options.binary_location = "/usr/bin/chromium"
    
    # ARGUMENTOS CRÍTICOS PARA DOCKER
    chrome_options.add_argument("--headless") 
    chrome_options.add_argument("--no-sandbox") # Obligatorio en Docker
    chrome_options.add_argument("--disable-dev-shm-usage") # Vital para evitar errores de memoria compartida
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--remote-debugging-port=9222")
    
    # User Agent Humano
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    # ACTIVAR LOGS DE RED (Performance) PARA CAPTURAR TOKEN
    chrome_options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})
    
    # RUTA DEL DRIVER (Instalado por Dockerfile)
    service = Service("/usr/bin/chromedriver")
    
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

def buscar_token_en_logs(driver):
    """Analiza el tráfico de red buscando la URL del chat con el token"""
    print("🕵️ Escaneando tráfico de red en busca de 'subscribe?token='...", flush=True)
    logs = driver.get_log('performance')
    
    for entry in logs:
        try:
            log_json = json.loads(entry['message'])['message']
            
            # Buscamos peticiones salientes
            if log_json['method'] == 'Network.requestWillBeSent':
                request_url = log_json['params']['request']['url']
                
                # FILTRO CLAVE: La URL que tú descubriste
                if "chat.patched.to/subscribe" in request_url and "token=" in request_url:
                    print(f"🎯 URL INTERCEPTADA: {request_url[:50]}...", flush=True)
                    
                    # Extraer el token limpio
                    parsed = urllib.parse.urlparse(request_url)
                    captured_token = urllib.parse.parse_qs(parsed.query)['token'][0]
                    return captured_token
        except:
            continue
    return None

def enviar_mensaje_api(token, mensaje):
    """Envía el mensaje usando el token capturado"""
    session = tls_client.Session(client_identifier="chrome_120", random_tls_extension_order=True)
    
    headers = {
        "accept": "application/json, text/plain, */*",
        "authorization": token, # <--- AQUÍ VA EL TOKEN ROBADO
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

# ==========================================
#  LÓGICA PRINCIPAL (Bucle)
# ==========================================
def run_bot_logic():
    print("🤖 Iniciando Bot Docker Sniffer...", flush=True)
    time.sleep(5)
    
    driver = None
    ultimo_token = None
    
    while True:
        try:
            # 1. INICIAR NAVEGADOR Y COOKIES
            if driver is None:
                driver = iniciar_navegador_docker()
                
                print("🍪 Inyectando cookies frescas...", flush=True)
                # Truco: Navegar a 404 para establecer dominio de cookies
                driver.get("https://patched.to/404_page_does_not_exist") 
                
                cookies = generar_cookies_frescas()
                for cookie in cookies:
                    driver.add_cookie(cookie)

            # 2. PROVOCAR TRÁFICO
            print("🔄 Cargando Home para forzar generación de token...", flush=True)
            driver.get(URL_HOME)
            time.sleep(20) # Esperamos a que el chat cargue y haga la petición
            
            # 3. CAPTURAR TOKEN
            nuevo_token = buscar_token_en_logs(driver)
            
            if nuevo_token:
                print(f"💎 ¡TOKEN CAPTURADO! {nuevo_token[:15]}...", flush=True)
                ultimo_token = nuevo_token
                notificar_telegram("💎 Token fresco capturado. Login OK.")
            else:
                print("⚠️ No se encontró token en la red.", flush=True)
                if ultimo_token:
                    print("   -> Intentaremos usar el último conocido.", flush=True)
                else:
                    print("   -> Fallo crítico. Reintentando navegador...", flush=True)
                    if driver: driver.quit()
                    driver = None
                    time.sleep(10)
                    continue

            # 4. ENVIAR MENSAJE
            if ultimo_token:
                mensaje_actual = next(mensajes_rotativos)
                print(f"📨 Enviando: {mensaje_actual[:30]}...", flush=True)
                
                status, respuesta = enviar_mensaje_api(ultimo_token, mensaje_actual)
                
                if status in [200, 201]:
                    print("✅ MENSAJE ENVIADO CON ÉXITO", flush=True)
                    notificar_telegram(f"✅ Shout Enviado")
                elif status == 401:
                    print("❌ Error 401 (Token Vencido). Forzando reinicio completo.", flush=True)
                    ultimo_token = None
                    if driver: driver.quit()
                    driver = None
                    continue # Reiniciar bucle ya
                else:
                    print(f"⚠️ Error API: {status}", flush=True)

            # 5. LIMPIEZA Y ESPERA
            # En Docker la RAM es oro. Cerramos el navegador siempre que terminamos de sniffear.
            print("💤 Cerrando navegador para ahorrar RAM...", flush=True)
            if driver:
                driver.quit()
                driver = None
            
            minutos = random.uniform(MIN_MINUTOS, MAX_MINUTOS)
            segundos = minutos * 60
            proximo = datetime.datetime.now() + datetime.timedelta(seconds=segundos)
            
            print(f"⏳ Durmiendo {minutos:.2f} mins. Próximo: {proximo.strftime('%H:%M:%S')}", flush=True)
            time.sleep(segundos)

        except Exception as e:
            print(f"🔥 Error General: {e}", flush=True)
            if driver:
                try: driver.quit()
                except: pass
            driver = None
            time.sleep(60)

# ==========================================
#  ARRANQUE
# ==========================================
if __name__ != '__main__':
    # Esto se ejecuta en Gunicorn (Render Docker)
    try:
        hilo = threading.Thread(target=run_bot_logic)
        hilo.daemon = True
        hilo.start()
    except Exception as e:
        print(f"Error al iniciar hilo: {e}")

if __name__ == '__main__':
    # Esto se ejecuta en local (Pruebas)
    app.run(host='0.0.0.0', port=5000)
