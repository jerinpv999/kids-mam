# Run llama.cpp's llama-server directly on Windows for Kids Mam (outside Docker).
#
#   powershell -ExecutionPolicy Bypass -File scripts\run-llm.ps1
#   powershell -ExecutionPolicy Bypass -File scripts\run-llm.ps1 -Gpu      # NVIDIA: offload all layers to the GPU
#
# Download llama-server for Windows from https://github.com/ggml-org/llama.cpp/releases
# (a *-bin-win-cuda-*.zip for NVIDIA GPUs, or *-bin-win-cpu-x64.zip), unzip it into tools\llama-bin,
# or pass -LlamaServer C:\path\to\llama-server.exe

param(
    [string]$LlamaServer = "",
    [int]$Port = 8081,
    [string]$BindHost = "0.0.0.0",
    [int]$Threads = 0,
    [int]$Ctx = 4096,
    [int]$Parallel = 2,
    [switch]$Gpu,
    [string]$Gguf = "kidsmam-q4_k_m.gguf",
    [string]$BaseModel = "Qwen/Qwen3-4B-GGUF:Q4_K_M",
    [string]$Alias = "kidsmam"
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

if (-not $LlamaServer) {
    $found = Get-ChildItem -Path (Join-Path $Root "tools"), (Join-Path $Root "trainer\tools") -Recurse -Filter "llama-server.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { $LlamaServer = $found.FullName }
    elseif (Get-Command llama-server -ErrorAction SilentlyContinue) { $LlamaServer = (Get-Command llama-server).Source }
    else { throw "llama-server.exe not found. Download a Windows build from github.com/ggml-org/llama.cpp/releases into tools\llama-bin, or pass -LlamaServer." }
}
if ($Threads -le 0) {
    $Threads = (Get-CimInstance Win32_Processor | Measure-Object -Property NumberOfCores -Sum).Sum
    if (-not $Threads) { $Threads = 4 }
}
$env:LLAMA_CACHE = Join-Path $Root "models\cache"
$model = Join-Path $Root "models\$Gguf"
if (Test-Path $model) { $modelArgs = @("-m", $model); Write-Host "[llm] using fine-tuned model: $model" }
else { $modelArgs = @("-hf", $BaseModel, "--no-mmproj"); Write-Host "[llm] $Gguf not found; using base model $BaseModel" }
$ngl = if ($Gpu) { 99 } else { 0 }

$argsList = $modelArgs + @("--host", $BindHost, "--port", $Port, "--alias", $Alias, "--jinja",
    "--ctx-size", $Ctx, "--parallel", $Parallel, "--threads", $Threads, "--n-gpu-layers", $ngl)
Write-Host "[llm] $LlamaServer $($argsList -join ' ')"
& $LlamaServer $argsList
