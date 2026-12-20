# Kurdish Textile Museum - local server. Serves this folder on port 8080 to this computer and the local Wi-Fi.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$port = 8080
$types = @{ '.html'='text/html; charset=utf-8'; '.js'='text/javascript; charset=utf-8'; '.json'='application/json'; '.webmanifest'='application/manifest+json'; '.png'='image/png'; '.svg'='image/svg+xml'; '.ico'='image/x-icon' }
$listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Any, $port)
try { $listener.Start() } catch { Write-Host "Port $port is busy. Is the server already running?" -ForegroundColor Red; Read-Host 'Press Enter to close'; exit 1 }
# The address phones should use: the network card that has a router (default gateway)
$ips = @()
try { $ips = @(Get-NetIPConfiguration -ErrorAction Stop | Where-Object { $_.IPv4DefaultGateway -ne $null -and $_.NetAdapter.Status -eq 'Up' } | ForEach-Object { $_.IPv4Address.IPAddress }) } catch { }
if ($ips.Count -eq 0) { $ips = @([System.Net.Dns]::GetHostAddresses([System.Net.Dns]::GetHostName()) | Where-Object { $_.AddressFamily -eq 'InterNetwork' -and -not $_.ToString().StartsWith('127.') -and -not $_.ToString().StartsWith('169.254.') } | ForEach-Object { $_.ToString() }) }
Write-Host ''
Write-Host '  Kurdish Textile Museum - server is running' -ForegroundColor Yellow
Write-Host "  On this computer:   http://localhost:$port" -ForegroundColor Green
foreach ($ip in $ips) { Write-Host "  On phones (same Wi-Fi):  http://${ip}:$port" -ForegroundColor Green }
if ($ips.Count -eq 0) { Write-Host '  This computer is not connected to a Wi-Fi or network, so phones cannot reach it.' -ForegroundColor Red }
Write-Host '  On phones type the address exactly, starting with http:// (not https, not localhost).'
Write-Host '  Keep this window open. Close it to stop the server.'
Write-Host ''
try { Start-Process "http://localhost:$port" } catch { }
while ($true) {
  $client = $listener.AcceptTcpClient()
  try {
    $stream = $client.GetStream(); $stream.ReadTimeout = 5000
    $reader = [System.IO.StreamReader]::new($stream, [System.Text.Encoding]::ASCII, $false, 4096, $true)
    $line = $reader.ReadLine()
    while ($true) { $h = $reader.ReadLine(); if ($h -eq $null -or $h -eq '') { break } }
    $status = '200 OK'; $body = $null; $type = 'text/plain'
    $parts = "$line".Split(' ')
    if ($parts.Length -lt 2 -or ($parts[0] -ne 'GET' -and $parts[0] -ne 'HEAD')) { $status = '405 Method Not Allowed'; $body = [Text.Encoding]::UTF8.GetBytes('Method not allowed') }
    else {
      $path = [Uri]::UnescapeDataString($parts[1].Split('?')[0]).TrimStart('/')
      if ($path -eq '') { $path = 'index.html' }
      $full = [System.IO.Path]::GetFullPath([System.IO.Path]::Combine($root, $path))
      if (-not $full.StartsWith($root, [StringComparison]::OrdinalIgnoreCase) -or -not (Test-Path -LiteralPath $full -PathType Leaf) -or $path -like '*.ps1' -or $path -like '*.bat') {
        $status = '404 Not Found'; $body = [Text.Encoding]::UTF8.GetBytes('Not found')
      } else {
        $body = [System.IO.File]::ReadAllBytes($full)
        $ext = [System.IO.Path]::GetExtension($full).ToLower(); if ($types.ContainsKey($ext)) { $type = $types[$ext] } else { $type = 'application/octet-stream' }
      }
    }
    $head = "HTTP/1.1 $status`r`nContent-Type: $type`r`nContent-Length: $($body.Length)`r`nCache-Control: no-cache`r`nConnection: close`r`n`r`n"
    $hb = [Text.Encoding]::ASCII.GetBytes($head); $stream.Write($hb, 0, $hb.Length)
    if ($parts[0] -ne 'HEAD') { $stream.Write($body, 0, $body.Length) }
    $stream.Flush()
  } catch { } finally { $client.Close() }
}
