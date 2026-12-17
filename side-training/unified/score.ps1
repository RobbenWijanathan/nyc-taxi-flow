$deps = (Resolve-Path ../.cache).Path
$prior = (Resolve-Path ..).Path
$here = (Get-Location).Path
docker run --rm --network none `
    --mount "type=bind,src=$prior,dst=/prior,readonly" `
    --mount "type=bind,src=$here,dst=/side" `
    --mount "type=bind,src=$deps,dst=/deps,readonly" `
    -e PYTHONPATH=/deps -e PYTHONDONTWRITEBYTECODE=1 -w /side `
    --entrypoint python3 spark:4.2.0-python3 score.py

exit $LASTEXITCODE
