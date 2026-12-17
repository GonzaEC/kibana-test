# Clase 1: ¿Qué es el Elastic Stack?

**Objetivo:** entender qué hace cada pieza y dejar el laboratorio funcionando.

## 1.1 El problema que resuelve

Una aplicación genera miles de eventos por minuto: logins, errores, pedidos, tiempos de respuesta. Esos datos sirven para responder preguntas como:

- ¿Cuántos errores hubo en la última hora?
- ¿Qué servicio es el más lento?
- ¿Desde qué países entran los usuarios?

Buscar eso en archivos de texto es lento. El Elastic Stack guarda los eventos de forma que se puedan **buscar y resumir en milisegundos**, y los muestra en **gráficos y tableros**.

## 1.2 Las piezas

```
  ┌──────────────┐     ┌──────────────────┐     ┌──────────────┐     ┌────────────┐
  │ Tu app /     │ ──► │ Beats / Agent /  │ ──► │ Elasticsearch│ ◄── │   Kibana   │ ◄── Navegador
  │ servidores   │     │ Logstash         │     │  (guarda y   │     │ (web de    │
  │ (generan     │     │ (recolectan y    │     │   busca)     │     │  reportes) │
  │  datos)      │     │  transforman)    │     │   :9200      │     │   :5601    │
  └──────────────┘     └──────────────────┘     └──────────────┘     └────────────┘
```

| Pieza | Qué es | Analogía |
|---|---|---|
| **Elasticsearch** | Base de datos de documentos JSON, especializada en búsqueda y agregaciones. Se usa por API REST (HTTP). | El motor / la base de datos |
| **Kibana** | Aplicación **web** que se conecta a Elasticsearch para explorar datos y armar reportes. | El tablero del auto |
| **Beats / Elastic Agent** | Programas livianos que se instalan en los servidores y mandan logs y métricas. | Los sensores |
| **Logstash** | Procesador de datos: recibe, transforma y envía. | La planta de tratamiento |

Al conjunto se lo llamaba **ELK** (Elasticsearch, Logstash, Kibana). Hoy se llama **Elastic Stack**.

> **Importante:** Kibana **no guarda los datos**. Los datos están en Elasticsearch. Kibana guarda solo sus propios objetos (dashboards, visualizaciones, data views), y también los guarda dentro de Elasticsearch.

## 1.3 Dónde corre

- **Self-managed:** lo instalás vos (como en este lab, con Docker).
- **Elastic Cloud:** servicio pago de Elastic, ya instalado y configurado.

En los dos casos Kibana se usa **desde el navegador**. No existe una app de escritorio.

## 1.4 Práctica: levantar el laboratorio

Si querés empezar con todo limpio, borrá lo anterior (incluye los datos):

```bash
docker compose down -v
```

Levantá Elasticsearch y Kibana:

```bash
docker compose up -d
```

Esperá 1 o 2 minutos y comprobá:

1. Abrí <http://localhost:9200>. Tenés que ver un JSON con `"tagline" : "You Know, for Search"`. Eso es Elasticsearch respondiendo **directamente**, sin Kibana.
2. Abrí <http://localhost:5601>. Es Kibana.

Cargá los datos de ejemplo (500 logs de una app ficticia):

```bash
powershell -ExecutionPolicy Bypass -File scripts\cargar-datos.ps1
```

## 1.5 Recorrido por Kibana (10 minutos)

Abrí el menú ☰ (arriba a la izquierda) y ubicá estas secciones. No hace falta usarlas todavía:

| Sección | Para qué |
|---|---|
| **Analytics → Discover** | Ver y buscar los datos crudos |
| **Analytics → Dashboards** | Tableros (los reportes) |
| **Analytics → Visualize Library** | Gráficos guardados |
| **Management → Dev Tools** | Consola para hablarle a Elasticsearch |
| **Management → Stack Management** | Configuración: data views, índices, usuarios, licencia |

## Ejercicios

1. Abrí <http://localhost:9200/_cat/indices?v> en el navegador. ¿Qué índices ves?
2. ¿Qué pasa si apagás solo Kibana (`docker stop lab-kibana`)? ¿Elasticsearch sigue respondiendo en el puerto 9200? Volvé a prenderlo con `docker start lab-kibana`.

<details><summary>Ver solución</summary>

1. Vas a ver `app-logs` con 500 documentos (`docs.count`), y quizás algunos índices internos que empiezan con `.` (son de Kibana).
2. Sí. Elasticsearch es independiente: Kibana es solo un "cliente" más. Las apps pueden seguir mandando datos aunque Kibana esté caído.

</details>

## Repaso

- ¿Dónde se guardan los datos, en Kibana o en Elasticsearch?
- ¿Por qué protocolo se habla con Elasticsearch?
- ¿Kibana es una app de escritorio o web?
