# Lab: Kibana Hello World

Objetivo (alto vuelo):

1. Cómo registra info Elasticsearch
2. Cómo se configura Kibana para accederlo
3. Dónde (app, web) se diseñan los reportes de Kibana
4. Dónde se ven los reportes de Kibana

---

## 0. Levantar el laboratorio

Requisito: Docker Desktop abierto (ícono de la ballena en verde).

```bash
docker compose up -d
```

Esperá ~1-2 minutos y verificá:

- Elasticsearch: <http://localhost:9200> → muestra un JSON con `"tagline" : "You Know, for Search"`
- Kibana: <http://localhost:5601> → abre la web de Kibana

Cargar datos de ejemplo:

```bash
powershell -ExecutionPolicy Bypass -File scripts\cargar-datos.ps1
```

Para apagar: `docker compose down` (los datos quedan). Para borrar todo: `docker compose down -v`.

### El mapa mental

```
 Tu app / script  ──(HTTP + JSON)──►  Elasticsearch :9200  ◄──(consulta)──  Kibana :5601  ◄── Navegador
 (produce datos)                      (guarda e indexa)                     (web de reportes)
```

- **Elasticsearch** = base de datos de documentos JSON, optimizada para buscar y agregar. No tiene interfaz gráfica: se habla por API REST.
- **Kibana** = aplicación **web** que se conecta a Elasticsearch. Ahí se exploran datos, se diseñan y se ven los reportes. No hay app de escritorio: todo es desde el navegador.

---

## 1. Cómo registra info Elasticsearch

| Concepto Elastic | Equivalente SQL aproximado |
|---|---|
| Índice (`app-logs`) | Tabla |
| Documento (JSON) | Fila |
| Campo (`status_code`) | Columna |
| Mapping | Esquema / tipos de columnas |
| `_id` | Clave primaria |

Elasticsearch recibe documentos JSON por HTTP. Mirá [scripts/cargar-datos.ps1](scripts/cargar-datos.ps1): crea el índice con su mapping y carga 500 documentos con la API `_bulk`.

**Probalo a mano** en Kibana → menú ☰ → **Management → Dev Tools** (consola para hablar con Elasticsearch):

```
# Insertar un documento
POST app-logs/_doc
{
  "@timestamp": "2026-11-10T12:00:00Z",
  "nivel": "INFO",
  "servicio": "hola-mundo",
  "endpoint": "/hello",
  "status_code": 200,
  "duracion_ms": 42,
  "mensaje": "Hello World desde Dev Tools"
}

# Buscar por texto
GET app-logs/_search
{ "query": { "match": { "mensaje": "hello" } } }

# Ver el esquema
GET app-logs/_mapping

# Una agregacion (lo que Kibana hace por detras en cada grafico)
GET app-logs/_search
{
  "size": 0,
  "aggs": { "por_nivel": { "terms": { "field": "nivel" } } }
}
```

Puntos clave:

- **Tipo `keyword`** = valor exacto (filtrar, agrupar). **Tipo `text`** = se analiza palabra por palabra (búsqueda full-text).
- Cada documento se indexa al llegar (índice invertido) → por eso las búsquedas son rápidas.
- **En la vida real** las apps no escriben "a mano": usan agentes como **Filebeat / Elastic Agent / Logstash** que leen logs y los mandan, o librerías de logging (Serilog, log4j, etc.) con un "sink" a Elasticsearch.

**Tiempo real:** dejá corriendo el simulador y mirá cómo llegan los datos:

```bash
powershell -ExecutionPolicy Bypass -File scripts\simular-app.ps1
```

---

## 2. Cómo se configura Kibana para accederlo

Hay **dos niveles**:

**a) Conexión (archivo `kibana.yml`)** → [kibana/kibana.yml](kibana/kibana.yml)

```yaml
elasticsearch.hosts: ["http://elasticsearch:9200"]
```

