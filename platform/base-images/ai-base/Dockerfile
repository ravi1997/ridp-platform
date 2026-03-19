FROM local/python-uv-base:latest
USER root

# Install additional system dependencies required by ML/AI libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Environment variables for caching and configuration (updated to appuser homedir)
ENV HF_HOME=/home/appuser/.cache/huggingface \
    TRANSFORMERS_CACHE=/home/appuser/.cache/huggingface/hub \
    JUPYTER_PORT=8888

# Install JupyterLab and common ML/AI libraries globally via uv (as root for --system)
RUN uv pip install --system --no-cache \
    jupyterlab \
    numpy \
    pandas \
    scikit-learn \
    scipy \
    matplotlib \
    transformers \
    datasets \
    accelerate \
    sentence-transformers \
    faiss-cpu \
    pillow \
    opencv-python-headless \
    langchain

# Fix permissions for appuser home directory and runtime directories
RUN mkdir -p /home/appuser/.cache && \
    chown -R appuser:appuser /home/appuser && \
    chmod -R 755 /usr/local/lib/python3.12/site-packages

USER appuser

# Expose Jupyter port
EXPOSE ${JUPYTER_PORT}

# Default command to run JupyterLab
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--NotebookApp.token=''", "--NotebookApp.password=''"]
