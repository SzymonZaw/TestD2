param(
    [string]$DatasetId = "lerobot/svla_so100_pickplace",
    [string]$OutputDir = "outputs/train/smolvla-so100-pickplace-pilot-100steps"
)

$ErrorActionPreference = "Stop"

Write-Host "=== SmolVLA pilot: read-only preflight ==="
python scripts/smolvla_pilot_preflight.py --dataset-id $DatasetId --dataset-revision 728583b5eaf9e739a7f119e2def466fa1d552402 --require-cuda
if ($LASTEXITCODE -ne 0) {
    throw "Preflight failed. Training was not started."
}

if (Test-Path $OutputDir) {
    throw "Output directory already exists: $OutputDir. Choose a new -OutputDir; existing results will not be overwritten."
}

Write-Host ""
Write-Host "Pilot settings:"
Write-Host "  Base checkpoint: lerobot/smolvla_base"
Write-Host "  Dataset:         $DatasetId"
Write-Host "  Steps:           100 (pipeline smoke test only)"
Write-Host "  Batch size:      1"
Write-Host "  Device:          CUDA"
Write-Host "  Camera mapping:  top -> camera1, wrist -> camera2"
Write-Host "  Missing camera:  1 masked slot (no image duplication)"
Write-Host "  Hub upload:      disabled"
Write-Host "  W&B logging:     disabled"
Write-Host "  Robot execution: disabled"
Write-Host "  Output:          $OutputDir"
Write-Host ""
$confirmation = Read-Host "To start this local 100-step training run, type PILOT"
if ($confirmation -cne "PILOT") {
    Write-Host "Cancelled. No training was started."
    exit 0
}

$renameMap = '{"observation.images.top":"observation.images.camera1","observation.images.wrist":"observation.images.camera2"}'
$trainArgs = @(
    "--policy.path=lerobot/smolvla_base",
    "--dataset.repo_id=$DatasetId",
    "--dataset.revision=728583b5eaf9e739a7f119e2def466fa1d552402",
    "--rename_map=$renameMap",
    "--policy.empty_cameras=1",
    "--batch_size=1",
    "--num_workers=0",
    "--steps=100",
    "--policy.scheduler_warmup_steps=10",
    "--policy.scheduler_decay_steps=100",
    "--save_checkpoint=true",
    "--save_freq=100",
    "--output_dir=$OutputDir",
    "--job_name=smolvla-so100-pickplace-pilot",
    "--policy.device=cuda",
    "--policy.push_to_hub=false",
    "--wandb.enable=false"
)

& lerobot-train @trainArgs
if ($LASTEXITCODE -ne 0) {
    throw "lerobot-train failed with exit code $LASTEXITCODE. Inspect the training log and output directory."
}

Write-Host ""
Write-Host "Training process completed. This is not task-performance evidence."
Write-Host "Next inspect: $OutputDir/checkpoints/000100/pretrained_model"
