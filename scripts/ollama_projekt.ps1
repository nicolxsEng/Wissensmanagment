<#
.SYNOPSIS
  Projekt-Ollama-Server für die Läufe von TF2 (AP17, D39/E4).

.DESCRIPTION
  Auf dem Windows-PC sind die Benutzervariablen OLLAMA_FLASH_ATTENTION=1 und
  OLLAMA_KV_CACHE_TYPE=q8_0 gesetzt. Damit stürzt phi4:14b beim Laden ab (HTTP 500,
  llama-server 0xc0000409). Auf dem Mac, wo alle bisherigen Labels entstanden, waren beide
  nicht gesetzt.

  Dieses Skript startet deshalb einen zweiten Ollama-Server mit Standardeinstellungen auf
  einem eigenen Port (Voreinstellung 11435). Der Hauptserver (11434) und seine Einstellungen
  bleiben unverändert. Projektläufe sprechen den Projekt-Server über OLLAMA_HOST an
  (config.OLLAMA_URL liest die Variable).

  Ablauf:
    powershell -ExecutionPolicy Bypass -File scripts/ollama_projekt.ps1 start
    $env:OLLAMA_HOST = "http://127.0.0.1:11435"
    uv run python scripts/21_tf2_umgebung.py alle
    powershell -ExecutionPolicy Bypass -File scripts/ollama_projekt.ps1 stop

  Prozess-ID und Protokoll liegen in data/interim/ (nicht versioniert).

.PARAMETER Aktion
  start | stop | status

.PARAMETER Port
  Port des Projekt-Servers (Voreinstellung 11435).

.PARAMETER Modelle
  Modellordner. Voreinstellung: OLLAMA_MODELS, sonst E:\Ollama\Models (PC), sonst der
  Standardordner von Ollama.
#>
param(
    [ValidateSet("start", "stop", "status")]
    [string]$Aktion = "status",
    [int]$Port = 11435,
    [string]$Modelle = ""
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Interim = Join-Path $Root "data\interim"
$PidFile = Join-Path $Interim "ollama_projekt.pid"
$LogOut = Join-Path $Interim "ollama_projekt.log"
$LogErr = Join-Path $Interim "ollama_projekt_fehler.log"
$Url = "http://127.0.0.1:$Port"
# Diese Variablen dürfen im Projekt-Server nicht gesetzt sein (Einstellungen wie auf dem Mac)
$Entfernen = @("OLLAMA_FLASH_ATTENTION", "OLLAMA_KV_CACHE_TYPE", "OLLAMA_CONTEXT_LENGTH",
               "OLLAMA_NUM_PARALLEL", "OLLAMA_MAX_LOADED_MODELS")

function Get-ModelDir {
    if ($Modelle) { return $Modelle }
    if ($env:OLLAMA_MODELS) { return $env:OLLAMA_MODELS }
    if (Test-Path "E:\Ollama\Models") { return "E:\Ollama\Models" }
    return (Join-Path $env:USERPROFILE ".ollama\models")
}

function Test-Server {
    try {
        $v = Invoke-RestMethod "$Url/api/version" -TimeoutSec 3
        return $v.version
    } catch {
        return $null
    }
}

function Get-ServerPid {
    if (Test-Path $PidFile) { return [int](Get-Content $PidFile -Raw).Trim() }
    return $null
}

function Stop-Tree([int]$Id) {
    # zuerst die Kindprozesse (Modell-Runner), dann den Server selbst
    Get-CimInstance Win32_Process -Filter "ParentProcessId = $Id" -ErrorAction SilentlyContinue |
        ForEach-Object { Stop-Tree $_.ProcessId }
    try { Stop-Process -Id $Id -Force -ErrorAction Stop } catch {}
}

switch ($Aktion) {
    "status" {
        $v = Test-Server
        if ($v) { "Projekt-Server läuft: $Url (Ollama $v), PID $(Get-ServerPid)" }
        else { "Projekt-Server läuft nicht ($Url)." }
    }

    "start" {
        $v = Test-Server
        if ($v) {
            "Projekt-Server läuft bereits: $Url (Ollama $v)."
        } else {
            New-Item -ItemType Directory -Force $Interim | Out-Null
            $exe = (Get-Command ollama).Source
            $dir = Get-ModelDir
            # Umgebung nur für den Kindprozess ändern, danach wiederherstellen
            $alt = @{}
            foreach ($n in $Entfernen + @("OLLAMA_HOST", "OLLAMA_MODELS")) {
                $alt[$n] = [Environment]::GetEnvironmentVariable($n, "Process")
            }
            try {
                foreach ($n in $Entfernen) { [Environment]::SetEnvironmentVariable($n, $null, "Process") }
                [Environment]::SetEnvironmentVariable("OLLAMA_HOST", "127.0.0.1:$Port", "Process")
                [Environment]::SetEnvironmentVariable("OLLAMA_MODELS", $dir, "Process")
                $p = Start-Process -FilePath $exe -ArgumentList "serve" -WindowStyle Hidden `
                    -RedirectStandardOutput $LogOut -RedirectStandardError $LogErr -PassThru
            } finally {
                foreach ($n in $alt.Keys) { [Environment]::SetEnvironmentVariable($n, $alt[$n], "Process") }
            }
            Set-Content -Path $PidFile -Value $p.Id -Encoding ascii
            $v = $null
            for ($i = 0; $i -lt 30 -and -not $v; $i++) {
                Start-Sleep -Milliseconds 500
                $v = Test-Server
            }
            if (-not $v) { throw "Projekt-Server antwortet nicht. Protokoll: $LogErr" }
            "Projekt-Server gestartet: $Url (Ollama $v), PID $($p.Id), Modelle: $dir"
        }
        # Hinweis, wenn der Hauptserver Modelle im Grafikspeicher hält (verlangsamt die Läufe)
        try {
            $ps = Invoke-RestMethod "http://127.0.0.1:11434/api/ps" -TimeoutSec 3
            if ($ps.models.Count -gt 0) {
                "Achtung: Der Hauptserver (11434) hat Modelle geladen: " +
                    (($ps.models | ForEach-Object { $_.name }) -join ", ") +
                    ". Für saubere Laufzeiten vorher entladen (ollama stop <modell>)."
            }
        } catch {}
        ""
        "Für Projektläufe in dieser PowerShell setzen:"
        "  `$env:OLLAMA_HOST = `"$Url`""
    }

    "stop" {
        $id = Get-ServerPid
        if ($id -and (Get-Process -Id $id -ErrorAction SilentlyContinue)) {
            Stop-Tree $id
            "Projekt-Server gestoppt (PID $id)."
        } else {
            "Kein Projekt-Server aus diesem Skript aktiv."
        }
        if (Test-Path $PidFile) { Remove-Item $PidFile -Force }
    }
}
