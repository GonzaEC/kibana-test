# Clase 7: Dashboards

**Objetivo:** armar un dashboard, hacerlo interactivo y saber dónde y cómo lo ven los demás.

Un **dashboard** es un tablero que junta varias visualizaciones sobre los mismos datos, con un único selector de tiempo y filtros compartidos. **Es "el reporte" de Kibana.**

## 7.1 Dónde se diseñan y dónde se ven

| | Dónde |
|---|---|
| **Diseño** | Web de Kibana → ☰ → **Analytics → Dashboards** → *Create dashboard* (o **Edit** en uno existente) |
| **Visualización** | La misma web: ☰ → **Analytics → Dashboards** → clic en el dashboard |
| **Compartir** | Link, iframe embebido, PDF/PNG, reportes por mail programados |

El mismo dashboard tiene dos modos: **edición** (mover, agregar, cambiar paneles) y **vista** (usarlo).

## 7.2 Práctica: armar el dashboard

1. ☰ → **Dashboards → Create dashboard**.
2. **Add from library** y agregá las 5 visualizaciones de la Clase 6, más la búsqueda guardada `Errores en checkout` de la Clase 5.
3. Acomodá los paneles arrastrando desde el título; cambiá el tamaño desde la esquina inferior derecha. Un diseño típico:

```
┌───────────────┬───────────────┬───────────────┐
│ Total requests│ % de errores  │ Duración prom.│   ← métricas arriba (lo más importante)
├───────────────┴───────────────┴───────────────┤
│           Requests en el tiempo               │   ← tendencia
├───────────────────────┬───────────────────────┤
│ Errores por servicio  │  Requests por país    │   ← desgloses
├───────────────────────┴───────────────────────┤
│ Duración por endpoint (tabla)                 │   ← detalle
├───────────────────────────────────────────────┤
│ Errores en checkout (documentos)              │   ← datos crudos
└───────────────────────────────────────────────┘
```

4. **Save** → nombre `Monitoreo App`. Activá **Store time with dashboard** para que siempre abra con "Last 7 days".

## 7.3 Interactividad

Con el dashboard en modo vista:

- **Clic en una barra o porción**: crea un filtro y **todo el dashboard** se actualiza. Probá clic en `api-pagos` en "Errores por servicio".
- **Arrastrar en el gráfico de tiempo**: hace zoom en ese período.
- **Barra KQL**: filtra todos los paneles a la vez (ej. `pais : "AR"`).
- **Maximizar un panel**: menú ⋯ del panel → *Maximize*.

### Controles (filtros tipo combo)

En modo edición: **Controls → Add control**:

- **Options list** con el campo `servicio` → un desplegable para elegir servicios.
- **Range slider** con `duracion_ms` → un deslizador de rango.

Los usuarios filtran sin saber KQL.

### Actualización automática

Selector de tiempo → **Refresh every** → 10 seconds. Corré `scripts\simular-app.ps1` y mirá cómo se mueve el tablero. Así se usan los dashboards en pantallas de monitoreo.

## 7.4 Compartir

Botón **Share** (arriba a la derecha):

| Opción | Qué hace | Licencia |
|---|---|---|
| **Copy link** | Link directo al dashboard, con filtros y tiempo actuales | Gratis |
| **Embed code** | `<iframe>` para meterlo en otra web o intranet | Gratis |
| **PDF / PNG** | Genera un archivo del dashboard | Paga (Platinum o trial) |
| **Reporte programado** | Envía el PDF por mail periódicamente | Paga |
| **CSV** (desde una búsqueda guardada) | Exporta los datos | Gratis |

> Para probar las funciones pagas: ☰ → **Stack Management → License Management → Start trial** (30 días).

Quien recibe el link necesita acceso a Kibana (y, con seguridad activada, un usuario con permiso sobre ese Space y esos índices).

## 7.5 Buenas prácticas

- Lo más importante, **arriba a la izquierda**. Las métricas clave primero.
- Un dashboard responde **una pregunta** ("¿está sana la app?"). Mejor varios dashboards chicos que uno gigante.
- Usá **títulos claros** en cada panel y una **descripción** del dashboard.
- Colores con significado: rojo = error, verde = OK, y siempre los mismos.
- Agregá un panel de **Markdown** (Add panel → Markdown text) con una explicación o links a otros dashboards.

## 7.6 Atajo: dashboards de ejemplo de Elastic

Home → **Try sample data** → **Other sample data sets** → *Sample web logs* → **Add data** → **View data**. Abre un dashboard profesional ya armado; pasalo a modo edición para ver cómo está hecho.

## Ejercicios

1. Agregá al dashboard un control **Options list** por `pais`.
2. Agregá un panel Markdown arriba con el título "Monitoreo de la App" y una línea que explique para qué sirve.
3. Copiá el link del dashboard con el filtro `nivel : "ERROR"` aplicado y abrilo en otra pestaña. ¿Se mantiene el filtro?

<details><summary>Ver solución</summary>

1. Edit → Controls → Add control → Field: `pais`, Control type: Options list → Save.
2. Edit → Add panel → Markdown text → escribí `# Monitoreo de la App` y la descripción → Save and return. Arrastralo arriba de todo.
3. Sí: el link guarda el estado (filtros, consulta y tiempo) en la URL.

</details>

## Repaso

- ¿Dónde se diseñan y dónde se ven los dashboards?
- ¿Qué pasa cuando hacés clic en una barra dentro de un dashboard?
- ¿Qué formas de compartir son gratuitas y cuáles requieren licencia?
