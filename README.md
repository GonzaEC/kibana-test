# kibana-test

Laboratorio para aprender Kibana y Elasticsearch, con un simulador de microservicios que genera logs y métricas en vivo.

## Levantarlo

Requisito: Docker Desktop abierto.

```bash
docker compose up -d
```

En 1 o 2 minutos queda disponible el dashboard: <http://localhost:5601/app/dashboards#/view/ms-dashboard>

Para apagarlo sin perder los datos: `docker compose stop`.

## Qué incluye

| Carpeta / archivo | Contenido |
|---|---|
| [docker-compose.yml](docker-compose.yml) | Elasticsearch, Kibana (8.17.0) y los 5 workers |
| [simulador/](simulador) | Workers en Python y el dashboard definido en código |
| [clases/](clases/README.md) | Curso de 10 clases, desde cero |
| [GUIA.md](GUIA.md) | Resumen rápido de los conceptos |
| [scripts/](scripts) | Scripts de PowerShell para cargar datos de ejemplo |

> La seguridad de Elasticsearch está desactivada a propósito: es un laboratorio local, no usar así en producción.
