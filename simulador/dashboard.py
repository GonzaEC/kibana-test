"""
Define el dashboard "Microservicios - Monitoreo" y sus visualizaciones (Lens) como saved objects de Kibana.

- setup.py lo importa automáticamente al levantar el lab.
- Si lo corrés a mano (python dashboard.py) genera dashboard-microservicios.ndjson,
  que se puede importar desde Kibana -> Stack Management -> Saved Objects -> Import.
"""

import json
import os

DV_LOGS = "ms-logs"          # id del Data View de logs
DV_METRICAS = "ms-metricas"  # id del Data View de métricas
LAYER = "capa1"

LENS_VERSION = {"typeMigrationVersion": "8.9.0", "coreMigrationVersion": "8.8.0"}
DASHBOARD_VERSION = {"typeMigrationVersion": "10.2.0", "coreMigrationVersion": "8.8.0"}


# ---------- Columnas de Lens (cada una equivale a una agregación de Elasticsearch) ----------

def fmt(decimales=0, sufijo=None):
    p = {"decimals": decimales}
    if sufijo:
        p["suffix"] = sufijo
    return {"format": {"id": "number", "params": p}}


def c_count(label="Requests", filtro=None):
    c = {"label": label, "customLabel": True, "dataType": "number", "operationType": "count",
         "isBucketed": False, "scale": "ratio", "sourceField": "___records___", "params": {"emptyAsNull": True}}
    if filtro:
        c["filter"] = {"query": filtro, "language": "kuery"}
    return c


def c_metric(op, campo, label, params=None):
    c = {"label": label, "customLabel": True, "dataType": "number", "operationType": op,
         "sourceField": campo, "isBucketed": False, "scale": "ratio", "params": {"emptyAsNull": True}}
    if params:
        c["params"].update(params)
    return c


def c_p95(campo="duracion_ms", label="Latencia p95 (ms)"):
    return {"label": label, "customLabel": True, "dataType": "number", "operationType": "percentile",
            "sourceField": campo, "isBucketed": False, "scale": "ratio",
            "params": {"percentile": 95, **fmt(0, " ms")}}


def c_fecha():
    return {"label": "@timestamp", "dataType": "date", "operationType": "date_histogram",
            "sourceField": "@timestamp", "isBucketed": True, "scale": "interval",
            "params": {"interval": "auto", "includeEmptyRows": True, "dropPartials": False}}


def c_terms(campo, ordenar_por, tam=10, label=None, otros=False):
    return {"label": label or f"Top {campo}", "customLabel": bool(label), "dataType": "string",
            "operationType": "terms", "sourceField": campo, "isBucketed": True, "scale": "ordinal",
            "params": {"size": tam, "orderBy": {"type": "column", "columnId": ordenar_por},
                       "orderDirection": "desc", "otherBucket": otros, "missingBucket": False,
                       "parentFormat": {"id": "terms"}, "include": [], "exclude": [],
                       "includeIsRegex": False, "excludeIsRegex": False}}


# ---------- Visualizaciones ----------

def lens(id_, titulo, tipo_vis, columnas, visualizacion, data_view=DV_LOGS, kql=""):
    """Arma un saved object de Lens. columnas: dict ordenado {id_columna: definición}."""
    return {
        "type": "lens", "id": id_, **LENS_VERSION,
        "attributes": {
            "title": titulo,
            "visualizationType": tipo_vis,
            "state": {
                "datasourceStates": {"formBased": {"layers": {LAYER: {
                    "columns": columnas, "columnOrder": list(columnas), "incompleteColumns": {}}}}},
                "visualization": visualizacion,
                "query": {"query": kql, "language": "kuery"},
                "filters": [],
            },
        },
        "references": [
            {"type": "index-pattern", "id": data_view, "name": "indexpattern-datasource-current-indexpattern"},
            {"type": "index-pattern", "id": data_view, "name": f"indexpattern-datasource-layer-{LAYER}"},
        ],
    }


