# Official Python 3.14 on Linux; no native Windows MuJoCo DLLs.
FROM python:3.14-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /academy
COPY pyproject.toml README.md ./
COPY physical_ai_lab ./physical_ai_lab
COPY tests ./tests
RUN python -m pip install --upgrade pip && \
    python -m pip install -e ".[dev]" && \
    (python -m pip install -e ".[studio]" || echo "WARNING: optional MuJoCo Studio not installed; use built-in 3D view") && \
    (python -m physical_ai_lab.ur10e_assets --install || echo "WARNING: official UR10e meshes not available; using labelled collision-geometry fallback") && \
    python -m physical_ai_lab.doctor --json && \
    python -m physical_ai_lab.ur10e_smoke --steps 400 && \
    python -m pytest -q tests/test_ur10e_builtin_view.py tests/test_ur10e_lesson_contract.py tests/test_ur10e_tracking.py tests/test_lab01_one_page.py && \
    python -c "from fastapi.testclient import TestClient; from physical_ai_lab.app import app; assert TestClient(app).get('/api/ur10e/health').status_code == 200"
EXPOSE 8000 8080
CMD ["python", "-m", "uvicorn", "physical_ai_lab.app:app", "--host", "0.0.0.0", "--port", "8000"]
