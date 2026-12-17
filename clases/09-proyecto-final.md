# Clase 9: Proyecto final

**Objetivo:** hacer el recorrido completo solo, de los datos al dashboard, con un caso nuevo: **ventas de una tienda online**.

## Consigna

### Parte 1: Datos (Elasticsearch)

1. Creá el índice `ventas` con este mapping:

| Campo | Tipo |
|---|---|
| `@timestamp` | date |
| `producto` | keyword |
| `categoria` | keyword |
| `cantidad` | integer |
| `precio_unitario` | float |
| `total` | float |
| `medio_pago` | keyword (`tarjeta`, `transferencia`, `efectivo`) |
| `provincia` | keyword |
| `vendedor` | keyword |

2. Cargá **al menos 15 ventas** con `_bulk`, de distintos días de la última semana. (Opcional: adaptá `scripts/cargar-datos.ps1` para generar 300.)

### Parte 2: Configuración (Kibana)

3. Creá el Data View **Ventas** sobre el índice `ventas` con `@timestamp` como campo de tiempo.

### Parte 3: Exploración (Discover)

4. Encontrá con KQL las ventas con `total` mayor a 100000 pagadas con tarjeta. Guardá la búsqueda como `Ventas grandes con tarjeta`.

### Parte 4: Reporte (Lens + Dashboard)

5. Armá el dashboard **Ventas – Resumen** con:
   - Métrica: **facturación total** (Sum de `total`).
   - Métrica: **ticket promedio** (Average de `total`).
   - Barras en el tiempo: facturación por día.
   - Ranking: top 5 productos por facturación.
   - Donut: ventas por medio de pago.
   - Tabla: facturación por vendedor.
   - Control: Options list por `provincia`.
   - La búsqueda guardada del punto 4.
6. Compartí el link del dashboard filtrado por una provincia.

<details><summary>Ver ayuda para las partes 1 y 2</summary>

```
PUT ventas
{
  "mappings": {
    "properties": {
      "@timestamp":      { "type": "date" },
      "producto":        { "type": "keyword" },
      "categoria":       { "type": "keyword" },
      "cantidad":        { "type": "integer" },
      "precio_unitario": { "type": "float" },
      "total":           { "type": "float" },
      "medio_pago":      { "type": "keyword" },
      "provincia":       { "type": "keyword" },
      "vendedor":        { "type": "keyword" }
    }
  }
}

POST ventas/_bulk
{ "index": {} }
{ "@timestamp": "2026-11-11T10:30:00Z", "producto": "Notebook 14", "categoria": "computadoras", "cantidad": 1, "precio_unitario": 950000, "total": 950000, "medio_pago": "tarjeta", "provincia": "Buenos Aires", "vendedor": "ana" }
{ "index": {} }
{ "@timestamp": "2026-11-10T16:05:00Z", "producto": "Mouse inalambrico", "categoria": "perifericos", "cantidad": 3, "precio_unitario": 15000, "total": 45000, "medio_pago": "efectivo", "provincia": "Cordoba", "vendedor": "bruno" }
```

**Ojo:** en los documentos van fechas reales (`"2026-11-11T10:30:00Z"`). Expresiones como `"now-1d"` solo sirven en las **búsquedas**, no al guardar. Si tus fechas quedan fuera de "Last 7 days", ampliá el rango en Kibana.

Data View: Stack Management → Data Views → Create → Name `Ventas`, Index pattern `ventas`, Timestamp field `@timestamp`.

</details>

## Autoevaluación

Respondé sin mirar las clases. Si dudás en alguna, volvé a la clase indicada.

| # | Pregunta | Clase |
|---|---|---|
| 1 | ¿Qué diferencia hay entre Elasticsearch y Kibana? ¿Dónde se guardan los datos? | 1 |
| 2 | ¿Qué es un índice, un documento y un mapping? | 2 |
| 3 | ¿Cuándo un campo debe ser `keyword` y cuándo `text`? | 2 |
| 4 | ¿Qué es una agregación y qué relación tiene con los gráficos de Kibana? | 3 |
| 5 | ¿Qué línea de `kibana.yml` conecta Kibana con Elasticsearch? | 4 |
| 6 | ¿Qué es un Data View y por qué hace falta? | 4 |
| 7 | ¿Qué es KQL? Escribí una consulta con `and` y un rango. | 5 |
| 8 | ¿Dónde se diseñan los gráficos? ¿Qué gráfico usarías para un ranking? | 6 |
| 9 | ¿Dónde se ven los dashboards y cómo se comparten? | 7 |
| 10 | Nombrá tres formas de mandar datos a Elasticsearch en un sistema real. | 8 |

## Resumen para presentar la tarea

1. **Cómo registra info Elasticsearch:** las aplicaciones mandan **documentos JSON** por HTTP (directo o con Elastic Agent, Beats, Logstash o una librería de logging) a un **índice**. Elasticsearch los guarda según su **mapping** y arma un **índice invertido** que permite buscar y agregar en milisegundos.
2. **Cómo se configura Kibana para accederlo:** en `kibana.yml`, con `elasticsearch.hosts` más las credenciales y certificados. Después, en la web de Kibana, se crea un **Data View** por cada índice o patrón de índices que se quiera explorar.
3. **Dónde se diseñan los reportes:** en la **web** de Kibana (no hay app de escritorio): **Discover** para explorar, **Lens** para diseñar visualizaciones y **Dashboards** para armar el tablero.
4. **Dónde se ven los reportes:** en la **web** de Kibana, en **Dashboards**, con filtros interactivos y auto-refresh. Se comparten por link o iframe, o en PDF/PNG y reportes por mail (estos últimos con licencia paga).

## Limpieza

Para borrar todo lo del curso y empezar de nuevo:

```bash
docker compose down -v
```
