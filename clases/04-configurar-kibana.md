# Clase 4: Configurar Kibana

**Objetivo:** saber cómo se conecta Kibana a Elasticsearch y cómo se le indica qué datos mostrar.

La configuración tiene **dos niveles**:

| Nivel | Dónde | Qué define |
|---|---|---|
| 1. Conexión | Archivo `kibana.yml` (en el servidor) | **A qué** Elasticsearch se conecta y con qué credenciales |
| 2. Datos | La web de Kibana (Data Views) | **Qué índices** se pueden explorar y graficar |

## 4.1 Nivel 1: `kibana.yml`

Es el archivo de configuración de Kibana. En el lab está en [kibana/kibana.yml](../kibana/kibana.yml) y Docker lo monta dentro del contenedor.

Lo mínimo:

```yaml
server.host: "0.0.0.0"                              # en qué interfaz escucha Kibana
server.port: 5601                                   # en qué puerto
elasticsearch.hosts: ["http://elasticsearch:9200"]  # A QUÉ Elasticsearch se conecta
```

En un entorno real, con seguridad activada, se agrega:

```yaml
elasticsearch.hosts: ["https://es01.miempresa.com:9200"]
elasticsearch.serviceAccountToken: "AAEAAWVsYXN0aWM..."     # o username/password
elasticsearch.ssl.certificateAuthorities: ["/etc/kibana/certs/ca.crt"]
server.publicBaseUrl: "https://kibana.miempresa.com"
```

Otras opciones frecuentes:

| Opción | Para qué |
|---|---|
| `server.basePath` | Publicar Kibana bajo una ruta (ej. `/kibana`) detrás de un proxy |
| `i18n.locale` | Idioma de la interfaz (inglés, japonés, chino, francés…; español no está disponible) |
| `xpack.encryptedSavedObjects.encryptionKey` | Clave para cifrar datos sensibles (necesaria para alertas y reportes) |
| `logging.*` | Nivel de logs de Kibana |

> **Cada cambio en `kibana.yml` requiere reiniciar Kibana.** En el lab: `docker restart lab-kibana`.

### Variante: Docker con variables de entorno

En vez de montar el archivo, también se puede configurar con variables:

```yaml
environment:
  - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
```

### Variante: Elastic Cloud

En Elastic Cloud no se toca `kibana.yml`: la conexión viene hecha. Algunas opciones se cambian desde la consola de Elastic Cloud ("Edit deployment → Kibana user settings").

## 4.2 Práctica: verificar la conexión

1. Mirá el estado de Kibana: <http://localhost:5601/api/status>. Buscá `"level":"available"`.
2. Mirá los logs de arranque, donde se ve la conexión a Elasticsearch:

```bash
docker logs lab-kibana --tail 30
```

3. **Rompé la conexión a propósito:** en `kibana/kibana.yml` cambiá el puerto a `9999`, reiniciá Kibana y abrí <http://localhost:5601>. Vas a ver "Kibana server is not ready yet". Mirá los logs para ver el error y después **volvé a poner `9200`** y reiniciá.

```bash
docker restart lab-kibana
```

## 4.3 Nivel 2: Data Views

Kibana no "ve" un índice hasta que le creás un **Data View** (antes se llamaba *Index Pattern*). Un Data View dice:

- **Qué índices** incluir. Acepta comodines: `app-logs`, `app-*`, `logs-2026.11.*`.
- **Cuál es el campo de tiempo** (en nuestro caso `@timestamp`). Esto habilita el selector de fechas.

El script de carga ya creó **App Logs**. Ahora creá uno vos:

1. ☰ → **Stack Management → Data Views → Create data view**.
2. Name: `Productos`. Index pattern: `clase2-productos` (de la Clase 2).
3. Timestamp field: `alta`.
4. **Save data view to Kibana**.

### Campos calculados (runtime fields)

Un Data View puede tener campos que no existen en el índice y se calculan al consultar. Ejemplo:

1. Abrí el Data View **App Logs → Add field**.
2. Name: `es_lento`. Type: `Keyword`. Activá **Set value** y pegá:

```painless
if (doc['duracion_ms'].value > 1000) { emit('lento'); } else { emit('normal'); }
```

3. Guardalo. Ahora `es_lento` aparece en Discover y en Lens como cualquier otro campo.

## 4.4 Spaces: separar por equipo

Un **Space** es como una "carpeta" de Kibana con sus propios dashboards y data views. Sirve para separar por equipo o cliente.

1. ☰ → **Stack Management → Spaces → Create space**.
2. Name: `Equipo Pagos`.
3. Cambiá de space con el ícono de arriba a la izquierda. Vas a ver que está vacío: los Data Views y dashboards son de cada space.

> Con la seguridad activada, se combinan Spaces con **roles** para decidir quién ve qué.

## 4.5 ¿Dónde guarda Kibana todo esto?

Los Data Views, dashboards y visualizaciones son **saved objects**. Kibana los guarda en índices internos de Elasticsearch (empiezan con `.kibana`). Se pueden exportar e importar en **Stack Management → Saved Objects**, por ejemplo para pasar un dashboard de testing a producción.

## Ejercicios

1. Creá un Data View `app-*`. ¿Qué índices incluye?
2. ¿Qué pasa en Discover si un Data View no tiene campo de tiempo?
3. Exportá el Data View **App Logs** desde Saved Objects. ¿Qué tipo de archivo se descarga?

<details><summary>Ver solución</summary>

1. Incluye `app-logs`. Si después creás `app-ventas`, también entraría automáticamente.
2. No aparece el selector de fechas ni el histograma: se ven todos los documentos sin filtro de tiempo.
3. Un archivo `.ndjson` (un JSON por línea) que se puede importar en otro Kibana.

</details>

## Repaso

- ¿Qué línea de `kibana.yml` define a qué Elasticsearch se conecta?
- ¿Qué es un Data View y para qué sirve el campo de tiempo?
- ¿Dónde se guardan los dashboards de Kibana?