Eso es lo mínimo. En producción además van usuario/clave (`elasticsearch.username`/`password` o service token) y certificados TLS. En Elastic Cloud esto ya viene configurado.

**b) Qué datos ver (Data Views)** → Kibana no "ve" un índice hasta que le creás un **Data View** (antes se llamaba *Index Pattern*):

- ☰ → **Stack Management → Data Views**
- El script ya creó `App Logs` (patrón `app-logs`, campo de tiempo `@timestamp`).
- Ejercicio: creá uno vos con patrón `app-*` (el `*` agrupa varios índices, ej. uno por día).

---

## 3. Dónde se diseñan los reportes

Todo en la **web de Kibana** (http://localhost:5601):

| Herramienta | Menú | Para qué |
|---|---|---|
| **Discover** | ☰ → Analytics → Discover | Explorar documentos crudos, filtrar, buscar (KQL). Se puede guardar como "búsqueda". |
| **Lens** (visualizaciones) | ☰ → Analytics → Visualize Library → Create → Lens | Diseñar gráficos arrastrando campos. Es el editor principal. |
| **Dashboards** | ☰ → Analytics → Dashboards | Armar el tablero juntando visualizaciones. |
| Canvas / Maps | ☰ → Analytics | Reportes tipo "infografía" y mapas (avanzado). |

### Ejercicio guiado: tu primer dashboard

1. **Discover**: elegí el Data View *App Logs*, rango "Last 7 days". Escribí en la barra KQL: `nivel : "ERROR"`. Ves solo los errores.
2. **Dashboards → Create dashboard → Create visualization** (abre Lens):
   - Gráfico 1 — *Requests en el tiempo*: arrastrá `@timestamp` al centro. Tipo: barras. Breakdown por `nivel`.
   - Gráfico 2 — *Errores por servicio*: tipo barras horizontales, eje vertical `servicio`, filtro `status_code >= 500`.
   - Gráfico 3 — *Duración promedio*: tipo **Metric**, campo `duracion_ms`, función *Average*.
   - Gráfico 4 — *Requests por país*: tipo **Pie/Donut**, slice by `pais`.
   - Cada vez: **Save and return**.
3. Guardá el dashboard como **"Hello World - App Logs"**.

---

## 4. Dónde se ven los reportes

- **Dashboards** (☰ → Dashboards): lista de tableros guardados. Se abren en el navegador, con filtros interactivos (clic en una barra = filtra todo el tablero) y selector de tiempo.
- **Auto-refresh**: en el selector de tiempo → *Refresh every 5 seconds*. Con `simular-app.ps1` corriendo vas a ver los datos moverse en vivo.
- **Compartir**: botón **Share** → link directo, embed (iframe) o export PDF/PNG.
  - Nota: PDF/PNG y reportes programados por mail requieren licencia paga (o el trial de 30 días: ☰ → Stack Management → License Management). En la licencia gratuita podés exportar CSV desde Discover.
- **Kibana Spaces**: separar dashboards por equipo/cliente (Stack Management → Spaces).

---

## Atajo: datos de ejemplo de Elastic

Kibana trae datasets con dashboards ya hechos, ideales para ver qué se puede lograr:
Home → **Try sample data** → *Sample web logs* / *Sample eCommerce orders* / *Sample flight data* → **Add data** → **View data**.

## Resumen en una línea por pregunta

1. **Registro**: las apps mandan documentos JSON por HTTP (directo o vía Beats/Logstash) a un **índice**; Elasticsearch los indexa según su **mapping**.
2. **Configuración**: `kibana.yml` → `elasticsearch.hosts` (+ credenciales); y en la UI se crea un **Data View** por índice.
3. **Diseño**: en la **web** de Kibana — Discover (explorar), Lens (visualizaciones), Dashboards (armado).
4. **Visualización**: en la **web** de Kibana → Dashboards (o compartidos por link/embed/PDF).
