# Clase 5: Explorar datos con Discover

**Objetivo:** usar Discover para investigar datos, filtrar con KQL y guardar búsquedas.

Discover es el primer lugar al que se va cuando hay que **investigar algo**: "¿qué pasó a las 15 hs?", "¿qué errores tuvo este usuario?". Muestra los documentos uno por uno.

## 5.1 Recorrido por la pantalla

☰ → **Analytics → Discover**, elegí el Data View **App Logs** (arriba a la izquierda).

```
┌─────────────────────────────────────────────────────────────────────────┐
│ [Data view ▼]  [ Barra de búsqueda KQL                  ] [📅 Last 7 days] │
│ [+ Add filter]                                                           │
├──────────────┬──────────────────────────────────────────────────────────┤
│ Campos       │  ▁▃▅▇▅▃▁▃▅▇  ← histograma: cantidad de documentos en el tiempo│
│  @timestamp  │──────────────────────────────────────────────────────────│
│  nivel       │  Documentos (tabla)                                       │
│  servicio    │  Nov 12 13:05  ERROR  api-pagos  /checkout  500 ...       │
│  ...         │  Nov 12 13:04  INFO   web-frontend  /login  200 ...       │
└──────────────┴──────────────────────────────────────────────────────────┘
```

| Parte | Para qué |
|---|---|
| **Selector de tiempo** | Siempre mirá primero el rango. Si dice "No results", casi siempre es el rango. |
| **Barra KQL** | Escribir la búsqueda |
| **Lista de campos** | Clic en un campo = ver sus 5 valores más frecuentes. **+** = agregarlo como columna. |
| **Histograma** | Arrastrá sobre las barras para hacer zoom a ese período |
| **Tabla** | Clic en la flecha de una fila para ver el documento completo (tabla o JSON) |

## 5.2 KQL (Kibana Query Language)

| Quiero… | KQL |
|---|---|
| Valor exacto | `nivel : "ERROR"` |
| Varios valores | `pais : ("AR" or "UY")` |
| Negación | `not nivel : "INFO"` |
| Y / O | `servicio : "api-pagos" and status_code >= 500` |
| Rango | `duracion_ms > 1000` |
| Comodín | `endpoint : /c*` |
| El campo existe | `usuario : *` |
| Texto libre (en cualquier campo) | `checkout` |

> KQL es para **filtrar**. Para agrupar o calcular se usan Lens o ES|QL.

## 5.3 Filtros con clic

No hace falta escribir KQL:

- En la lista de campos, clic en `servicio` → al lado de un valor, **🔍+** filtra por ese valor y **🔍−** lo excluye.
- En el detalle de un documento, cada campo tiene los mismos botones.
- Los filtros aparecen como "pastillas" debajo de la barra. Se pueden desactivar, invertir o fijar (*pin*) para que te sigan a otras pantallas.

## 5.4 Práctica guiada

1. Rango: **Last 7 days**.
2. Agregá como columnas: `nivel`, `servicio`, `endpoint`, `status_code`, `duracion_ms`.
3. Buscá: `nivel : "ERROR"`. ¿Cuántos hay? (arriba de la tabla dice "N documents").
4. Hacé clic en el campo `servicio` en la lista de la izquierda. ¿Qué servicio tiene más errores?
5. Refiná: `nivel : "ERROR" and endpoint : "/checkout"`.
6. Ordená por `duracion_ms` de mayor a menor (clic en el encabezado de la columna).
7. Guardalo: **Save** (arriba a la derecha) → nombre `Errores en checkout`.

Las búsquedas guardadas se pueden agregar después a un dashboard, como una tabla.

## 5.5 Datos en vivo

En otra terminal, corré el simulador (manda un log cada 2 segundos):

```bash
powershell -ExecutionPolicy Bypass -File scripts\simular-app.ps1
```

En Discover poné el rango **Last 15 minutes** y en el selector de tiempo activá **Refresh every 5 seconds**. Vas a ver llegar los documentos. Busca `usuario : "simulador"` para ver solo esos. Cortá el simulador con `Ctrl+C`.

## 5.6 Exportar

Desde una búsqueda guardada: **Share → Export → CSV**. Genera un CSV con las columnas visibles (disponible en la licencia gratuita).

## Ejercicios (escribí el KQL)

1. Requests de Argentina que **no** fueron 200.
2. Requests a `/login` o `/perfil` que tardaron más de 300 ms.
3. Todo lo de `api-pagos` excepto los `WARN`.
4. ¿Qué usuario tiene más requests con error 500? (usá la lista de campos)

<details><summary>Ver solución</summary>

1. `pais : "AR" and not status_code : 200`
2. `endpoint : ("/login" or "/perfil") and duracion_ms > 300`
3. `servicio : "api-pagos" and not nivel : "WARN"`
4. Buscá `status_code : 500` y hacé clic en el campo `usuario`: el primero de la lista es el que más tiene.

</details>

## Repaso

- ¿Qué es lo primero que hay que revisar si Discover muestra "No results"?
- ¿Qué diferencia hay entre escribir KQL y agregar un filtro con clic?
- ¿Para qué sirve guardar una búsqueda?
