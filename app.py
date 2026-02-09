import time
import random
import datetime
import threading
import os
import sys
from flask import Flask
from itertools import cycle

# --- SELENIUM ---
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# --- TUS COOKIES (Las que me pasaste) ---
# Selenium necesita que limpiemos algunos campos que sobran (como hostOnly)
RAW_COOKIES = [
    {"name": "mybb[lastvisit]", "value": "1769977017", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "mybb[lastactive]", "value": "1770496207", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "sid", "value": "2b104506353778b844157bbe32b863ce", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "loginattempts", "value": "1", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "my2fa_token", "value": "zQ8UEy1ZpKy6c5MYHmbgu24kqk7Ri4DH", "domain": ".patched.to", "path": "/", "secure": True},
    {"name": "mybbuser", "value": "63291d2394170570131a75de105a4911a7ae158af8ebd3ffde51489c92b1dd1b199ed1e5c1d71ea3bccc5df2ba9c0e752193d2d25c880b89addbc58948ec4ef9901e1aea35ea639058f01f0bf9738033a3450d7e16359d05", "domain": ".patched.to", "path": "/", "secure": True}
]

# Configuración Telegram
TELEGRAM_BOT_TOKEN = "8512201629:AAFYKnKttqURljq28VB3yjrdpK4HwFsSf2I" 
TELEGRAM_CHAT_ID = "-5172904911" 

# Tiempos
MIN_MINUTOS = 31
MAX_MINUTOS = 36

URL_HOME = "https://patched.to/" 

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
    return "Bot Cookies Activo - UptimeRobot OK"

def notificar_telegram(msg):
    try:
        import requests
        requests.get(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={msg}")
    except:
        pass

# --- LÓGICA DEL BOT ---
def iniciar_navegador():
    chrome_options = Options()
    chrome_options.add_argument("--headless") 
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080") # Importante para ver el chat
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    return driver

def run_browser_bot():
    print("🤖 Iniciando Bot con Inyección de Cookies...", flush=True)
    time.sleep(5)
    
    driver = None
    
    while True:
        try:
            if driver is None:
                driver = iniciar_navegador()
            
            # 1. INYECCIÓN DE COOKIES
            # Truco: Para poner cookies de un dominio, primero hay que ir a ese dominio (o dará error)
            # Vamos a la página de error 404 que carga rápido y es del mismo dominio
            print("🍪 Entrando al dominio para inyectar cookies...", flush=True)
            driver.get("https://patched.to/404_page_does_not_exist") 
            
            for cookie in RAW_COOKIES:
                driver.add_cookie(cookie)
            
            print("   -> Cookies inyectadas. Recargando página principal...", flush=True)
            
            # 2. ENTRAR AL SITIO YA LOGUEADO
            driver.get(URL_HOME)
            time.sleep(10) # Esperar a que cargue y genere el JWT solo
            
            # Comprobar si estamos logueados (buscando el nombre de usuario o botón logout)
            if "VirusNTO" in driver.page_source or "Sign Out" in driver.page_source:
                 print("✅ LOGIN EXITOSO vía Cookies", flush=True)
            else:
                 print("⚠️ Ojo: Parece que no estamos logueados. Las cookies pueden haber fallado por IP.", flush=True)

            # 3. BUCLE DE MENSAJES
            while True:
                # Refrescamos la página para asegurar chat fresco
                driver.get(URL_HOME)
                time.sleep(15) 
                
                mensaje_actual = next(mensajes_rotativos)
                
                # BUSCAR CAJA DE CHAT (Selectores ajustados para chat2/shoutbox)
                try:
                    # Intenta encontrar el input clásico de MyBB Shoutbox o Chat2
                    # Buscamos por ID comunes o por el placeholder
                    caja_chat = WebDriverWait(driver, 20).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "textarea[id*='shout'], input[class*='chat'], #shoutbox_input"))
                    )
                    
                    # A veces hay que hacer click para activar
                    driver.execute_script("arguments[0].click();", caja_chat)
                    time.sleep(1)
                    
                    caja_chat.clear()
                    caja_chat.send_keys(mensaje_actual)
                    time.sleep(2)
                    caja_chat.send_keys(Keys.RETURN)
                    
                    print(f"✅ Mensaje enviado: {mensaje_actual[:30]}...", flush=True)
                    notificar_telegram(f"✅ Shout enviado: {mensaje_actual[:20]}...")
                    
                except Exception as e:
                    print(f"❌ No encontré la caja del chat (o Cloudflare bloqueó): {e}", flush=True)
                    # driver.save_screenshot("error_chat.png")

                # Espera
                minutos = random.uniform(MIN_MINUTOS, MAX_MINUTOS)
                print(f"⏳ Esperando {minutos:.2f} mins...", flush=True)
                time.sleep(minutos * 60)

        except Exception as e:
            print(f"🔥 Error del navegador: {e}", flush=True)
            if driver:
                try:
                    driver.quit()
                except:
                    pass
            driver = None
            time.sleep(60)

# --- ARRANQUE ---
if __name__ != '__main__':
    try:
        hilo = threading.Thread(target=run_browser_bot)
        hilo.daemon = True
        hilo.start()
    except:
        pass

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