def metrica(id_, titulo, columna, kql="", color=None, data_view=DV_LOGS):
    vis = {"layerId": LAYER, "layerType": "data", "metricAccessor": "m"}
    if color:
        vis["color"] = color
    return lens(id_, titulo, "lnsMetric", {"m": columna}, vis, data_view, kql)


def xy(id_, titulo, serie, col_y, split_campo=None, kql="", data_view=DV_LOGS, tam_split=10):
    cols = {"x": c_fecha(), "y": col_y}
    capa = {"layerId": LAYER, "layerType": "data", "seriesType": serie, "xAccessor": "x", "accessors": ["y"]}
    if split_campo:
        cols = {"x": c_fecha(), "s": c_terms(split_campo, "y", tam_split), "y": col_y}
        capa["splitAccessor"] = "s"
    vis = {"legend": {"isVisible": True, "position": "right", "legendSize": "auto"},
           "valueLabels": "hide", "fittingFunction": "Linear", "preferredSeriesType": serie,
           "axisTitlesVisibilitySettings": {"x": False, "yLeft": True, "yRight": True},
           "layers": [capa]}
    return lens(id_, titulo, "lnsXY", cols, vis, data_view, kql)


def barras_horizontales(id_, titulo, campo, col_x, kql="", tam=8, etiqueta=None):
    cols = {"t": c_terms(campo, "v", tam, etiqueta), "v": col_x}
    vis = {"legend": {"isVisible": False, "position": "right"}, "valueLabels": "show",
           "preferredSeriesType": "bar_horizontal",
           "axisTitlesVisibilitySettings": {"x": False, "yLeft": True, "yRight": True},
           "layers": [{"layerId": LAYER, "layerType": "data", "seriesType": "bar_horizontal",
                       "xAccessor": "t", "accessors": ["v"]}]}
    return lens(id_, titulo, "lnsXY", cols, vis, DV_LOGS, kql)


def dona(id_, titulo, campo, col_valor, kql=""):
    cols = {"g": c_terms(campo, "v", 10), "v": col_valor}
    vis = {"shape": "donut", "layers": [{
        "layerId": LAYER, "layerType": "data", "primaryGroups": ["g"], "metrics": ["v"],
        "numberDisplay": "percent", "categoryDisplay": "default", "legendDisplay": "default",
        "nestedLegend": False}]}
    return lens(id_, titulo, "lnsPie", cols, vis, DV_LOGS, kql)


def tabla(id_, titulo, columnas):
    vis = {"layerId": LAYER, "layerType": "data",
           "columns": [{"columnId": c, "isTransposed": False} for c in columnas]}
    return lens(id_, titulo, "lnsDatatable", columnas, vis)


