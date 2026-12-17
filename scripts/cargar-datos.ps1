# Paso 1 del lab: "Como registra info Elasticsearch"
# - Crea un INDICE (como una tabla) llamado "app-logs" con su MAPPING (como el esquema)
# - Carga ~500 DOCUMENTOS (como filas, pero en JSON) con la API _bulk
# - Crea en Kibana un DATA VIEW para poder explorar ese indice
#
# Uso:  powershell -ExecutionPolicy Bypass -File scripts\cargar-datos.ps1

$ES     = "http://localhost:9200"
$KIBANA = "http://localhost:5601"
$INDICE = "app-logs"

Write-Host "1) Borrando el indice '$INDICE' si ya existia..."
try { Invoke-RestMethod -Method Delete "$ES/$INDICE" | Out-Null } catch {}

Write-Host "2) Creando el indice con su mapping (tipos de cada campo)..."
$mapping = @'
{
  "mappings": {
    "properties": {
      "@timestamp":  { "type": "date" },
      "nivel":       { "type": "keyword" },
      "servicio":    { "type": "keyword" },
      "endpoint":    { "type": "keyword" },
      "metodo":      { "type": "keyword" },
      "status_code": { "type": "integer" },
      "duracion_ms": { "type": "integer" },
      "usuario":     { "type": "keyword" },
      "pais":        { "type": "keyword" },
      "mensaje":     { "type": "text" }
    }
  }
}
'@
Invoke-RestMethod -Method Put "$ES/$INDICE" -ContentType "application/json" -Body $mapping | Out-Null

Write-Host "3) Generando y enviando 500 documentos con _bulk..."
$servicios = "api-pagos", "api-usuarios", "web-frontend", "api-catalogo"
$endpoints = "/login", "/checkout", "/productos", "/carrito", "/perfil"
$metodos   = "GET", "GET", "GET", "POST", "PUT"
$usuarios  = "ana", "bruno", "carla", "diego", "eva", "fede"
$paises    = "AR", "AR", "AR", "UY", "CL", "MX", "ES"
$rnd = New-Object System.Random

$sb = New-Object System.Text.StringBuilder
$ahora = (Get-Date).ToUniversalTime()
for ($i = 0; $i -lt 500; $i++) {
    $fecha = $ahora.AddMinutes(-$rnd.Next(0, 7 * 24 * 60))     # ultimos 7 dias
    $r = $rnd.Next(100)
    if     ($r -lt 80) { $status = 200; $nivel = "INFO" }
    elseif ($r -lt 92) { $status = 404; $nivel = "WARN" }
    else               { $status = 500; $nivel = "ERROR" }
    $endpoint = $endpoints[$rnd.Next($endpoints.Count)]
    $doc = [ordered]@{
        "@timestamp"  = $fecha.ToString("yyyy-MM-ddTHH:mm:ssZ")
        nivel         = $nivel
        servicio      = $servicios[$rnd.Next($servicios.Count)]
        endpoint      = $endpoint
        metodo        = $metodos[$rnd.Next($metodos.Count)]
        status_code   = $status
        duracion_ms   = if ($status -eq 500) { $rnd.Next(800, 3000) } else { $rnd.Next(20, 600) }
        usuario       = $usuarios[$rnd.Next($usuarios.Count)]
        pais          = $paises[$rnd.Next($paises.Count)]
        mensaje       = "Request $endpoint respondio $status"
    }
    # Formato _bulk: una linea de "accion" + una linea con el documento
    [void]$sb.AppendLine('{"index":{}}')
    [void]$sb.AppendLine(($doc | ConvertTo-Json -Compress))
}
$bytes = [System.Text.Encoding]::UTF8.GetBytes($sb.ToString())
$res = Invoke-RestMethod -Method Post "$ES/$INDICE/_bulk?refresh=true" -ContentType "application/x-ndjson" -Body $bytes
Write-Host "   Errores en la carga: $($res.errors)"

$count = Invoke-RestMethod "$ES/$INDICE/_count"
Write-Host "   Documentos en el indice: $($count.count)"

Write-Host "4) Creando el Data View 'app-logs' en Kibana..."
$dv = @'
{ "data_view": { "id": "app-logs", "title": "app-logs", "name": "App Logs", "timeFieldName": "@timestamp" }, "override": true }
'@
try {
    Invoke-RestMethod -Method Post "$KIBANA/api/data_views/data_view" -ContentType "application/json" `
        -Headers @{ "kbn-xsrf" = "true" } -Body $dv | Out-Null
    Write-Host "   Data View creado."
} catch {
    Write-Host "   No se pudo crear el Data View (Kibana todavia arrancando?). Reintenta en un minuto." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Listo. Abri Kibana en $KIBANA y segui GUIA.md" -ForegroundColor Green
