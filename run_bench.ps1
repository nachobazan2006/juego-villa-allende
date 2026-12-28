# Mide el ejecutable exportado: corre el recorrido automático y registra la memoria del PROCESO.
# Uso: .\run_bench.ps1 -Label etapa4_ciudad -Mode simulated -Minutes 10
# Antes: cerrar navegador, editor de Godot y otras apps pesadas.
param(
    [string]$Label = "run",
    [ValidateSet("empty", "real", "simulated")][string]$Mode = "real",
    [double]$Minutes = 10,
    [string]$Exe = "$PSScriptRoot\export\VillaAllende.exe"
)
$ErrorActionPreference = "Stop"
$out = Join-Path $PSScriptRoot "benchmarks"
New-Item -ItemType Directory -Force $out | Out-Null
$freeStart = [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1KB)
$outFwd = $out -replace '\\', '/'
$p = Start-Process -FilePath $Exe -PassThru -ArgumentList @("--", "--bench", "--mode=$Mode", "--minutes=$Minutes", "--out=$outFwd", "--label=$Label")
$rows = @()
$t0 = Get-Date
while (-not $p.HasExited) {
    Start-Sleep -Seconds 2
    try {
        $p.Refresh()
        $rows += [pscustomobject]@{
            t_s        = [math]::Round(((Get-Date) - $t0).TotalSeconds, 1)
            working_mb = [math]::Round($p.WorkingSet64 / 1MB, 1)
            private_mb = [math]::Round($p.PrivateMemorySize64 / 1MB, 1)
        }
    } catch { }
}
$csv = Join-Path $out "$Label`_proceso.csv"
$rows | Export-Csv -NoTypeInformation -Path $csv
$json = Join-Path $out "$Label.json"
if (Test-Path $json) {
    $d = Get-Content $json -Raw | ConvertFrom-Json
    # "Inicial" = primera muestra después de 15 s (carga terminada); "final" = última muestra.
    $settled = @($rows | Where-Object { $_.t_s -ge 15 })
    $first = $settled[0]; $last = $settled[-1]
    $peak = ($rows | Measure-Object working_mb -Maximum).Maximum
    $d.summary | Add-Member -NotePropertyName proc_working_mb_start -NotePropertyValue $first.working_mb -Force
    $d.summary | Add-Member -NotePropertyName proc_working_mb_end -NotePropertyValue $last.working_mb -Force
    $d.summary | Add-Member -NotePropertyName proc_working_mb_peak -NotePropertyValue $peak -Force
    $d.summary | Add-Member -NotePropertyName proc_private_mb_start -NotePropertyValue $first.private_mb -Force
    $d.summary | Add-Member -NotePropertyName proc_private_mb_end -NotePropertyValue $last.private_mb -Force
    $d.summary | Add-Member -NotePropertyName system_free_mb_at_start -NotePropertyValue $freeStart -Force
    $d | ConvertTo-Json -Depth 6 | Set-Content -Encoding utf8 $json
    Write-Host "OK $Label -> $json"
} else {
    Write-Host "El juego no escribió $json (¿se cerró antes?)"
}
