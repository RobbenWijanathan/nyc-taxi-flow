param([ValidateSet("one", "two")]$worker)
$ErrorActionPreference = 'Stop'
$data = (Resolve-Path ../../dataset).Path
$deps = (Resolve-Path ../.cache).Path
docker run --rm --network none `
    --hostname localhost --cpus 3 --memory 6g `
    --mount "type=bind,src=$data,dst=/data,readonly" `
    --mount "type=bind,src=$PSScriptRoot,dst=/side" `
    --mount "type=bind,src=$deps,dst=/deps,readonly" `
    -e PYTHONPATH=/deps -e PYTHONDONTWRITEBYTECODE=1 `
    -e SPARK_LOCAL_IP=127.0.0.1 -e OPENBLAS_NUM_THREADS=1 `
    --entrypoint /opt/spark/bin/spark-submit spark:4.2.0-python3 `
    --master 'local[2]' --driver-memory 4g --conf spark.ui.enabled=false `
    /side/train.py /data "/side/$worker" *> "$worker.log"
exit $LASTEXITCODE
