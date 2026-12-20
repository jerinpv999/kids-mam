# Train the Kids Mam model on a Windows PC with an NVIDIA GPU (no Docker needed).
#
# Run from the project folder in PowerShell:
#   powershell -ExecutionPolicy Bypass -File trainer\train-windows.ps1
# Options:
#   -BaseModel Qwen/Qwen3-1.7B   (4-6 GB GPU)    -BaseModel Qwen/Qwen3.5-4B   (newer model)
#   -Load4Bit   (force 4-bit; by default it turns on by itself when the GPU memory is too small)
#   -Epochs 2  -Batch 2  -Quant Q4_K_M
#
# Result: models\kidsmam-q4_k_m.gguf  -> copy it into the models folder of the machine that runs the app.

param(
    [string]$BaseModel = "Qwen/Qwen3-4B",
    [int]$Epochs = 3,
    [int]$Batch = 4,
    [int]$GradAccum = 4,
    [switch]$Load4Bit,
    [string]$Quant = "Q4_K_M",
    [string]$CudaWheel = "cu126"
)

$ErrorActionPreference = "Stop"
$Root    = Split-Path -Parent $PSScriptRoot
$Trainer = Join-Path $Root "trainer"
$Out     = Join-Path $Trainer "output"
$Models  = Join-Path $Root "models"
$Tools   = Join-Path $Trainer "tools"
$Venv    = Join-Path $Trainer ".venv"
$Py      = Join-Path $Venv "Scripts\python.exe"
New-Item -ItemType Directory -Force -Path $Out, $Models, $Tools | Out-Null

function Step($msg) { Write-Host "`n==> $msg" -ForegroundColor Cyan }

# ---------------------------------------------------------------- 1. checks
Step "Checking the NVIDIA GPU"
if (-not (Get-Command nvidia-smi -ErrorAction SilentlyContinue)) {
    throw "nvidia-smi not found. Install the latest NVIDIA driver from nvidia.com, then try again."
}
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader

Step "Checking Python 3.11"
$launcher = Get-Command py -ErrorAction SilentlyContinue
if ($launcher) { $BasePy = @("py", "-3.11") } else { $BasePy = @("python") }
& $BasePy[0] $BasePy[1..9] --version
if ($LASTEXITCODE -ne 0) { throw "Python 3.11 not found. Install it from python.org (tick 'Add python.exe to PATH')." }

if (-not (Test-Path (Join-Path $Trainer "data\train.jsonl"))) {
    throw "trainer\data\train.jsonl is missing. Copy the whole kids-mam folder (or the training pack) to this PC."
}

# ---------------------------------------------------------------- 2. Python packages
if (-not (Test-Path $Py)) {
    Step "Creating a Python environment in trainer\.venv"
    & $BasePy[0] $BasePy[1..9] -m venv $Venv
}
Step "Installing PyTorch with CUDA ($CudaWheel) and training packages (first time: several GB)"
& $Py -m pip install --upgrade pip
& $Py -m pip install torch --index-url "https://download.pytorch.org/whl/$CudaWheel"
& $Py -m pip install "transformers>=5.2,<6" "peft>=0.18,<1" "datasets>=3.0" "accelerate>=1.0" "bitsandbytes>=0.45" safetensors sentencepiece protobuf

& $Py -c "import torch,sys; ok=torch.cuda.is_available(); print('CUDA available:', ok, '|', torch.cuda.get_device_name(0) if ok else 'no GPU'); sys.exit(0 if ok else 1)"
if ($LASTEXITCODE -ne 0) { throw "PyTorch cannot see the GPU. Update the NVIDIA driver, or try -CudaWheel cu124." }

# ---------------------------------------------------------------- 3. train
Step "Training $BaseModel (watch 'loss' go down; this takes a while)"
$trainArgs = @("$Trainer\train.py", "--base-model", $BaseModel,
    "--train", "$Trainer\data\train.jsonl", "--eval", "$Trainer\data\eval.jsonl",
    "--out", $Out, "--epochs", $Epochs, "--batch", $Batch, "--grad-accum", $GradAccum)
if ($Load4Bit) { $trainArgs += @("--load-4bit", "1") }
$env:PYTHONUTF8 = "1"
& $Py $trainArgs
if ($LASTEXITCODE -ne 0) { throw "Training failed. If it says 'out of memory', add -Batch 2 or -Load4Bit, or use -BaseModel Qwen/Qwen3-1.7B." }

# ---------------------------------------------------------------- 4. convert to GGUF
$LlamaSrc = Join-Path $Tools "llama.cpp"
if (-not (Test-Path (Join-Path $LlamaSrc "convert_hf_to_gguf.py"))) {
    Step "Getting llama.cpp conversion scripts"
    if (Get-Command git -ErrorAction SilentlyContinue) {
        git clone --depth 1 https://github.com/ggml-org/llama.cpp $LlamaSrc
    } else {
        $zip = Join-Path $Tools "llama-src.zip"
        Invoke-WebRequest "https://github.com/ggml-org/llama.cpp/archive/refs/heads/master.zip" -OutFile $zip
        Expand-Archive $zip -DestinationPath $Tools -Force
        Rename-Item (Join-Path $Tools "llama.cpp-master") $LlamaSrc
    }
}
if (Test-Path (Join-Path $LlamaSrc ".git")) { git -C $LlamaSrc pull --ff-only }  # newer models need a newer converter
& $Py -m pip install (Join-Path $LlamaSrc "gguf-py")

$Quantize = Get-ChildItem -Path $Tools -Recurse -Filter "llama-quantize.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $Quantize) {
    Step "Downloading llama.cpp Windows tools (llama-quantize.exe)"
    $rel = Invoke-RestMethod "https://api.github.com/repos/ggml-org/llama.cpp/releases/latest" -Headers @{ "User-Agent" = "kids-mam" }
    $asset = $rel.assets | Where-Object { $_.name -match "bin-win-cpu-x64\.zip$" } | Select-Object -First 1
    if (-not $asset) { throw "Could not find the Windows tools in the latest llama.cpp release. Download a *-bin-win-cpu-x64.zip from github.com/ggml-org/llama.cpp/releases into trainer\tools and run again." }
    $zip = Join-Path $Tools $asset.name
    Invoke-WebRequest $asset.browser_download_url -OutFile $zip
    Expand-Archive $zip -DestinationPath (Join-Path $Tools "llama-bin") -Force
    $Quantize = Get-ChildItem -Path $Tools -Recurse -Filter "llama-quantize.exe" | Select-Object -First 1
}

Step "Converting to GGUF"
$F16 = Join-Path $Out "kidsmam-f16.gguf"
& $Py (Join-Path $Trainer "convert.py") --llama-dir $LlamaSrc --merged (Join-Path $Out "merged") --outfile $F16
if ($LASTEXITCODE -ne 0) { throw "Conversion failed." }

Step "Shrinking to $Quant"
$Final = Join-Path $Models "kidsmam-q4_k_m.gguf"
& $Quantize.FullName $F16 $Final $Quant
if ($LASTEXITCODE -ne 0) { throw "Quantize failed." }
Remove-Item $F16 -ErrorAction SilentlyContinue

Write-Host "`nDone!" -ForegroundColor Green
Write-Host "Model file: $Final"
Write-Host "Test answers: $(Join-Path $Out 'samples.json')"
Write-Host "Next: copy kidsmam-q4_k_m.gguf into the 'models' folder on the machine that runs Kids Mam, then restart the model server (scripts/run-llm.sh, or: sudo systemctl restart kidsmam-llm)"
