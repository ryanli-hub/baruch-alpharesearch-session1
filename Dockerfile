FROM ubuntu:24.04

# Avoid interactive prompts during package installation.
ENV DEBIAN_FRONTEND=noninteractive

# Install basic Linux tools.
RUN apt-get update && apt-get install -y --no-install-recommends \
    bash \
    ca-certificates \
    curl \
    git \
    bzip2 \
    && rm -rf /var/lib/apt/lists/*

# Install Miniconda silently.
# -b = batch mode, no prompts
# -p = install prefix
ENV CONDA_DIR=/opt/conda
RUN curl -fsSL https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -o /tmp/miniconda.sh \
    && bash /tmp/miniconda.sh -b -p ${CONDA_DIR} \
    && rm /tmp/miniconda.sh \
    && ${CONDA_DIR}/bin/conda clean -afy

ENV PATH=${CONDA_DIR}/bin:${PATH}

WORKDIR /app

COPY environment.yml .
RUN conda env create -f environment.yml && conda clean -afy

# Make the conda environment the default Python.
SHELL ["conda", "run", "-n", "sip-session1", "/bin/bash", "-c"]

COPY . .

CMD ["bash"]
