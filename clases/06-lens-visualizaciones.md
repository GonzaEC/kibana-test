# Clase 6: Visualizaciones con Lens

**Objetivo:** diseñar gráficos con Lens, el editor principal de visualizaciones de Kibana.

## 6.1 Dónde se diseñan los gráficos

**Todo se diseña en la web de Kibana.** Hay dos caminos que llevan al mismo editor (Lens):

- ☰ → **Analytics → Visualize Library → Create visualization → Lens**. Queda guardado en la biblioteca y se puede reusar en varios dashboards.
- Desde un dashboard: **Create visualization**. Queda dentro de ese dashboard (también se puede pasar a la biblioteca).

Otros editores, para casos especiales: **TSVB** y **Vega** (avanzados), **Maps** (mapas), **Canvas** (reportes tipo infografía).

## 6.2 La pantalla de Lens

```
┌───────────────┬──────────────────────────────────┬──────────────────────┐
│ Campos        │   [Tipo de gráfico ▼]             │ Ejes / capas         │
│  @timestamp   │                                   │  Horizontal axis      │
│  nivel        │      ← vista previa del gráfico → │  Vertical axis        │
│  servicio     │                                   │  Breakdown            │
│  duracion_ms  │                                   │                      │
│  ...          │   Sugerencias ▢ ▢ ▢ ▢             │                      │
└───────────────┴──────────────────────────────────┴──────────────────────┘
```

- **Arrastrá un campo al centro** y Lens elige un gráfico razonable.
- Cambiá el tipo con el selector de arriba.
- En el panel derecho, clic en cada dimensión para elegir la función: *Count*, *Average*, *Sum*, *Top values*, *Date histogram*…
- Abajo hay **sugerencias** de otros tipos de gráfico.
- Arriba está la barra KQL y el selector de tiempo, igual que en Discover.

## 6.3 Qué gráfico usar

| Pregunta | Gráfico | Ejes |
|---|---|---|
| ¿Cuánto en total? | **Metric** | Count / Average / Sum |
| ¿Cómo evoluciona en el tiempo? | **Line** o **Bar vertical** | X: `@timestamp`, Y: Count |
| ¿Cuál es el más grande? (ranking) | **Bar horizontal** | Y: Top values de un campo, X: Count |
| ¿Qué parte del total es cada uno? (pocas categorías) | **Donut / Pie** | Slice by: Top values |
| Ver números exactos | **Table** | Filas: Top values, columnas: métricas |
| Intensidad por dos dimensiones | **Heat map** | X: tiempo, Y: categoría |

## 6.4 Práctica: 5 visualizaciones

Empezá desde ☰ → **Visualize Library → Create visualization → Lens**, Data View **App Logs**, rango **Last 7 days**. Al terminar cada una, **Save** con el nombre indicado (desmarcá "Add to dashboard" por ahora).

### 1) `Total de requests`: Metric

- Tipo: **Metric**.
- Primary metric: **Count of records**.

### 2) `Requests en el tiempo`: barras apiladas

- Arrastrá `@timestamp` al centro.
- Tipo: **Bar vertical stacked**.
- Breakdown: `nivel` (Top values).
- Colores: clic en *Breakdown* → **Color mapping** → asigná rojo a `ERROR`, amarillo a `WARN` y verde a `INFO`.

### 3) `Errores por servicio`: ranking

- Tipo: **Bar horizontal**.
- Vertical axis: `servicio` (Top values).
- Horizontal axis: Count.
- En la barra KQL: `status_code >= 500`.

### 4) `Duración promedio por endpoint`: tabla

- Tipo: **Table**.
- Rows: `endpoint` (Top values).
- Metrics: **Average** de `duracion_ms`, **Maximum** de `duracion_ms` y **Count**.
- Ordená la tabla por el promedio (clic en el encabezado).

### 5) `Requests por país`: donut

- Tipo: **Donut**.
- Slice by: `pais` (Top values).
- Metric: Count.

## 6.5 Funciones útiles

- **Formulas**: en una métrica elegí **Formula** y escribí, por ejemplo, el **% de errores**:

```
count(kql='status_code >= 500') / count()
```

  En *Value format* elegí **Percent**.

- **Reference lines**: una línea fija en un gráfico (ej. un SLA de 1000 ms).
- **Inspect** (menú ⋯): muestra los datos y la consulta a Elasticsearch que se ejecutó (ver Clase 3).
- **Explore in Discover**: salta a los documentos que forman el gráfico.

## Ejercicios

1. Hacé una métrica `% de errores` con la fórmula de arriba.
2. Hacé un gráfico de línea con la **duración promedio en el tiempo**, una línea por `servicio`.
3. Hacé un **Heat map** con `@timestamp` en X, `endpoint` en Y y Count como color. ¿Ves algún patrón?

<details><summary>Ver solución</summary>

1. Tipo Metric → Primary metric → Formula → `count(kql='status_code >= 500') / count()` → Value format: Percent.
2. Tipo Line. Horizontal: `@timestamp`. Vertical: Average de `duracion_ms`. Breakdown: `servicio`.
3. Tipo Heat map. Horizontal: `@timestamp`. Vertical: `endpoint` (Top values). Cell value: Count. Como los datos son aleatorios, no debería haber un patrón claro; con datos reales se ven horarios pico.

</details>

## Repaso

- ¿Dónde se diseñan las visualizaciones de Kibana?
- ¿Qué gráfico usarías para un ranking? ¿Y para la evolución en el tiempo?
- ¿Cómo ves la consulta que ejecuta un gráfico?
