from flask import Flask, render_template
import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
from datetime import datetime
import urllib.request

app = Flask(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets.readonly",
    "https://www.googleapis.com/auth/drive.readonly"
]
CREDENTIALS_FILE = "/home/ubuntu/proyecto/credentials.json"
SHEET_NAME = "LabFinal_Data_Guzman"

def obtener_ip_publica():
    try:
        return urllib.request.urlopen("http://checkip.amazonaws.com", timeout=3).read().decode("utf8").strip()
    except Exception:
        return "IP no disponible"

@app.route("/")
def index():
    creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
    client = gspread.authorize(creds)
    sheet = client.open(SHEET_NAME).sheet1

    valores = sheet.get("A1:E1000")
    encabezados = valores[0]
    filas = valores[1:]

    df = pd.DataFrame(filas, columns=encabezados)
    df["Cantidad"] = pd.to_numeric(df["Cantidad"], errors="coerce").fillna(0)
    df["Monto_Total"] = pd.to_numeric(df["Monto_Total"], errors="coerce").fillna(0)

    total_registros = len(df)
    suma_total = round(df["Monto_Total"].sum(), 2)
    promedio_monto = round(df["Monto_Total"].mean(), 2)
    maximo_monto = round(df["Monto_Total"].max(), 2)
    agrupacion = df.groupby("Categoría")["Monto_Total"].sum().reset_index().to_dict(orient="records")

    hora_consulta = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ip_publica = obtener_ip_publica()

    return render_template(
        "index.html",
        total_registros=total_registros,
        suma_total=suma_total,
        promedio_monto=promedio_monto,
        maximo_monto=maximo_monto,
        agrupacion=agrupacion,
        registros=df.to_dict(orient="records"),
        columnas=encabezados,
        nombre_estudiante="Gregory Jesus Guzman Quispe",
        numero_orden="26",
        ip_publica=ip_publica,
        hora_consulta=hora_consulta
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
