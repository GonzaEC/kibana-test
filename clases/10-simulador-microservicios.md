# Clase 10: Monitorear microservicios (simulador)

**Objetivo:** usar Kibana como en un trabajo real. Hay una tienda online hecha de microservicios que generan datos sin parar, y vos tenés que monitorearla, detectar incidentes y encontrar la causa.

## 10.1 Qué se está simulando

En la carpeta [simulador/](../simulador) hay **workers**: pequeños programas en Python, cada uno en su propio contenedor de Docker, que se hacen pasar por un microservicio y mandan datos a Elasticsearch.

```
                         ┌────────────────────────┐
  worker-gateway  ─────► │                        │
  worker-pedidos  ─────► │     Elasticsearch      │ ◄──── Kibana: dashboard
  worker-pagos    ─────► │  ms-logs  ms-metricas  │       "Microservicios - Monitoreo"
  worker-inventario ───► │                        │
  worker-notificaciones► │                        │
                         └────────────────────────┘
```

| Microservicio | Instancias | Qué hace | Cómo se comporta |
|---|---|---|---|
| `api-gateway` | 2 | Puerta de entrada de la tienda | Mucho tráfico, rápido |
| `svc-pedidos` | 2 | Crea pedidos | Genera eventos `pedido_creado` con monto |
| `svc-pagos` | 2 | Cobra | El más lento; genera `pago_aprobado` y `pago_rechazado` |
| `svc-inventario` | 1 | Stock | Muy rápido |
| `svc-notificaciones` | 1 | Emails y push | Depende de proveedores externos |

Cada worker manda dos tipos de datos:

- **Logs** (índice `ms-logs`): un documento por request, con servicio, instancia, endpoint, status, duración, nivel, tipo de error y datos de negocio (monto, medio de pago).
- **Métricas** (índice `ms-metricas`): cada 10 segundos, el estado de cada instancia (CPU, memoria, conexiones y cola de mensajes pendientes).

**Incidentes:** cada tanto (más o menos cada 40 minutos por servicio) un servicio entra en incidente durante 2 a 5 minutos. Se vuelve hasta 10 veces más lento, devuelve muchos más errores 5xx, sube su CPU y se le acumula la cola. **Tu trabajo es detectarlo en el dashboard.**

## 10.2 Cómo se levanta

Viene incluido en el `docker-compose.yml`, así que alcanza con:

```bash
docker compose up -d
```

Qué pasa al arrancar, en este orden:

1. `simulador-setup` ([simulador/setup.py](../simulador/setup.py)) corre una sola vez y hace tres cosas:
   - Crea los **index templates**: el mapping que se aplica a `ms-logs` y `ms-metricas` cuando se crean.
   - Crea los **Data Views**.
   - Importa el **dashboard**, que está definido en código en [simulador/dashboard.py](../simulador/dashboard.py).
2. Los 5 workers ([simulador/worker.py](../simulador/worker.py)) arrancan. La primera vez generan **1 hora de historial** para que el dashboard no empiece vacío, y después siguen en tiempo real.

Ver qué está haciendo un worker:

```bash
docker logs -f lab-worker-pagos
```

Apagar solo los workers (Elasticsearch y Kibana siguen andando):

```bash
docker compose stop worker-gateway worker-pedidos worker-pagos worker-inventario worker-notificaciones
```

> Los workers generan unos 7 documentos por segundo, que son unos 600 mil por día. Si no los estás usando, apagalos.

## 10.3 Recorrido por el dashboard

Abrí **☰ → Dashboards → Microservicios - Monitoreo**, o entrá directo a <http://localhost:5601/app/dashboards#/view/ms-dashboard>. Se actualiza solo cada 10 segundos.

