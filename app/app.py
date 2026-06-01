from flask import Flask, jsonify, render_template
from datetime import datetime, timezone

app = Flask(__name__)

SATELLITES = [
    {"id": 1, "nome": "CBERS-4A",    "operador": "INPE/CNSA", "altitude_km": 628, "status": "Ativo",  "missao": "Monitoramento territorial"},
    {"id": 2, "nome": "Landsat-9",   "operador": "NASA/USGS",  "altitude_km": 705, "status": "Ativo",  "missao": "Análise superfície terrestre"},
    {"id": 3, "nome": "Aqua",        "operador": "NASA",        "altitude_km": 705, "status": "Ativo",  "missao": "Ciclo água e energia"},
    {"id": 4, "nome": "Terra",       "operador": "NASA",        "altitude_km": 705, "status": "Ativo",  "missao": "Clima e mudanças globais"},
    {"id": 5, "nome": "Sentinel-2A", "operador": "ESA",         "altitude_km": 786, "status": "Ativo",  "missao": "Uso e cobertura do solo"},
]

ALERTS = [
    {"id": 1, "satelite": "CBERS-4A",    "regiao": "Amazônia",  "bioma": "Amazônia",  "tipo": "Desmatamento", "nivel": "Crítico",   "area_km2": 1240, "temperatura": 38.4, "data": "2026-05-28"},
    {"id": 2, "satelite": "Terra",        "regiao": "Centro-Oeste", "bioma": "Cerrado",   "tipo": "Queimada",     "nivel": "Crítico",   "area_km2":  890, "temperatura": 41.2, "data": "2026-05-29"},
    {"id": 3, "satelite": "Landsat-9",   "regiao": "Nordeste",  "bioma": "Caatinga",  "tipo": "Seca",         "nivel": "Alerta",    "area_km2":  560, "temperatura": 44.7, "data": "2026-05-30"},
    {"id": 4, "satelite": "Aqua",         "regiao": "Centro-Oeste", "bioma": "Pantanal",  "tipo": "Inundação",    "nivel": "Atenção",   "area_km2":  320, "temperatura": 33.1, "data": "2026-05-30"},
    {"id": 5, "satelite": "Sentinel-2A", "regiao": "Sul",       "bioma": "Mata Atlântica", "tipo": "Desmatamento", "nivel": "Atenção",   "area_km2":  180, "temperatura": 29.3, "data": "2026-05-31"},
    {"id": 6, "satelite": "CBERS-4A",    "regiao": "Norte",     "bioma": "Amazônia",  "tipo": "Queimada",     "nivel": "Emergência","area_km2": 2100, "temperatura": 42.8, "data": "2026-06-01"},
]

@app.get("/health")
def health():
    return jsonify({"status": "ok", "app": "SatMonitor", "timestamp": datetime.now(timezone.utc).isoformat()})

@app.get("/api/satellites")
def satellites():
    return jsonify({"total": len(SATELLITES), "satellites": SATELLITES})

@app.get("/api/alerts")
def alerts():
    criticos = [a for a in ALERTS if a["nivel"] in ("Crítico", "Emergência")]
    return jsonify({"total": len(ALERTS), "criticos": len(criticos), "alerts": ALERTS})

@app.get("/")
def index():
    criticos = sum(1 for a in ALERTS if a["nivel"] in ("Crítico", "Emergência"))
    temp_max = max(a["temperatura"] for a in ALERTS)
    return render_template(
        "index.html",
        satelites=SATELLITES,
        alertas=ALERTS,
        total_sat=len(SATELLITES),
        total_alertas=len(ALERTS),
        criticos=criticos,
        temp_max=temp_max,
        gerado_em=datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC"),
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
