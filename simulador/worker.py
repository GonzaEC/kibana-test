"""
Worker que simula UN microservicio de una tienda online.

Cada segundo genera requests (logs) y cada 10 segundos métricas de sus instancias,
y los manda a Elasticsearch con la API _bulk:
  - ms-logs      -> un documento por request
  - ms-metricas  -> un documento por instancia cada 10 s (CPU, memoria, cola...)

Qué microservicio simula lo define la variable de entorno SERVICIO.
De vez en cuando el servicio entra en "incidente" (más lento y con más errores).
También se puede forzar un incidente creando el archivo /tmp/incidente dentro del contenedor.

Solo usa la librería estándar de Python (no hace falta pip install).
"""

import datetime as dt
import json
import math
import os
import random
import time
import urllib.error
import urllib.request
import uuid

ES_URL = os.environ.get("ES_URL", "http://elasticsearch:9200")
SERVICIO = os.environ.get("SERVICIO", "svc-pedidos")
BACKFILL_MINUTOS = int(os.environ.get("BACKFILL_MINUTOS", "60"))
INDICE_LOGS = "ms-logs"
INDICE_METRICAS = "ms-metricas"
ARCHIVO_INCIDENTE = "/tmp/incidente"

# Perfil de cada microservicio: cuántas instancias, cuánto tráfico, qué tan rápido y qué endpoints tiene.
PERFILES = {
    "api-gateway": {
        "instancias": 2, "rps": 3.0, "latencia_ms": 35, "tasa_error": 0.005,
        "endpoints": [("GET", "/api/productos"), ("GET", "/api/productos/{id}"), ("POST", "/api/pedidos"),
                      ("GET", "/api/pedidos/{id}"), ("POST", "/api/login")],
        "errores": [("dependencia_caida", "Upstream svc-pedidos no responde"),
                    ("timeout", "Timeout esperando respuesta del backend")],
    },
    "svc-pedidos": {
        "instancias": 2, "rps": 1.2, "latencia_ms": 90, "tasa_error": 0.01,
        "endpoints": [("POST", "/pedidos"), ("GET", "/pedidos/{id}"), ("GET", "/pedidos")],
        "errores": [("db_conexion", "No se pudo obtener conexion del pool de base de datos"),
                    ("dependencia_caida", "svc-pagos devolvio 503"),
                    ("timeout", "Timeout llamando a svc-inventario")],
    },
    "svc-pagos": {
        "instancias": 2, "rps": 0.8, "latencia_ms": 220, "tasa_error": 0.02,
        "endpoints": [("POST", "/pagos"), ("GET", "/pagos/{id}")],
        "errores": [("timeout", "Timeout con el procesador de tarjetas"),
                    ("proveedor_externo", "Procesador de pagos respondio 502"),
                    ("db_conexion", "Deadlock al registrar el pago")],
    },
    "svc-inventario": {
        "instancias": 1, "rps": 1.5, "latencia_ms": 25, "tasa_error": 0.005,
        "endpoints": [("GET", "/stock/{sku}"), ("PUT", "/stock/{sku}/reservar"), ("PUT", "/stock/{sku}/liberar")],
        "errores": [("db_conexion", "Lock timeout en tabla stock"),
                    ("cache", "Redis no disponible, leyendo de base")],
    },
    "svc-notificaciones": {
        "instancias": 1, "rps": 0.6, "latencia_ms": 150, "tasa_error": 0.015,
        "endpoints": [("POST", "/emails"), ("POST", "/push")],
        "errores": [("proveedor_externo", "SMTP rechazo la conexion"),
                    ("cola_llena", "Cola de envios llena, mensaje descartado")],
    },
}

USUARIOS = ["ana", "bruno", "carla", "diego", "eva", "fede", "gabi", "hugo", "ines", "juan"]
PROVINCIAS = ["Buenos Aires", "Buenos Aires", "CABA", "CABA", "Cordoba", "Santa Fe", "Mendoza", "Tucuman"]
MEDIOS_PAGO = ["tarjeta_credito", "tarjeta_credito", "tarjeta_debito", "mercado_pago", "transferencia"]

perfil = PERFILES[SERVICIO]
instancias = [f"{SERVICIO}-{i + 1}" for i in range(perfil["instancias"])]


