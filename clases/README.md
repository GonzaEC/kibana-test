# Curso: Kibana desde cero

Curso práctico y corto para entender el Elastic Stack desde cero. Cada clase dura entre 30 y 60 minutos y combina teoría corta con práctica en el laboratorio local.

## Requisitos

- Docker Desktop abierto.
- El laboratorio de esta carpeta (`docker-compose.yml`). La [Clase 1](01-que-es-elastic.md) explica cómo levantarlo.

## Programa

| # | Clase | Qué vas a saber al terminar |
|---|---|---|
| 1 | [¿Qué es el Elastic Stack?](01-que-es-elastic.md) | Qué hace cada pieza y cómo se conectan. Levantar el lab. |
| 2 | [Elasticsearch: cómo guarda la información](02-elasticsearch-datos.md) | Índices, documentos, mapping. Crear, leer, modificar y borrar. |
| 3 | [Buscar y agregar](03-busquedas-agregaciones.md) | Consultas y agregaciones: lo que Kibana hace por detrás. |
| 4 | [Configurar Kibana](04-configurar-kibana.md) | `kibana.yml`, Data Views y Spaces. |
| 5 | [Explorar datos con Discover](05-discover-kql.md) | Filtrar y buscar con KQL. Guardar búsquedas. |
| 6 | [Visualizaciones con Lens](06-lens-visualizaciones.md) | Diseñar gráficos, métricas y tablas. |
| 7 | [Dashboards](07-dashboards.md) | Armar, filtrar y compartir reportes. |
| 8 | [Cómo llegan los datos en la vida real](08-ingesta-real.md) | Beats, Elastic Agent, Logstash, librerías de logging. |
| 9 | [Proyecto final](09-proyecto-final.md) | Un dashboard completo y una autoevaluación. |
| 10 | [Monitorear microservicios (simulador)](10-simulador-microservicios.md) | Usar un dashboard de monitoreo real, provocar incidentes y encontrarlos. |

## Las 4 preguntas de la tarea y dónde se responden

| Pregunta | Clase |
|---|---|
| Cómo registra info Elasticsearch | 2, 3 y 8 |
| Cómo se configura Kibana para accederlo | 4 |
| Dónde (app, web) se diseñan los reportes | 5, 6 y 7 |
| Dónde se ven los reportes | 7 |

## Convenciones

- Los bloques que empiezan con `GET`, `POST`, `PUT` o `DELETE` se ejecutan en **Kibana → ☰ → Management → Dev Tools**: pegás el bloque y apretás el ▶ (o `Ctrl+Enter`).
- Los bloques `bash` se ejecutan en una terminal dentro de la carpeta `C:\BesyKibanaTest`.
- Las soluciones de los ejercicios están ocultas en bloques desplegables ("Ver solución").
