FROM julia:1.13.5-bookworm

ARG NB_USER
ARG NB_UID
ENV USER=${NB_USER}
ENV HOME=/home/${NB_USER}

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
    && /opt/venv/bin/pip install --no-cache-dir jupyterlab jupytext jupyter-server-proxy

RUN adduser --disabled-password \
        --gecos "Default user" \
        --uid ${NB_UID} \
        ${NB_USER} \
    && mkdir -p /opt/pluto \
    && chown -R ${NB_USER} /opt/pluto

COPY binder/pluto /opt/pluto
RUN /opt/venv/bin/pip install --no-cache-dir /opt/pluto

WORKDIR ${HOME}
USER ${USER}

ENV PATH=/opt/venv/bin:${HOME}/.cargo/bin:${PATH}
ENV CARGO_HOME=${HOME}/.cargo
ENV RUSTUP_HOME=${HOME}/.rustup

RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs \
        | sh -s -- -y --profile minimal --default-toolchain stable \
    && rustup component add rust-src

RUN cargo install --locked evcxr_jupyter \
    && evcxr_jupyter --install

RUN julia --project="${HOME}/.pluto-env" -e \
    'using Pkg; Pkg.add(PackageSpec(name="Pluto", version="1")); Pkg.precompile()'

COPY --chown=${NB_UID}:${NB_UID} examples/julia /tmp/julia-examples
RUN julia --project=/tmp/julia-examples -e \
        'using Pkg; Pkg.instantiate(); Pkg.precompile(); using JuMP, HiGHS, Optim, Clarabel' \
    && rm -rf /tmp/julia-examples

COPY --chown=${NB_UID}:${NB_UID} examples/rust /tmp/rust-examples
RUN cargo fetch --locked --manifest-path /tmp/rust-examples/Cargo.toml \
    && rm -rf /tmp/rust-examples

USER root
RUN /opt/venv/bin/pip install --no-cache-dir notebook
USER ${USER}

COPY --chown=${NB_UID}:${NB_UID} . ${HOME}
