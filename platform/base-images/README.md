# Base Images

This internal module builds the heavily-cached "foundations" that `templates/flask-app` and other apps inherit `FROM`.

## `local/python-uv-base`
- Based on `python:3.12-slim`
- Installs `uv`, Git, Build-Essential, LibPQ.
- Caches natively inside `/root/.local`.
- Drastically reduces build time (often 70-90% faster than standard `pip install`).

## `local/ai-base` 
- Extends the `python-uv-base`.
- Implements `HF_HOME=/root/.cache/huggingface` meaning heavy NLP weights stay strictly cached.
- Installs robust math, matrix, and ML frameworks inside system-level parameters.
- Exposes `8888` natively mapped to Jupyter instances.

*Run `make build-base` and `make build-ai-base` from the root layer to compile these to your local Docker registry.*
