# Usamos una imagen ligera de Python
FROM python:3.9-slim

# 1. Instalar Chromium (Chrome) y ChromeDriver
# Esto instala el navegador real a nivel de sistema operativo
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    wget \
    gnupg \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# 2. Configurar variables de entorno para que Python encuentre Chrome
ENV CHROME_BIN=/usr/bin/chromium
ENV CHROMEDRIVER_PATH=/usr/bin/chromedriver
ENV PYTHONUNBUFFERED=1

# 3. Preparar la carpeta de trabajo
WORKDIR /app

# 4. Copiar e instalar las librerías de Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copiar el resto del código (app.py)
COPY . .

# 6. Comando de arranque (Gunicorn en el puerto 10000 para Render Docker)
CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:10000", "--timeout", "120"]
