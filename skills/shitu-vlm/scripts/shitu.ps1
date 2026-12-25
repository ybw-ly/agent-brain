<#
  识图脚本 —— 调用本地 Ollama qwen3-vl:8b 识别图片（OCR + 描述）
  用法:
    powershell -NoProfile -ExecutionPolicy Bypass -File shitu.ps1 -ImagePaths "a.png" "b.jpg"
    powershell -NoProfile -ExecutionPolicy Bypass -File shitu.ps1 -ImagePaths "a.png" -Prompt "图中价格是多少？"
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string[]]$ImagePaths,

    [string]$Prompt = "请仔细查看图片：1) 逐条列出图中出现的所有文字（标题、正文、数字、英文）；2) 简要描述图片整体内容（主体、颜色、场景）。",

    [string]$Model = "qwen3-vl:8b",

    [string]$Server = "http://127.0.0.1:11434",

    [int]$TimeoutSec = 570,

    [string]$KeepAlive = "10m",

    [switch]$Json
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

function Test-Server {
    try {
        Invoke-RestMethod -Uri "$Server/api/version" -Method Get -TimeoutSec 3 | Out-Null
        return $true
    } catch {
        return $false
    }
}

function Get-OllamaCli {
    $cmd = Get-Command ollama -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $p = Join-Path $env:LOCALAPPDATA "Programs\Ollama\ollama.exe"
    if (Test-Path $p) { return $p }
    return $null
}

# 1. 校验图片存在并解析为绝对路径
$resolved = @()
foreach ($p in $ImagePaths) {
    if (-not (Test-Path -LiteralPath $p)) {
        Write-Error "图片不存在: $p"
        exit 1
    }
    $resolved += (Resolve-Path -LiteralPath $p).Path
}

# 2. 服务健康检查，未运行则启动
if (-not (Test-Server)) {
    $ollama = Get-OllamaCli
    if (-not $ollama) {
        Write-Error "Ollama 未运行且未找到可执行文件（PATH 与 $env:LOCALAPPDATA\Programs\Ollama 均无）。请先安装 Ollama。"
        exit 1
    }
    Write-Host "Ollama 服务未运行，正在启动: $ollama"
    Start-Process -FilePath $ollama -ArgumentList "serve" -WindowStyle Hidden
    $ready = $false
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Seconds 1
        if (Test-Server) { $ready = $true; break }
    }
    if (-not $ready) {
        Write-Error "Ollama 服务启动超时（30 秒）。请手动运行: $ollama serve，并确认 $Server 可访问。"
        exit 1
    }
    Write-Host "Ollama 服务已就绪。"
}

# 3. 确认模型已安装，缺失则自动拉取
$tags = Invoke-RestMethod -Uri "$Server/api/tags" -Method Get -TimeoutSec 10
$names = @($tags.models | ForEach-Object { $_.name })
if ($names -notcontains $Model) {
    Write-Host "模型 $Model 未安装，开始拉取（约 6.1GB，视网速需数分钟）..."
    $ollama = Get-OllamaCli
    & $ollama pull $Model
    if ($LASTEXITCODE -ne 0) {
        Write-Error "模型拉取失败（exit=$LASTEXITCODE）。请手动执行: ollama pull $Model"
        exit 1
    }
}

# 4. 构造请求体（图片转 base64，UTF-8 字节数组发送，防止中文乱码）
$imgs = @()
foreach ($p in $resolved) {
    $imgs += [Convert]::ToBase64String([IO.File]::ReadAllBytes($p))
}
$body = @{
    model      = $Model
    prompt     = $Prompt
    images     = $imgs
    stream     = $false
    keep_alive = $KeepAlive
} | ConvertTo-Json -Compress
$bytes = [System.Text.Encoding]::UTF8.GetBytes($body)

# 5. 调用并输出
try {
    $r = Invoke-RestMethod -Uri "$Server/api/generate" -Method Post -Body $bytes -ContentType "application/json; charset=utf-8" -TimeoutSec $TimeoutSec
} catch {
    $msg = $_.Exception.Message
    if ($_.Exception.Response) {
        try {
            $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
            $msg = "$msg | " + $reader.ReadToEnd()
        } catch {}
    }
    Write-Error "调用失败: $msg"
    exit 1
}

if ($Json) {
    $r | ConvertTo-Json -Depth 5
} else {
    Write-Output $r.response
}