def visualizaciones():
    return [
        metrica("ms-kpi-requests", "Requests", c_count("Requests")),
        metrica("ms-kpi-errores", "Errores 5xx", c_count("Errores 5xx"), kql="status_code >= 500", color="#BD271E"),
        metrica("ms-kpi-p95", "Latencia p95", c_p95()),
        metrica("ms-kpi-facturacion", "Facturación (pagos aprobados)",
                c_metric("sum", "monto", "Facturación $", fmt(0)), kql='evento : "pago_aprobado"', color="#00A69B"),

        xy("ms-trafico", "Tráfico por servicio", "line", c_count("Requests"), "servicio"),
        xy("ms-errores-tiempo", "Errores 5xx en el tiempo", "bar_stacked", c_count("Errores"), "servicio",
           kql="status_code >= 500"),
        xy("ms-latencia", "Latencia p95 por servicio", "line", c_p95(), "servicio"),
        dona("ms-status", "Respuestas por clase de status", "status_clase", c_count("Requests")),
        dona("ms-medios-pago", "Facturación por medio de pago", "medio_pago",
             c_metric("sum", "monto", "Monto", fmt(0)), kql='evento : "pago_aprobado"'),

        xy("ms-cpu", "CPU % por instancia", "line", c_metric("average", "cpu_pct", "CPU %", fmt(1, " %")),
           "instancia", data_view=DV_METRICAS),
        xy("ms-cola", "Cola de mensajes pendientes", "area", c_metric("max", "cola_pendientes", "Pendientes"),
           "servicio", data_view=DV_METRICAS),

        tabla("ms-tabla-servicios", "Resumen por servicio", {
            "srv": c_terms("servicio", "req", 10, "Servicio"),
            "req": c_count("Requests"),
            "avg": c_metric("average", "duracion_ms", "Latencia prom. (ms)", fmt(0)),
            "p95": c_p95(label="p95 (ms)"),
            "err": c_count("Errores 5xx", filtro="status_code >= 500"),
        }),
        barras_horizontales("ms-error-tipos", "Errores por tipo", "error_tipo", c_count("Errores"),
                            kql='nivel : "ERROR"', etiqueta="Tipo de error"),
        barras_horizontales("ms-endpoints-lentos", "Endpoints más lentos (promedio)", "endpoint",
                            c_metric("average", "duracion_ms", "Latencia prom. (ms)", fmt(0)),
                            etiqueta="Endpoint"),
    ]


def busqueda_errores():
    source = {"query": {"query": 'nivel : "ERROR"', "language": "kuery"}, "filter": [],
              "indexRefName": "kibanaSavedObjectMeta.searchSourceJSON.index"}
    return {
        "type": "search", "id": "ms-busqueda-errores",
        "attributes": {
            "title": "Últimos errores",
            "columns": ["servicio", "instancia", "endpoint", "status_code", "error_tipo", "mensaje", "duracion_ms"],
            "sort": [["@timestamp", "desc"]],
            "kibanaSavedObjectMeta": {"searchSourceJSON": json.dumps(source)},
        },
        "references": [{"type": "index-pattern", "id": DV_LOGS,
                        "name": "kibanaSavedObjectMeta.searchSourceJSON.index"}],
    }


TEXTO_AYUDA = """**Tienda online: monitoreo de microservicios.** Datos generados por los workers de `simulador/`.
Hacé clic en cualquier barra o porción para filtrar todo el tablero. Para provocar un incidente:
`docker compose exec worker-pagos sh -c "touch /tmp/incidente"` (y `"rm /tmp/incidente"` para terminarlo)."""