class Estado:
    """Estado interno del servicio: si está en incidente y valores de las métricas."""

    def __init__(self):
        self.incidente_hasta = None
        self.memoria = {inst: random.uniform(300, 450) for inst in instancias}
        self.cola = {inst: 0 for inst in instancias}
        self.requests_ventana = {inst: 0 for inst in instancias}

    def en_incidente(self, ahora):
        if os.path.exists(ARCHIVO_INCIDENTE):
            return True
        if self.incidente_hasta and ahora < self.incidente_hasta:
            return True
        # ~1 incidente cada 40 minutos por servicio, de 2 a 5 minutos
        if random.random() < 1 / 2400:
            self.incidente_hasta = ahora + dt.timedelta(seconds=random.randint(120, 300))
            return True
        return False


def iso(ts):
    return ts.isoformat(timespec="milliseconds").replace("+00:00", "Z")


def generar_request(ts, incidente):
    metodo, endpoint = random.choice(perfil["endpoints"])
    endpoint_real = endpoint.replace("{id}", str(random.randint(1000, 9999))).replace(
        "{sku}", f"SKU-{random.randint(100, 999)}")
    instancia = random.choice(instancias)

    latencia = random.lognormvariate(math.log(perfil["latencia_ms"]), 0.45)
    tasa_error = perfil["tasa_error"]
    if incidente:
        latencia *= random.uniform(4, 10)
        tasa_error = min(0.5, tasa_error * 15)

    doc = {
        "@timestamp": iso(ts),
        "servicio": SERVICIO,
        "instancia": instancia,
        "metodo": metodo,
        "endpoint": endpoint,          # la ruta "plantilla", sirve para agrupar
        "url": endpoint_real,          # la ruta real con ids
        "trace_id": uuid.uuid4().hex[:16],
        "usuario": random.choice(USUARIOS),
        "provincia": random.choice(PROVINCIAS),
    }

    r = random.random()
    if r < tasa_error:
        status = random.choice([500, 502, 503, 504])
        tipo, msg = random.choice(perfil["errores"])
        if tipo == "timeout":
            status, latencia = 504, max(latencia, random.uniform(3000, 8000))
        doc.update(nivel="ERROR", error_tipo=tipo, mensaje=msg)
    elif r < tasa_error + 0.04:
        status = random.choice([400, 401, 404, 409])
        doc.update(nivel="WARN", mensaje=f"{metodo} {endpoint_real} rechazado con {status}")
    else:
        status = 201 if metodo == "POST" else 200
        doc.update(nivel="INFO", mensaje=f"{metodo} {endpoint_real} OK")

    # Datos de negocio en los servicios que corresponde
    if status < 300 and SERVICIO == "svc-pedidos" and metodo == "POST":
        doc.update(evento="pedido_creado", monto=round(random.uniform(5000, 350000), 2))
    if SERVICIO == "svc-pagos" and endpoint == "/pagos" and status < 300:
        doc["medio_pago"] = random.choice(MEDIOS_PAGO)
        doc["monto"] = round(random.uniform(5000, 350000), 2)
        if random.random() < 0.07:
            status = 402
            doc.update(nivel="WARN", evento="pago_rechazado", mensaje="Pago rechazado por el emisor")
        else:
            doc["evento"] = "pago_aprobado"

    doc["status_code"] = status
    doc["status_clase"] = f"{status // 100}xx"
    doc["duracion_ms"] = round(latencia, 1)
    return doc


