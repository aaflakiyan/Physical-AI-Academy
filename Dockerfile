# Reproducible CPU-only Academy. Docker installs Python/MuJoCo in the image;
# learners never need to run pip on the host machine.
FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1
WORKDIR /academy

# Tests inspect the written beginner lesson and README. These files must
# be present inside Docker, not merely in the Git checkout.
COPY pyproject.toml README.md ./
COPY physical_ai_lab ./physical_ai_lab
COPY docs ./docs
COPY tests ./tests

# Separate build steps make the *actual* failing command visible in Docker
# output; avoid one long chained RUN whose exit code is hard to diagnose.
RUN python -m pip install --upgrade pip
RUN python -m pip install -e ".[dev]"

# The built-in WebGL/Canvas visualisation runs on port 8000 without Studio.
# Developers may opt in when building with --build-arg INSTALL_STUDIO=1.
ARG INSTALL_STUDIO=0
RUN if [ "$INSTALL_STUDIO" = "1" ]; then \
      python -m pip install -e ".[studio]"; \
    fi

# Verified visual meshes are optional; a labelled collision-geometry fallback
# still uses actual MuJoCo robot dynamics.
RUN python -m physical_ai_lab.ur10e_assets --install || \
    echo "WARNING: verified UR10e meshes unavailable; collision-geometry fallback will be used"

# These are real environment, physics, learning-contract and API checks.
# Fail at the precise stage instead of shipping a misleading untested image.
RUN python -m physical_ai_lab.doctor --json
RUN python -m physical_ai_lab.ur10e_smoke --steps 400
RUN python -m pytest -q -ra \
      tests/test_ur10e_builtin_view.py \
      tests/test_ur10e_lesson_contract.py \
      tests/test_ur10e_tracking.py \
      tests/test_lab01_one_page.py \
      tests/test_lab01_tracking_quality.py
RUN python -c "from fastapi.testclient import TestClient; from physical_ai_lab.app import app; assert TestClient(app).get('/api/ur10e/health').status_code == 200"

EXPOSE 8000 8080
CMD ["python", "-m", "uvicorn", "physical_ai_lab.app:app", "--host", "0.0.0.0", "--port", "8000"]
