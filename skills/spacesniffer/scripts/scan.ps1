#requires -Version 5.1
<#
.SYNOPSIS
    用 SpaceSniffer 扫描磁盘/目录，自动导出并汇总最大的目录和文件。

.DESCRIPTION
    SpaceSniffer 本体是 GUI 程序，但支持 scan/filter/export/autoclose 命令行。
    本脚本负责正确拼接参数（路径和导出配置名里的空格是关键坑）、等待扫描结束，
    然后把 UTF-8 导出文件解析成“顶层目录 + 最大文件”的摘要。

    多个扫描目标会为每个目标生成一个导出视图（一条 scan+export 命令），
    再合并结果；这比把一个带分号的路径列表交给单条 scan 更可靠。

.PARAMETER Path
    要扫描的路径，可以传多个（用分号分隔或传数组），例如 "C:\" 或 "<DRIVE>\Games;<WORKSPACE>\Work"。

.PARAMETER Filter
    SpaceSniffer 过滤表达式，例如 ">100MB"、"*.log;>10MB"、">1year"。
    注意：过滤后目录大小只统计“匹配到的文件”，不是整个目录的真实总量。

.PARAMETER OutFile
    导出文本的保存路径。默认写到 %TEMP%\spacesniffer-<时间戳>.txt。

.PARAMETER TimeoutSec
    等待扫描+导出的超时秒数，默认 900 秒。整盘扫描可能要好几分钟。

.PARAMETER Top
    摘要里各列前多少项，默认 20。

.PARAMETER Json
    输出 JSON（便于其他脚本消费），而不是人类可读文本。

.PARAMETER Gui
    不导出，直接打开 SpaceSniffer 图形界面扫描指定路径。

.EXAMPLE
    .\scan.ps1 -Path "C:\" -Filter ">100MB"

.EXAMPLE
    .\scan.ps1 -Path "<WORKSPACE>\agentworkplace3" -Filter ">10MB" -OutFile "<WORKSPACE>\agentworkplace3\deliverables\disk-scan.txt" -Top 30

.EXAMPLE
    .\scan.ps1 -Path "<DRIVE>\Games" -Gui
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string[]]$Path,

    [string]$Filter = '',

    [string]$OutFile = '',

    [int]$TimeoutSec = 900,

    [int]$Top = 20,

    [switch]$Json,

    [switch]$Gui
)

$ErrorActionPreference = 'Stop'

# Windows PowerShell 5.1 默认按控制台代码页输出，中文会乱码；强制 UTF-8。
try {
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
    $OutputEncoding = [System.Text.Encoding]::UTF8
} catch { }

$exe = Join-Path (Split-Path -Parent $PSScriptRoot) 'bin\SpaceSniffer.exe'
if (-not (Test-Path -LiteralPath $exe)) {
    throw "找不到 SpaceSniffer.exe：$exe"
}

# SpaceSniffer 用分号分隔多个扫描目标；同时允许 -Path "C:\;<DRIVE>\Games" 这种写法。
$rootList = @($Path | ForEach-Object { $_ -split ';' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })
if ($rootList.Count -eq 0) { throw '没有有效的扫描路径。' }

