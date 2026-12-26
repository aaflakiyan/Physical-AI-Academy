# Reproducible CPU-only Academy. Docker installs Python/MuJoCo in the image;
# learners never need to run pip on the host machine.
FROM python:3.14-slim

# Software OpenGL renders the actual MuJoCo scene entirely on the CPU.
# No NVIDIA GPU, local OpenGL installation, or second browser port needed.
RUN apt-get update && apt-get install -y --no-install-recommends \
      libosmesa6 libgl1 libglfw3 libglew2.2 && \
    rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    MUJOCO_GL=osmesa \
    PYOPENGL_PLATFORM=osmesa
WORKDIR /academy

# Tests inspect the written beginner lesson and README. These files must
# be present inside Docker, not merely in the Git checkout.
COPY pyproject.toml README.md ./
COPY physical_ai_lab ./physical_ai_lab
COPY docs ./docs
COPY tests ./tests
COPY .github/workflows ./.github/workflows

# Separate build steps make the *actual* failing command visible in Docker
# output; avoid one long chained RUN whose exit code is hard to diagnose.
RUN python -m pip install --upgrade pip
RUN python -m pip install -e ".[dev,render]"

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

# A Docker image is an installation, not an evaluation result.
# Never block first launch because a tracking benchmark or optional camera
# test fails. Let the Academy start and make runtime errors visible instead.
# CI and the explicit learner validation command still run the full tests.
RUN python -m compileall -q physical_ai_lab

EXPOSE 8000 8080
CMD ["python", "-m", "uvicorn", "physical_ai_lab.app:app", "--host", "0.0.0.0", "--port", "8000"]
