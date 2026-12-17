# Simula una aplicacion que "loguea" a Elasticsearch en tiempo real.
# Cada 2 segundos manda UN documento al indice app-logs (POST /app-logs/_doc).
# Dejalo corriendo y mira en Kibana (Discover o un Dashboard con auto-refresh) como llegan.
# Ctrl+C para cortar.

$ES = "http://localhost:9200"
$rnd = New-Object System.Random
$endpoints = "/login", "/checkout", "/productos", "/carrito", "/perfil"
$servicios = "api-pagos", "api-usuarios", "web-frontend", "api-catalogo"

while ($true) {
    $r = $rnd.Next(100)
    if     ($r -lt 75) { $status = 200; $nivel = "INFO" }
    elseif ($r -lt 90) { $status = 404; $nivel = "WARN" }
    else               { $status = 500; $nivel = "ERROR" }
    $endpoint = $endpoints[$rnd.Next($endpoints.Count)]
    $doc = @{
        "@timestamp" = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
        nivel        = $nivel
        servicio     = $servicios[$rnd.Next($servicios.Count)]
        endpoint     = $endpoint
        metodo       = "GET"
        status_code  = $status
        duracion_ms  = $rnd.Next(20, 1500)
        usuario      = "simulador"
        pais         = "AR"
        mensaje      = "Request $endpoint respondio $status"
    } | ConvertTo-Json -Compress

    $res = Invoke-RestMethod -Method Post "$ES/app-logs/_doc" -ContentType "application/json" -Body $doc
    Write-Host "$(Get-Date -Format HH:mm:ss)  $nivel  $endpoint  $status  -> id $($res._id)"
    Start-Sleep -Seconds 2
}