def generar_metricas(ts, estado, incidente):
    docs = []
    for inst in instancias:
        rpm = estado.requests_ventana[inst] * 6  # ventana de 10 s -> por minuto
        cpu = 10 + rpm * 0.25 + random.uniform(-4, 4) + (45 if incidente else 0)
        estado.memoria[inst] = min(1800, max(250, estado.memoria[inst] + random.uniform(-15, 18) + (25 if incidente else 0)))
        estado.cola[inst] = max(0, estado.cola[inst] + random.randint(5, 25)) if incidente else max(0, estado.cola[inst] // 2 - 1)
        docs.append({
            "@timestamp": iso(ts),
            "servicio": SERVICIO,
            "instancia": inst,
            "cpu_pct": round(max(1, min(100, cpu)), 1),
            "memoria_mb": round(estado.memoria[inst], 1),
            "conexiones_activas": random.randint(5, 20) + (random.randint(30, 80) if incidente else 0),
            "cola_pendientes": estado.cola[inst],
            "requests_por_min": rpm,
        })
        estado.requests_ventana[inst] = 0
    return docs


def es(method, path, body=None, ndjson=False):
    data = None
    headers = {}
    if body is not None:
        data = body.encode("utf-8") if isinstance(body, str) else json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/x-ndjson" if ndjson else "application/json"
    req = urllib.request.Request(ES_URL + path, data=data, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read() or b"{}")


def enviar(acciones):
    """acciones: lista de (indice, documento). Los manda juntos con _bulk."""
    if not acciones:
        return
    lineas = []
    for indice, doc in acciones:
        lineas.append(json.dumps({"index": {"_index": indice}}))
        lineas.append(json.dumps(doc, ensure_ascii=False))
    for intento in range(5):
        try:
            res = es("POST", "/_bulk", "\n".join(lineas) + "\n", ndjson=True)
            if res.get("errors"):
                primero = next(i for i in res["items"] if "error" in i["index"])
                print("Error en bulk:", primero["index"]["error"], flush=True)
            return
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            print(f"Elasticsearch no responde ({e}), reintento...", flush=True)
            time.sleep(2 + intento * 2)


def esperar_elasticsearch():
    while True:
        try:
            es("GET", "/_cluster/health")
            return
        except Exception:
            print("Esperando a Elasticsearch...", flush=True)
            time.sleep(3)


def simular_segundo(ts, estado, acciones):
    incidente = estado.en_incidente(ts)
    # Cantidad de requests de este segundo: alrededor de rps, con algo de variación
    n = sum(1 for _ in range(int(perfil["rps"] * 10)) if random.random() < 0.1)
    for _ in range(n):
        offset = dt.timedelta(milliseconds=random.randint(0, 999))
        doc = generar_request(ts + offset, incidente)
        estado.requests_ventana[doc["instancia"]] += 1
        acciones.append((INDICE_LOGS, doc))
    if ts.second % 10 == 0:
        for m in generar_metricas(ts, estado, incidente):
            acciones.append((INDICE_METRICAS, m))
    return incidente


def backfill(estado):
    """Si este servicio no tiene datos, genera los últimos N minutos para que el dashboard no arranque vacío."""
    try:
        q = {"query": {"term": {"servicio": SERVICIO}}}
        if es("POST", f"/{INDICE_LOGS}/_count", q).get("count", 0) > 0:
            return
    except urllib.error.HTTPError:
        pass  # el índice todavía no existe
    print(f"Generando historial de {BACKFILL_MINUTOS} minutos...", flush=True)
    ahora = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    ts = ahora - dt.timedelta(minutes=BACKFILL_MINUTOS)
    acciones = []
    while ts < ahora:
        simular_segundo(ts, estado, acciones)
        if len(acciones) >= 2000:
            enviar(acciones)
            acciones = []
        ts += dt.timedelta(seconds=1)
    enviar(acciones)
    estado.incidente_hasta = None


def main():
    print(f"Worker {SERVICIO} ({len(instancias)} instancias) -> {ES_URL}", flush=True)
    esperar_elasticsearch()
    estado = Estado()
    if BACKFILL_MINUTOS > 0:
        backfill(estado)

    estaba_en_incidente = False
    enviados = 0
    print("Simulando en tiempo real...", flush=True)
    while True:
        inicio = time.time()
        ts = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        acciones = []
        incidente = simular_segundo(ts, estado, acciones)
        enviar(acciones)
        enviados += sum(1 for indice, _ in acciones if indice == INDICE_LOGS)
        if ts.second == 0:
            print(f"{iso(ts)} {SERVICIO}: {enviados} requests en el ultimo minuto"
                  f"{' (EN INCIDENTE)' if incidente else ''}", flush=True)
            enviados = 0
        if incidente != estaba_en_incidente:
            print(f"{iso(ts)} {'INICIO' if incidente else 'FIN'} de incidente en {SERVICIO}", flush=True)
            estaba_en_incidente = incidente
        time.sleep(max(0, 1 - (time.time() - inicio)))


if __name__ == "__main__":
    main()