def dashboard(paneles_ids):
    # (id, tipo, x, y, ancho, alto). La grilla tiene 48 columnas de ancho.
    layout = [
        ("ms-kpi-requests", "lens", 0, 5, 12, 7), ("ms-kpi-errores", "lens", 12, 5, 12, 7),
        ("ms-kpi-p95", "lens", 24, 5, 12, 7), ("ms-kpi-facturacion", "lens", 36, 5, 12, 7),
        ("ms-trafico", "lens", 0, 12, 24, 13), ("ms-errores-tiempo", "lens", 24, 12, 24, 13),
        ("ms-latencia", "lens", 0, 25, 24, 13), ("ms-status", "lens", 24, 25, 12, 13),
        ("ms-medios-pago", "lens", 36, 25, 12, 13),
        ("ms-cpu", "lens", 0, 38, 24, 13), ("ms-cola", "lens", 24, 38, 24, 13),
        ("ms-tabla-servicios", "lens", 0, 51, 24, 13), ("ms-error-tipos", "lens", 24, 51, 12, 13),
        ("ms-endpoints-lentos", "lens", 36, 51, 12, 13),
        ("ms-busqueda-errores", "search", 0, 64, 48, 16),
    ]
    paneles = [{
        "type": "visualization", "panelIndex": "ayuda", "version": "8.9.0",
        "gridData": {"x": 0, "y": 0, "w": 48, "h": 5, "i": "ayuda"},
        "embeddableConfig": {"hidePanelTitles": True, "enhancements": {}, "savedVis": {
            "title": "", "description": "", "type": "markdown", "uiState": {},
            "params": {"fontSize": 12, "openLinksInNewTab": False, "markdown": TEXTO_AYUDA},
            "data": {"aggs": [], "searchSource": {"query": {"query": "", "language": "kuery"}, "filter": []}}}},
    }]
    referencias = []
    for i, (id_, tipo, x, y, w, h) in enumerate(layout, start=1):
        assert id_ in paneles_ids, id_
        p = f"p{i}"
        config = {"enhancements": {}}
        if id_.startswith("ms-kpi-"):
            config["hidePanelTitles"] = True  # la métrica ya muestra su propio título
        paneles.append({"type": tipo, "panelIndex": p, "version": "8.9.0", "panelRefName": f"panel_{p}",
                        "gridData": {"x": x, "y": y, "w": w, "h": h, "i": p}, "embeddableConfig": config})
        referencias.append({"name": f"{p}:panel_{p}", "type": tipo, "id": id_})

    controles = {
        "ctl-servicio": {"order": 0, "width": "medium", "grow": True, "type": "optionsListControl",
                         "explicitInput": {"id": "ctl-servicio", "fieldName": "servicio", "title": "Servicio",
                                           "enhancements": {}}},
        "ctl-instancia": {"order": 1, "width": "medium", "grow": True, "type": "optionsListControl",
                          "explicitInput": {"id": "ctl-instancia", "fieldName": "instancia", "title": "Instancia",
                                            "enhancements": {}}},
        "ctl-duracion": {"order": 2, "width": "medium", "grow": True, "type": "rangeSliderControl",
                         "explicitInput": {"id": "ctl-duracion", "fieldName": "duracion_ms", "title": "Duración (ms)",
                                           "enhancements": {}}},
    }
    referencias += [
        {"name": "controlGroup_ctl-servicio:optionsListDataView", "type": "index-pattern", "id": DV_LOGS},
        {"name": "controlGroup_ctl-instancia:optionsListDataView", "type": "index-pattern", "id": DV_LOGS},
        {"name": "controlGroup_ctl-duracion:rangeSliderDataView", "type": "index-pattern", "id": DV_LOGS},
    ]

    return {
        "type": "dashboard", "id": "ms-dashboard", **DASHBOARD_VERSION,
        "attributes": {
            "title": "Microservicios - Monitoreo",
            "description": "Tráfico, errores, latencia, recursos y negocio de los microservicios simulados",
            "version": 1,
            "timeRestore": True, "timeFrom": "now-1h", "timeTo": "now",
            "refreshInterval": {"pause": False, "value": 10000},
            "panelsJSON": json.dumps(paneles),
            "optionsJSON": json.dumps({"useMargins": True, "syncColors": True, "syncCursor": True,
                                       "syncTooltips": False, "hidePanelTitles": False}),
            "kibanaSavedObjectMeta": {"searchSourceJSON": json.dumps(
                {"query": {"query": "", "language": "kuery"}, "filter": []})},
            "controlGroupInput": {
                "chainingSystem": "HIERARCHICAL", "controlStyle": "oneLine", "showApplySelections": False,
                "ignoreParentSettingsJSON": json.dumps({"ignoreFilters": False, "ignoreQuery": False,
                                                        "ignoreTimerange": False, "ignoreValidations": False}),
                "panelsJSON": json.dumps(controles),
            },
        },
        "references": referencias,
    }


def saved_objects():
    objs = visualizaciones() + [busqueda_errores()]
    return objs + [dashboard({o["id"] for o in objs})]


def a_ndjson(objs):
    return "\n".join(json.dumps(o, ensure_ascii=False) for o in objs) + "\n"


if __name__ == "__main__":
    destino = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard-microservicios.ndjson")
    with open(destino, "w", encoding="utf-8") as f:
        f.write(a_ndjson(saved_objects()))
    print("Generado:", destino)
