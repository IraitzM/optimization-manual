FROM julia:1.13.5-bookworm AS julia

FROM rust:trixie

ARG NB_USER
ARG NB_UID
ENV USER=${NB_USER}
ENV HOME=/home/${NB_USER}

COPY --from=julia /usr/local/julia /usr/local/julia

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        ca-certificates \
        clang \
        cmake \
        curl \
        gfortran \
        git \
        libclang-dev \
        liblapack-dev \
        libopenblas-dev \
        pkg-config \
        python3 \
        python3-pip \
        python3-venv \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir jupyterlab notebook jupytext jupyter-server-proxy

RUN adduser --disabled-password \
        --gecos "Default user" \
        --uid ${NB_UID} \
        ${NB_USER} \
    && mkdir -p /opt/pluto \
    && chown -R ${NB_USER} /opt/pluto

COPY binder/pluto /opt/pluto
RUN /opt/venv/bin/pip install --no-cache-dir /opt/pluto

RUN rustup component add rust-src \
    && curl -fsSL https://github.com/evcxr/evcxr/releases/download/v0.22.0/evcxr_jupyter-v0.22.0-x86_64-unknown-linux-gnu.tar.gz \
        | tar -xz -C /usr/local/bin --strip-components=1 \
            evcxr_jupyter-v0.22.0-x86_64-unknown-linux-gnu/evcxr_jupyter \
    && chmod +x /usr/local/bin/evcxr_jupyter

WORKDIR ${HOME}
USER ${USER}

ENV PATH=/usr/local/julia/bin:/opt/venv/bin:/usr/local/cargo/bin:${PATH}
ENV CARGO_HOME=${HOME}/.cargo
ENV RUSTUP_HOME=/usr/local/rustup
ENV JULIA_NUM_PRECOMPILE_TASKS=1

RUN evcxr_jupyter --install

RUN JULIA_PKG_PRECOMPILE_AUTO=0 julia --project="${HOME}/.pluto-env" -e \
    'using Pkg; Pkg.add(PackageSpec(name="Pluto", version="1")); Pkg.precompile()'

COPY --chown=${NB_UID}:${NB_UID} examples/julia /tmp/julia-examples
RUN JULIA_PKG_PRECOMPILE_AUTO=0 julia --project=/tmp/julia-examples -e \
        'using Pkg; Pkg.instantiate(); Pkg.precompile(); using JuMP, HiGHS, Optim, Clarabel' \
    && rm -rf /tmp/julia-examples

COPY --chown=${NB_UID}:${NB_UID} examples/rust /tmp/rust-examples
# Clarabel's SDP feature normally downloads OpenBLAS; use the system library.
COPY --chown=${NB_UID}:${NB_UID} binder/patch_vendor.py /tmp/patch_vendor.py
RUN CARGO_HOME=/tmp/cargo-home cargo vendor --locked \
        --manifest-path /tmp/rust-examples/Cargo.toml "${HOME}/.cargo-vendor" \
        > /tmp/cargo-vendor-config.toml \
    && python3 /tmp/patch_vendor.py "${HOME}/.cargo-vendor" \
    && mkdir -p "${HOME}/.cargo" \
    && cp /tmp/cargo-vendor-config.toml "${HOME}/.cargo/config.toml" \
    && rm -rf /tmp/rust-examples /tmp/cargo-home /tmp/cargo-vendor-config.toml /tmp/patch_vendor.py

ENV CARGO_NET_OFFLINE=true
ENV CARGO_BUILD_JOBS=1

COPY --chown=${NB_UID}:${NB_UID} . ${HOME}
