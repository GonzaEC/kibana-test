# Clase 2: Elasticsearch, cómo guarda la información

**Objetivo:** entender índices, documentos y mapping, y aprender a crear, leer, modificar y borrar datos.

Todo lo de esta clase se hace en **Kibana → ☰ → Management → Dev Tools**.

## 2.1 Conceptos

| Elasticsearch | Base de datos SQL (aproximado) |
|---|---|
| **Índice** | Tabla |
| **Documento** (JSON) | Fila |
| **Campo** | Columna |
| **Mapping** | Esquema (tipos de cada columna) |
| **`_id`** | Clave primaria |

Un documento de nuestro índice `app-logs` se ve así:

```json
{
  "@timestamp": "2026-11-10T13:05:00Z",
  "nivel": "ERROR",
  "servicio": "api-pagos",
  "endpoint": "/checkout",
  "metodo": "POST",
  "status_code": 500,
  "duracion_ms": 1840,
  "usuario": "carla",
  "pais": "AR",
  "mensaje": "Request /checkout respondio 500"
}
```

## 2.2 ¿Por qué es tan rápido? El índice invertido

Cuando llega un documento, Elasticsearch no lo guarda solo "como está": arma un **índice invertido**, igual al índice alfabético al final de un libro:

| Palabra | Aparece en documentos |
|---|---|
| `checkout` | 3, 8, 15, 22 |
| `respondio` | 1, 2, 3, 4, … |
| `500` | 8, 22 |

Para buscar "checkout" no recorre todos los documentos: va directo a la lista. Por eso puede buscar en millones de registros en milisegundos.

## 2.3 Tipos de campo más usados

| Tipo | Para qué | Ejemplo |
|---|---|---|
| `keyword` | Valores exactos: filtrar, agrupar, ordenar | `nivel`, `pais`, `servicio` |
| `text` | Texto libre: se separa en palabras para buscar | `mensaje` |
| `integer`, `long`, `float` | Números: sumar, promediar, rangos | `duracion_ms` |
| `date` | Fechas: filtros por tiempo, histogramas | `@timestamp` |
| `boolean` | Verdadero / falso | `activo` |
| `ip`, `geo_point` | Direcciones IP, coordenadas | `cliente_ip` |

> **Regla práctica:** si vas a **agrupar** por un campo en un gráfico (ej. "errores por servicio"), tiene que ser `keyword`. Si vas a **buscar palabras** dentro de él, `text`.

Mirá el mapping que creó el script:

```
GET app-logs/_mapping
```

## 2.4 Crear, leer, modificar y borrar (CRUD)

### Crear un índice nuevo para practicar

```
PUT clase2-productos
{
  "mappings": {
    "properties": {
      "nombre":    { "type": "text" },
      "categoria": { "type": "keyword" },
      "precio":    { "type": "float" },
      "stock":     { "type": "integer" },
      "alta":      { "type": "date" }
    }
  }
}
```

### Agregar documentos

Con id automático:

```
POST clase2-productos/_doc
{ "nombre": "Mouse inalambrico", "categoria": "perifericos", "precio": 15000, "stock": 40, "alta": "2026-11-01" }
```

Con id elegido por vos:

```
PUT clase2-productos/_doc/1
{ "nombre": "Teclado mecanico", "categoria": "perifericos", "precio": 65000, "stock": 12, "alta": "2026-10-15" }
```

Varios de una vez (`_bulk`, cada documento en una línea):

```
POST clase2-productos/_bulk
{ "index": { "_id": "2" } }
{ "nombre": "Monitor 24 pulgadas", "categoria": "monitores", "precio": 210000, "stock": 5, "alta": "2026-09-20" }
{ "index": { "_id": "3" } }
{ "nombre": "Notebook 14", "categoria": "computadoras", "precio": 950000, "stock": 3, "alta": "2026-11-05" }
```

### Leer

```
GET clase2-productos/_doc/1
GET clase2-productos/_search
GET clase2-productos/_count
```

### Modificar

```
POST clase2-productos/_update/1
{ "doc": { "stock": 10 } }
```

### Borrar

```
DELETE clase2-productos/_doc/2
```

## 2.5 ¿Qué pasa si no defino el mapping?

Elasticsearch lo **adivina** con el primer documento (*dynamic mapping*):

```
POST clase2-sin-mapping/_doc
{ "cliente": "ACME", "monto": 1500, "fecha": "2026-11-12" }

GET clase2-sin-mapping/_mapping
```

Vas a ver que `cliente` quedó como `text` **y además** `cliente.keyword`. Es práctico para empezar, pero en producción conviene definir el mapping a mano para no tener sorpresas (por ejemplo, un número que llega como texto).

> Un campo **no se puede cambiar de tipo** una vez creado. Hay que crear un índice nuevo y copiar los datos (`_reindex`).

## Ejercicios

1. Agregá a `clase2-productos` dos productos más de la categoría `perifericos`.
2. Cambiá el precio del producto `1` a 70000.
3. ¿Cuántos documentos hay en `app-logs`? Usá `_count`.
4. Intentá guardar en `clase2-productos` un documento con `"precio": "caro"`. ¿Qué pasa y por qué?

<details><summary>Ver solución</summary>

```
POST clase2-productos/_bulk
{ "index": {} }
{ "nombre": "Auriculares", "categoria": "perifericos", "precio": 30000, "stock": 25, "alta": "2026-11-10" }
{ "index": {} }
{ "nombre": "Webcam HD", "categoria": "perifericos", "precio": 45000, "stock": 8, "alta": "2026-11-11" }

POST clase2-productos/_update/1
{ "doc": { "precio": 70000 } }

GET app-logs/_count
```

4. Da error `document_parsing_exception`: el campo `precio` es `float` y "caro" no es un número. El mapping protege la calidad de los datos.

</details>

## Repaso

- ¿Qué diferencia hay entre `keyword` y `text`?
- ¿Para qué sirve `_bulk`?
- ¿Se puede cambiar el tipo de un campo existente?