| Fila | Paneles | Pregunta que responde |
|---|---|---|
| Controles | Servicio, Instancia, Duración | Filtrar todo el tablero sin escribir KQL |
| KPIs | Requests, Errores 5xx, Latencia p95, Facturación | ¿Cómo estamos en general? |
| 2 | Tráfico por servicio, Errores 5xx en el tiempo | ¿Cuándo pasó algo y en qué servicio? |
| 3 | Latencia p95, Respuestas por status, Facturación por medio de pago | ¿Está lento? ¿Cuánto se vendió? |
| 4 | CPU por instancia, Cola pendiente | ¿Qué le pasa al servidor? (datos de `ms-metricas`) |
| 5 | Resumen por servicio, Errores por tipo, Endpoints más lentos | ¿Dónde está el problema? |
| 6 | Últimos errores | El detalle de cada error (búsqueda guardada) |

> **¿Qué es la latencia p95?** Es el tiempo por debajo del cual responde el 95 % de los requests. Se usa en lugar del promedio porque el promedio "esconde" a los requests más lentos, que son justamente los que notan los usuarios.

## 10.4 Práctica: provocar un incidente y encontrarlo

1. Abrí el dashboard y dejalo visible.
2. Provocá un incidente en pagos:

```bash
docker compose exec worker-pagos sh -c "touch /tmp/incidente"
```

3. Esperá 1 o 2 minutos y mirá el dashboard. Respondé:
   - ¿En qué paneles se nota primero?
   - En "Errores por tipo", ¿qué tipo de error aumentó?
   - En "CPU % por instancia", ¿qué instancias suben?
   - ¿Bajó la facturación por minuto?
4. Hacé clic en `svc-pagos` en cualquier gráfico. Todo el tablero queda filtrado a ese servicio.
5. Terminá el incidente:

```bash
docker compose exec worker-pagos sh -c "rm /tmp/incidente"
```

## 10.5 Investigar con Discover

Desde el dashboard, en el panel "Últimos errores", menú ⋯ → **Open in Discover**. Probá estos KQL con el Data View **Microservicios - Logs**:

| Quiero ver… | KQL |
|---|---|
| Timeouts de pagos | `servicio : "svc-pagos" and error_tipo : "timeout"` |
| Requests de más de 3 segundos | `duracion_ms > 3000` |
| Pagos rechazados | `evento : "pago_rechazado"` |
| Errores de una instancia | `instancia : "svc-pedidos-1" and nivel : "ERROR"` |
| Todos los requests de una misma operación | `trace_id : "<pegá un trace_id>"` |

## Ejercicios

1. **Agregá un panel propio** al dashboard (Edit → Create visualization): "Pedidos creados por provincia", un donut con el filtro `evento : "pedido_creado"`.
2. Agregá un panel **Memoria (MB) por instancia** con el Data View **Microservicios - Métricas**.
3. Esperá un incidente "natural" (o provocalo en otro servicio, por ejemplo `worker-inventario`) y escribí un mini informe de 3 líneas: qué servicio, desde qué hora, qué síntomas y qué tipo de error.
4. **Exportá** el dashboard (Stack Management → Saved Objects → seleccionarlo → Export) y compará el archivo con [simulador/dashboard-microservicios.ndjson](../simulador/dashboard-microservicios.ndjson).

<details><summary>Ver solución</summary>

1. Edit → Create visualization → Donut → Slice by: `provincia` → Metric: Count → barra KQL: `evento : "pedido_creado"` → Save and return → Save del dashboard.
2. Edit → Create visualization → elegí el Data View *Microservicios - Métricas* arriba a la izquierda → Line → Horizontal: `@timestamp`, Vertical: Average de `memoria_mb`, Breakdown: `instancia`.
3. Ejemplo: "svc-inventario en incidente desde las 13:20. La latencia p95 subió de 60 ms a 500 ms y aparecieron errores `db_conexion` y `cache`. La CPU de svc-inventario-1 pasó del 20 % al 70 %".
4. Es el mismo formato: un JSON por línea con cada visualización (`lens`), la búsqueda (`search`) y el dashboard. Los dashboards se pueden guardar en git y copiar de un Kibana a otro.

</details>

## Repaso

- ¿Por qué hay dos índices (`ms-logs` y `ms-metricas`) y no uno solo?
- ¿Qué ventaja tiene usar la latencia p95 en vez del promedio?
- ¿Qué es un index template y por qué el setup lo crea antes de que arranquen los workers?
