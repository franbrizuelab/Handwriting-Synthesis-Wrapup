FROM docker.io/tensorflow/tensorflow:1.15.5-py3

# System deps:
# - inkscape: high-fidelity SVG -> PNG export
# - fontconfig/fonts: generally useful for SVG rendering toolchains
RUN apt-get update \
  && apt-get install -y --no-install-recommends \
    inkscape \
    fontconfig \
    fonts-dejavu-core \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Python deps (tensorflow is already provided by the base image).
COPY requirements.lock /tmp/requirements.lock
RUN python -m pip install --no-cache-dir --upgrade pip \
  && python -m pip install --no-cache-dir -r /tmp/requirements.lock

# Copy repo (you can also bind-mount over /app when running).
COPY . /app

ENV TF_CPP_MIN_LOG_LEVEL=2


