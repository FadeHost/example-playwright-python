FROM python:3.15-slim-trixie

# Browsers go to a fixed folder that every user can read: FadeHost runs the
# app as an unprivileged user (uid 10001), not as the root user that installs
# them here.
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app
COPY requirements.txt ./

# libatomic1 is needed by Playwright's own driver. `--with-deps` installs the
# system libraries Chromium needs, and `--only-shell` takes the headless build
# only, which is smaller than full Chromium.
RUN apt-get update \
 && apt-get install -y --no-install-recommends libatomic1 \
 && pip install -r requirements.txt \
 && playwright install --with-deps --only-shell chromium \
 && chmod -R a+rX /ms-playwright \
 && rm -rf /var/lib/apt/lists/*

COPY . .

USER 10001:10001
CMD ["python", "main.py"]
