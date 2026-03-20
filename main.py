from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import requests
from bs4 import BeautifulSoup
import urllib3

# Desactivar advertencias de seguridad SSL (la página del BCV suele tener problemas de certificados)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = FastAPI()

# Permitir la conexión desde el archivo HTML (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/tasa")
def obtener_tasa():
    try:
        # 1. Hacemos la petición a la página del BCV
        url = "https://www.bcv.org.ve/"
        respuesta = requests.get(url, verify=False, timeout=10)
        
        # 2. Analizamos el HTML de la página
        soup = BeautifulSoup(respuesta.text, 'html.parser')
        
        # 3. Buscamos el contenedor específico del dólar
        dolar_div = soup.find('div', id='dolar')
        dolar_texto = dolar_div.find('strong').text.strip().replace(',', '.')
        
        return {
            "fuente": "BCV",
            "valor": float(dolar_texto),
            "estado": "exito"
        }
    except Exception as e:
        # Si la página del BCV está caída, devolvemos un error controlado
        return {
            "fuente": "BCV",
            "valor": 0.0,
            "estado": "error",
            "detalle": str(e)
        }