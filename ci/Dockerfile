FROM python:3.12-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8

RUN apt-get update && apt-get install -y --no-install-recommends \
    autoconf \
    automake \
    build-essential \
    ccache \
    cmake \
    gettext \
    git \
    libffi-dev \
    libltdl-dev \
    libncurses-dev \
    libssl-dev \
    libtool \
    openjdk-17-jdk-headless \
    patch \
    pkg-config \
    unzip \
    zip \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

RUN python -m pip install --no-cache-dir --upgrade 'pip<26' 'Cython<3.0' wheel buildozer

WORKDIR /app
ENTRYPOINT ["/bin/bash", "-lc"]
