$ErrorActionPreference = 'Stop'
$parent = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
docker run --rm --network none `
    --hostname localhost --cpus 2 --memory 4g `
    --mount "type=bind,src=$parent,dst=/previous,readonly" `
    --mount "type=bind,src=$PSScriptRoot,dst=/output" `
    -e PYTHONPATH=/previous/.cache -e PYTHONDONTWRITEBYTECODE=1 `
    -e SPARK_LOCAL_IP=127.0.0.1 `
    --entrypoint /opt/spark/bin/spark-submit spark:4.2.0-python3 `
    --master 'local[2]' --driver-memory 2g --conf spark.ui.enabled=false `
    /output/pairs.py
exit $LASTEXITCODE
