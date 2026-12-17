# Clase 3: Buscar y agregar

**Objetivo:** hacer búsquedas y resúmenes con la API de Elasticsearch (Query DSL), y entender que **cada gráfico de Kibana es una de estas consultas por detrás**.

Todo se ejecuta en **Dev Tools**.

## 3.1 Estructura de una búsqueda

```
GET app-logs/_search
{
  "query": { ... },    ← QUÉ documentos (filtro)
  "aggs":  { ... },    ← CÓMO resumirlos (agrupar, contar, promediar)
  "size": 10,          ← cuántos documentos devolver (0 = solo el resumen)
  "sort": [ ... ]      ← orden
}
```

## 3.2 Búsquedas (`query`)

Texto libre (campo `text`):

```
GET app-logs/_search
{ "query": { "match": { "mensaje": "checkout" } } }
```

Valor exacto (campo `keyword` o número):

```
GET app-logs/_search
{ "query": { "term": { "nivel": "ERROR" } } }
```

Rango (números o fechas):

```
GET app-logs/_search
{ "query": { "range": { "duracion_ms": { "gte": 1000 } } } }
```

```
GET app-logs/_search
{ "query": { "range": { "@timestamp": { "gte": "now-24h" } } } }
```

Combinar condiciones (`bool`):

```
GET app-logs/_search
{
  "query": {
    "bool": {
      "filter": [
        { "term":  { "servicio": "api-pagos" } },
        { "range": { "status_code": { "gte": 500 } } }
      ],
      "must_not": [
        { "term": { "pais": "ES" } }
      ]
    }
  }
}
```

| Parte del `bool` | Significa |
|---|---|
| `must` | Debe cumplirse (y afecta la relevancia) |
| `filter` | Debe cumplirse (más rápido, sin relevancia) |
| `should` | Suma puntos si se cumple ("o") |
| `must_not` | No debe cumplirse |

## 3.3 Agregaciones (`aggs`): el corazón de los reportes

**Contar por categoría** (barras, torta):

```
GET app-logs/_search
{
  "size": 0,
  "aggs": {
    "por_nivel": { "terms": { "field": "nivel" } }
  }
}
```

**Métricas** (los números grandes de un dashboard):

```
GET app-logs/_search
{
  "size": 0,
  "aggs": {
    "promedio_ms": { "avg": { "field": "duracion_ms" } },
    "maximo_ms":   { "max": { "field": "duracion_ms" } },
    "usuarios":    { "cardinality": { "field": "usuario" } }
  }
}
```

**Por tiempo** (gráfico de línea o barras en el tiempo):

```
GET app-logs/_search
{
  "size": 0,
  "aggs": {
    "por_dia": { "date_histogram": { "field": "@timestamp", "calendar_interval": "day" } }
  }
}
```

**Anidadas** (agrupar y, dentro de cada grupo, calcular algo):

```
GET app-logs/_search
{
  "size": 0,
  "aggs": {
    "por_servicio": {
      "terms": { "field": "servicio" },
      "aggs": {
        "promedio_ms": { "avg": { "field": "duracion_ms" } }
      }
    }
  }
}
```

## 3.4 Conexión con Kibana

| Agregación | Gráfico de Kibana equivalente |
|---|---|
| `terms` | Barras, torta, tabla "Top values" |
| `date_histogram` | Línea / barras en el tiempo |
| `avg`, `sum`, `max`, `cardinality` | Métrica (número grande) |
| `terms` + métrica anidada | Barras con promedio por categoría |

> **Truco:** en cualquier gráfico de Kibana podés ver la consulta real. En Lens: menú **⋯ → Inspect → Requests → Request**. Es la mejor forma de aprender Query DSL.

## 3.5 Bonus: ES|QL

Desde la versión 8.11 hay un lenguaje tipo SQL con "tuberías", más fácil de leer:

```
POST _query?format=txt
{
  "query": "FROM app-logs | WHERE nivel == \"ERROR\" | STATS cantidad = COUNT(*) BY servicio | SORT cantidad DESC"
}
```

En Discover también podés usarlo con el botón **Try ES|QL**.

## Ejercicios

1. Traé los logs del endpoint `/login` que tardaron más de 500 ms.
2. ¿Cuántos requests hubo por país?
3. ¿Cuál es la duración promedio por endpoint?
4. ¿Cuántos errores (nivel `ERROR`) hubo por día?

<details><summary>Ver solución</summary>

```
GET app-logs/_search
{
  "query": { "bool": { "filter": [
    { "term":  { "endpoint": "/login" } },
    { "range": { "duracion_ms": { "gt": 500 } } }
  ] } }
}

GET app-logs/_search
{ "size": 0, "aggs": { "por_pais": { "terms": { "field": "pais" } } } }

GET app-logs/_search
{ "size": 0, "aggs": { "por_endpoint": {
  "terms": { "field": "endpoint" },
  "aggs": { "prom": { "avg": { "field": "duracion_ms" } } }
} } }

GET app-logs/_search
{
  "size": 0,
  "query": { "term": { "nivel": "ERROR" } },
  "aggs": { "por_dia": { "date_histogram": { "field": "@timestamp", "calendar_interval": "day" } } }
}
```

</details>

## Repaso

- ¿Qué parte de la consulta filtra y qué parte resume?
- ¿Para qué sirve `"size": 0`?
- ¿Cómo ves la consulta que hace un gráfico de Kibana?