function Quote-Arg([string]$s) {
    # 不含空格/引号的参数不要加引号：像 C:\ 这种以反斜杠结尾的路径，
    # 写成 "C:\" 时反斜杠可能把收尾引号转义掉，导致参数解析错位。
    if ($s -notmatch '[\s"]') { return $s }
    # 含空格时必须加引号；先去掉结尾反斜杠，避免同样的转义问题。
    $t = $s.TrimEnd('\')
    return '"' + $t + '"'
}

if ($Gui) {
    $arg = ''
    foreach ($root in $rootList) {
        $arg += 'scan ' + (Quote-Arg $root) + ' '
        if ($Filter) { $arg += 'filter ' + (Quote-Arg $Filter) + ' ' }
    }
    Start-Process -FilePath $exe -ArgumentList $arg.Trim() | Out-Null
    Write-Output "已启动 SpaceSniffer GUI：$($rootList -join ';')"
    return
}

if (-not $OutFile) {
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $OutFile = Join-Path $env:TEMP "spacesniffer-$stamp.txt"
}
$outDir = Split-Path -Parent $OutFile
if ($outDir -and -not (Test-Path -LiteralPath $outDir)) {
    New-Item -ItemType Directory -Path $outDir -Force | Out-Null
}
if (Test-Path -LiteralPath $OutFile) {
    Remove-Item -LiteralPath $OutFile -Force
}

# 每个扫描目标单独一条 scan+export，避免分号列表在 export 时只导出最后一个视图。
$parts = @()
for ($i = 0; $i -lt $rootList.Count; $i++) {
    $partFile = $OutFile
    if ($rootList.Count -gt 1) {
        $partFile = "$OutFile.part$($i + 1).txt"
        if (Test-Path -LiteralPath $partFile) { Remove-Item -LiteralPath $partFile -Force }
    }
    $parts += [pscustomobject]@{ Root = $rootList[$i]; File = $partFile }
}

# 关键：Start-Process 的 -ArgumentList 传数组时不会给含空格的元素自动加引号，
# 必须自己拼成一整条带引号的命令行字符串，否则 "Grouped by folder" 会被拆成三个参数。
$arg = ''
foreach ($part in $parts) {
    $arg += 'scan ' + (Quote-Arg $part.Root) + ' '
    if ($Filter) { $arg += 'filter ' + (Quote-Arg $Filter) + ' ' }
    $arg += 'export ' + (Quote-Arg 'Grouped by folder') + ' ' + (Quote-Arg $part.File) + ' '
}
$arg += 'autoclose'

Write-Verbose "SpaceSniffer 参数：$arg"
$proc = Start-Process -FilePath $exe -ArgumentList $arg -PassThru
if (-not $proc.WaitForExit($TimeoutSec * 1000)) {
    try { $proc.Kill() } catch { }
    throw "SpaceSniffer 扫描超时（${TimeoutSec}s）：$($rootList -join ';')"
}

foreach ($part in $parts) {
    if (-not (Test-Path -LiteralPath $part.File)) {
        throw "SpaceSniffer 没有生成导出文件：$($part.File)"
    }
}

$sizePattern = '\[\s*(?<num>[\d.,]+)\s*(?<unit>B|KB|MB|GB|TB|PB)\s*\]'
$folderRegex = [regex]("^(?<path>.+?)\s+" + $sizePattern + "\s*$")
$fileRegex = [regex]("^\s+" + $sizePattern + "\s+(?<name>.+?)\s*$")

function ConvertTo-Bytes([string]$num, [string]$unit) {
    $n = [double]($num -replace ',', '')
    switch ($unit.ToUpperInvariant()) {
        'B' { return $n }
        'KB' { return $n * 1KB }
        'MB' { return $n * 1MB }
        'GB' { return $n * 1GB }
        'TB' { return $n * 1TB }
        'PB' { return $n * 1PB }
    }
}

function Format-Bytes([double]$b) {
    if ($b -ge 1TB) { return ('{0:N2} TB' -f ($b / 1TB)) }
    if ($b -ge 1GB) { return ('{0:N2} GB' -f ($b / 1GB)) }
    if ($b -ge 1MB) { return ('{0:N1} MB' -f ($b / 1MB)) }
    if ($b -ge 1KB) { return ('{0:N0} KB' -f ($b / 1KB)) }
    return ('{0:N0} B' -f $b)
}

function Parse-Export([string]$file) {
    $text = [System.IO.File]::ReadAllText($file, [System.Text.Encoding]::UTF8)
    $folders = New-Object System.Collections.Generic.List[object]
    $files = New-Object System.Collections.Generic.List[object]
    $currentFolder = $null

    foreach ($line in ($text -split "`r?`n")) {
        if ([string]::IsNullOrWhiteSpace($line)) { continue }

        $m = $folderRegex.Match($line)
        if ($m.Success) {
            $p = $m.Groups['path'].Value.TrimEnd('\')
            $currentFolder = $p
            $folders.Add([pscustomobject]@{
                Path  = $p
                Bytes = ConvertTo-Bytes $m.Groups['num'].Value $m.Groups['unit'].Value
            })
            continue
        }

        $m = $fileRegex.Match($line)
        if ($m.Success -and $currentFolder) {
            $files.Add([pscustomobject]@{
                Path  = (Join-Path $currentFolder $m.Groups['name'].Value)
                Bytes = ConvertTo-Bytes $m.Groups['num'].Value $m.Groups['unit'].Value
            })
        }
    }

    return [pscustomobject]@{ Folders = $folders; Files = $files; Text = $text }
}

$topFolders = @()
$allFiles = New-Object System.Collections.Generic.List[object]
$totalBytes = [double]0
$combinedText = ''

foreach ($part in $parts) {
    $parsed = Parse-Export $part.File
    $combinedText += $parsed.Text.TrimEnd() + "`r`n`r`n"

    $rootNorm = $part.Root.TrimEnd('\')
    # 过滤后导出可能不包含扫描根目录那一行（根目录下没有直接匹配的文件时），
    # 所以总大小直接累加所有匹配文件，最稳。
    $partSum = ($parsed.Files | Measure-Object -Property Bytes -Sum).Sum
    if ($partSum) { $totalBytes += $partSum }

    foreach ($f in $parsed.Files) {
        $allFiles.Add([pscustomobject]@{
            Root  = $part.Root
            Path  = $f.Path
            Bytes = $f.Bytes
        })
    }

    # 按“根目录下的第一层名字”聚合。父目录的统计已经包含子目录，
    # 所以同一组里取最大值，既避免重复累加，也能在父目录行缺失时用最深的可见子目录兜底。
    $groups = @{}
    foreach ($f in $parsed.Folders) {
        if ($f.Path -eq $rootNorm) { continue }
        if (-not $f.Path.StartsWith($rootNorm + '\', [System.StringComparison]::OrdinalIgnoreCase)) { continue }
        $rest = $f.Path.Substring($rootNorm.Length + 1)
        $first = ($rest -split '\\')[0]
        if (-not $groups.ContainsKey($first) -or $groups[$first].Bytes -lt $f.Bytes) {
            $groups[$first] = [pscustomobject]@{
                Root     = $part.Root
                Path     = $f.Path
                Relative = $first
                Bytes    = $f.Bytes
            }
        }
    }
    if ($groups.Count -gt 0) {
        $topFolders += @($groups.Values)
    }
}

# 多目标时把各分片合并成用户指定的报告文件，删掉临时分片。
if ($parts.Count -gt 1) {
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($OutFile, $combinedText.TrimEnd() + "`r`n", $utf8NoBom)
    foreach ($part in $parts) {
        if ($part.File -ne $OutFile) {
            Remove-Item -LiteralPath $part.File -Force -ErrorAction SilentlyContinue
        }
    }
}

$topFolders = @($topFolders | Sort-Object Bytes -Descending | Select-Object -First $Top)
$topFiles = @($allFiles | Sort-Object Bytes -Descending | Select-Object -First $Top)

$result = [pscustomobject]@{
    Targets    = ($rootList -join ';')
    Filter     = $Filter
    ExportFile = $OutFile
    TotalBytes = $totalBytes
    TotalText  = (Format-Bytes $totalBytes)
    TopFolders = $topFolders
    TopFiles   = $topFiles
}

if ($Json) {
    $result | ConvertTo-Json -Depth 6
    return
}

Write-Output ("扫描: " + ($rootList -join ';'))
if ($Filter) { Write-Output ("过滤: " + $Filter) }
Write-Output ("导出: " + $OutFile)
Write-Output ("匹配总大小: " + (Format-Bytes $totalBytes))
Write-Output ''

Write-Output ("顶层目录 (前 " + $topFolders.Count + "):")
$i = 0
foreach ($f in $topFolders) {
    $i++
    $label = $f.Relative
    if ($rootList.Count -gt 1 -and $f.Root) {
        $label = $f.Root.TrimEnd('\') + '\' + $f.Relative
    }
    Write-Output ("  {0,3}. {1,10}  {2}" -f $i, (Format-Bytes $f.Bytes), $label)
}
if ($topFolders.Count -eq 0) { Write-Output '  （无）' }

Write-Output ''
Write-Output ("最大文件 (前 " + $topFiles.Count + "):")
$i = 0
foreach ($f in $topFiles) {
    $i++
    Write-Output ("  {0,3}. {1,10}  {2}" -f $i, (Format-Bytes $f.Bytes), $f.Path)
}
if ($topFiles.Count -eq 0) { Write-Output '  （无）' }
