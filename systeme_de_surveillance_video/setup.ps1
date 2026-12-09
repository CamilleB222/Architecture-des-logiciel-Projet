# 0. Retirer la variable d'environnement virtuelle active
$env:VIRTUAL_ENV = $null

# 1. Installer uv s'il n'est pas présent
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "Installation de uv..."
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
}

# 2. Créer un projet minimal si aucun pyproject.toml n'existe
if (-not (Test-Path "pyproject.toml")) {
    uv init --bare
}

# 3. Synchroniser les dépendances de base sans toucher aux paquets GPU
uv sync --no-install-package torch --no-install-package torchvision --no-install-package torchaudio --no-install-package cupy-cuda12x --no-install-package cupy-cuda13x

# 4. Installer PyTorch avec détection automatique du GPU (CUDA / ROCm / XPU / CPU)
uv pip install torch torchvision torchaudio --torch-backend=auto

# 5. Installer CuPy si CUDA est disponible (aligné sur la version CUDA de PyTorch)
$torchCuda = uv run --no-sync python -c "import torch; print(torch.version.cuda or '')" 2>$null
if ($torchCuda) {
    Write-Host "Installation de CuPy pour CUDA $torchCuda..."
    if ($torchCuda.StartsWith("13.")) {
        uv pip install "cupy-cuda13x>=14.2.0" "nvidia-cuda-nvrtc" "nvidia-cuda-runtime"
    } else {
        uv pip install "cupy-cuda12x>=14.2.0" "nvidia-cuda-nvrtc-cu12" "nvidia-cuda-runtime-cu12"
    }
}

# 6. Vérifier le matériel détecté
uv run --no-sync python -c @"
import torch
print('PyTorch:', torch.__version__, '| CUDA:', torch.cuda.is_available())
try:
    import cupy as cp
    print('CuPy:', cp.__version__, '| GPU:', cp.cuda.runtime.getDeviceCount())
except ImportError:
    print('CuPy: non installé')
"@