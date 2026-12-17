# Clase 8: Cómo llegan los datos en la vida real

**Objetivo:** conocer, a alto nivel, las formas de mandar datos a Elasticsearch en un sistema real.

En el lab mandamos datos con un script (`Invoke-RestMethod` → API REST). En la vida real casi nunca se hace así: se usan herramientas que ya resuelven reintentos, formato y volumen.

## 8.1 Las opciones

```
                              ┌─────────────────┐
  Archivos de log ──────────► │ Filebeat /      │ ─┐
  Métricas de servidor ─────► │ Elastic Agent   │  │
                              └─────────────────┘  │
                                                    ├──► (Ingest pipeline) ──► Elasticsearch
  Varias fuentes, transformar ► Logstash ──────────┤
                                                    │
  Tu código (.NET, Java…) ───► Librería de logging ─┘
                               (Serilog, log4j…)
```

| Herramienta | Cuándo se usa | Ejemplo |
|---|---|---|
| **Elastic Agent** | La opción recomendada hoy. Un solo agente por servidor, administrado desde Kibana (*Fleet*). | Logs de IIS, Nginx, Windows Event Log, métricas de CPU |
| **Beats** (Filebeat, Metricbeat…) | La forma "clásica", un programa por tipo de dato | Filebeat lee `C:\app\logs\*.log` |
| **Logstash** | Transformaciones complejas o muchas fuentes (bases de datos, colas como Kafka) | Leer de SQL Server cada 5 minutos |
| **Librería en la app** | La app escribe directo a Elasticsearch | Serilog con sink de Elasticsearch en .NET |
| **API REST** | Integraciones a medida, scripts | Nuestro `cargar-datos.ps1` |

## 8.2 Ingest pipelines

Antes de guardar, Elasticsearch puede **transformar** cada documento con un *ingest pipeline*: separar un texto en campos, convertir tipos, agregar la ubicación a partir de una IP, borrar campos sensibles…

Probalo en Dev Tools. Un pipeline que agrega un campo `categoria` según el status:

```
PUT _ingest/pipeline/clasificar-status
{
  "processors": [
    { "set": { "field": "categoria", "value": "error",  "if": "ctx.status_code >= 500" } },
    { "set": { "field": "categoria", "value": "cliente", "if": "ctx.status_code >= 400 && ctx.status_code < 500" } },
    { "set": { "field": "categoria", "value": "ok",     "if": "ctx.status_code < 400" } }
  ]
}
```

Probalo sin guardar nada (`_simulate`):

```
POST _ingest/pipeline/clasificar-status/_simulate
{
  "docs": [
    { "_source": { "status_code": 500 } },
    { "_source": { "status_code": 404 } },
    { "_source": { "status_code": 200 } }
  ]
}
```

Usalo al guardar un documento:

```
POST app-logs/_doc?pipeline=clasificar-status
{ "@timestamp": "2026-11-12T10:00:00Z", "nivel": "ERROR", "status_code": 503, "mensaje": "Prueba pipeline" }
```

## 8.3 Datos que crecen todos los días

Los logs crecen sin parar. Para eso existen:

- **Data streams:** un nombre (`logs-app-default`) que por detrás crea índices nuevos automáticamente (*rollover*). Es lo que usa Elastic Agent.
- **ILM (Index Lifecycle Management):** reglas del tipo "después de 30 días, borrá los datos". Se configuran en ☰ → **Stack Management → Index Lifecycle Policies**.

Por eso en la Clase 4 los Data Views con comodín (`logs-*`) son tan comunes: abarcan todos esos índices.

## 8.4 Ejemplo: Filebeat leyendo un archivo de log (solo lectura)

Así se ve una configuración `filebeat.yml` mínima. No hace falta instalarlo para el curso:

```yaml
filebeat.inputs:
  - type: filestream
    id: mi-app
    paths:
      - C:\miapp\logs\*.log

output.elasticsearch:
  hosts: ["http://localhost:9200"]
  index: "mi-app-%{+yyyy.MM.dd}"

setup.template.name: "mi-app"
setup.template.pattern: "mi-app-*"
```

Fijate que es el mismo patrón de siempre: **a qué Elasticsearch** mandar y **a qué índice**.

## 8.5 Integraciones desde Kibana

☰ → **Management → Integrations**. Hay cientos de integraciones listas (AWS, Azure, IIS, SQL Server, Kubernetes…). Cada una trae:

- Cómo instalar el agente.
- Los ingest pipelines para entender los datos.
- **Dashboards ya armados.**

Explorá la integración **IIS** o **System** y mirá los dashboards que incluye (pestaña *Assets*).

## Ejercicios

1. Con `_simulate`, probá el pipeline con un documento sin `status_code`. ¿Qué pasa?
2. Si tu app .NET escribe logs en archivos, ¿qué opción usarías para mandarlos a Elasticsearch?
3. ¿Qué herramienta usarías para traer cada 10 minutos datos de una tabla de SQL Server?

<details><summary>Ver solución</summary>

1. Falla: la condición `ctx.status_code >= 500` no puede comparar un valor nulo. Se resuelve con `ctx.status_code != null && ...` o con el parámetro `ignore_failure`.
2. Elastic Agent (o Filebeat) leyendo la carpeta de logs. Si podés tocar el código, otra opción es Serilog con el sink de Elasticsearch.
3. Logstash, con el input `jdbc` y un `schedule`.

</details>

## Repaso

- Nombrá tres formas de mandar datos a Elasticsearch.
- ¿Para qué sirve un ingest pipeline?
- ¿Qué problema resuelven los data streams e ILM?
