param([string]$Run = "control")
$ErrorActionPreference = 'Stop'
if ($Run -notmatch '^[a-zA-Z0-9_-]+$') { throw 'Choose a simple new run name.' }
if (Test-Path (Join-Path $PSScriptRoot $Run)) { throw 'That run already exists. Choose another name.' }
$data = (Resolve-Path (Join-Path $PSScriptRoot '../../dataset')).Path
$deps = (Resolve-Path (Join-Path $PSScriptRoot '../.cache')).Path
$prior = (Resolve-Path (Join-Path $PSScriptRoot '../run1')).Path
docker run `
    --mount "type=bind,src=$prior,dst=/prior,readonly"  --rm --network none `
    --hostname localhost --cpus 2 --memory 4g `
    --mount "type=bind,src=$data,dst=/data,readonly" `
    --mount "type=bind,src=$PSScriptRoot,dst=/side" `
    --mount "type=bind,src=$deps,dst=/deps,readonly" `
    -e PYTHONPATH=/deps -e PYTHONDONTWRITEBYTECODE=1 `
    -e SPARK_LOCAL_IP=127.0.0.1 -e OPENBLAS_NUM_THREADS=1 `
    --entrypoint /opt/spark/bin/spark-submit spark:4.2.0-python3 `
    --master 'local[2]' --driver-memory 2g --conf spark.ui.enabled=false `
    /side/control.py /data "/side/$Run"
exit $LASTEXITCODE
