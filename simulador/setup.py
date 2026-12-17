"""
Prepara Elasticsearch y Kibana para el simulador (corre una vez al levantar el lab):
  1. Crea los index templates (el "mapping" de ms-logs y ms-metricas)
  2. Crea los Data Views en Kibana
  3. Importa el dashboard "Microservicios - Monitoreo"
"""

import json
import os
import time
import urllib.error
import urllib.request
import uuid

from dashboard import a_ndjson, saved_objects

ES_URL = os.environ.get("ES_URL", "http://elasticsearch:9200")
KIBANA_URL = os.environ.get("KIBANA_URL", "http://kibana:5601")

K = {"type": "keyword"}
TEMPLATES = {
    "ms-logs": {
        "@timestamp": {"type": "date"},
        "servicio": K, "instancia": K, "metodo": K, "endpoint": K, "url": K, "trace_id": K,
        "usuario": K, "provincia": K, "nivel": K, "error_tipo": K, "evento": K, "medio_pago": K,
        "status_clase": K,
        "status_code": {"type": "integer"},
        "duracion_ms": {"type": "float"},
        "monto": {"type": "scaled_float", "scaling_factor": 100},
        "mensaje": {"type": "text"},
    },
    "ms-metricas": {
        "@timestamp": {"type": "date"},
        "servicio": K, "instancia": K,
        "cpu_pct": {"type": "float"},
        "memoria_mb": {"type": "float"},
        "conexiones_activas": {"type": "integer"},
        "cola_pendientes": {"type": "integer"},
        "requests_por_min": {"type": "integer"},
    },
}


def http(method, url, body=None, headers=None, raw=None):
    headers = dict(headers or {})
    data = raw
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read() or b"{}")


def esperar(nombre, fn):
    while True:
        try:
            if fn():
                print(f"{nombre} listo", flush=True)
                return
        except Exception:
            pass
        print(f"Esperando a {nombre}...", flush=True)
        time.sleep(5)


def crear_templates():
    for nombre, props in TEMPLATES.items():
        http("PUT", f"{ES_URL}/_index_template/{nombre}", {
            "index_patterns": [f"{nombre}*"],
            "template": {
                "settings": {"number_of_replicas": 0},   # un solo nodo: sin réplicas
                "mappings": {"dynamic": True, "properties": props},
            },
        })
        print(f"Index template '{nombre}' creado", flush=True)


def crear_data_views():
    kbn = {"kbn-xsrf": "true"}
    for id_, nombre in [("ms-logs", "Microservicios - Logs"), ("ms-metricas", "Microservicios - Métricas")]:
        http("POST", f"{KIBANA_URL}/api/data_views/data_view", {
            "data_view": {"id": id_, "title": id_, "name": nombre, "timeFieldName": "@timestamp"},
            "override": True,
        }, kbn)
        print(f"Data View '{nombre}' creado", flush=True)


def importar_dashboard():
    limite = uuid.uuid4().hex
    archivo = a_ndjson(saved_objects()).encode("utf-8")
    cuerpo = (f"--{limite}\r\n"
              'Content-Disposition: form-data; name="file"; filename="dashboard.ndjson"\r\n'
              "Content-Type: application/ndjson\r\n\r\n").encode() + archivo + f"\r\n--{limite}--\r\n".encode()
    res = http("POST", f"{KIBANA_URL}/api/saved_objects/_import?overwrite=true", raw=cuerpo,
               headers={"kbn-xsrf": "true", "Content-Type": f"multipart/form-data; boundary={limite}"})
    if not res.get("success"):
        print("Errores al importar:", json.dumps(res.get("errors"), ensure_ascii=False), flush=True)
        raise SystemExit(1)
    print(f"Dashboard importado ({res['successCount']} objetos)", flush=True)


def main():
    esperar("Elasticsearch", lambda: http("GET", f"{ES_URL}/_cluster/health")["status"] in ("green", "yellow"))
    crear_templates()
    esperar("Kibana", lambda: http("GET", f"{KIBANA_URL}/api/status")["status"]["overall"]["level"] == "available")
    crear_data_views()
    importar_dashboard()
    print("Listo: http://localhost:5601/app/dashboards#/view/ms-dashboard", flush=True)


if __name__ == "__main__":
    main()
