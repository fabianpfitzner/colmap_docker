# Base image with NVIDIA CUDA support for GPU-accelerated COLMAP processing
FROM nvidia/cuda:12.2.0-devel-ubuntu22.04

# COLMAP version to build (use 'dev' for latest development version or a specific commit hash/tag)
ARG COLMAP_VERSION=dev
# CUDA compute capability for target GPU (75 = RTX 2000 series, 86 = RTX 3000 series, 89 = RTX 4000 series)
ARG CUDA_ARCHITECTURES=75
# Required for Qt applications in headless environments
ENV QT_XCB_GL_INTEGRATION=xcb_egl

# Prevent interactive prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive

# Install COLMAP dependencies
# - Build tools: git, cmake, ninja-build, build-essential
# - Core libraries: boost (program-options, filesystem, graph, system)
# - Math/geometry: eigen3, CGAL, ceres-solver
# - Computer vision: flann, freeimage
# - Sparse matrix: metis
# - Utilities: glog, sqlite3, gtest
# - GUI/rendering: glew, Qt5
RUN apt-get update && apt-get install -y \
    git \
    cmake \
    ninja-build \
    build-essential \
    libboost-program-options-dev \
    libboost-filesystem-dev \
    libboost-graph-dev \
    libboost-system-dev \
    libeigen3-dev \
    libflann-dev \
    libfreeimage-dev \
    libmetis-dev \
    libgoogle-glog-dev \
    libgtest-dev \
    libsqlite3-dev \
    libglew-dev \
    qtbase5-dev \
    libqt5opengl5-dev \
    libcgal-dev \
    libceres-dev

# Build and install COLMAP from source
# Clone repository, checkout specified version, build with Ninja, and clean up
RUN git clone https://github.com/colmap/colmap.git
RUN cd colmap && \
    git reset --hard ${COLMAP_VERSION} && \
    mkdir build && \
    cd build && \
    cmake .. -GNinja -DCMAKE_CUDA_ARCHITECTURES=${CUDA_ARCHITECTURES} && \
    ninja && \
    ninja install && \
    cd .. && rm -rf colmap

# Install Miniconda for Python environment management
RUN apt-get install wget
RUN wget -q -O ~/miniconda.sh https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh \
 && chmod +x ~/miniconda.sh \
 && ~/miniconda.sh -b -p /usr/miniconda \
 && rm ~/miniconda.sh
ENV PATH=/usr/miniconda/bin:$PATH
ENV CONDA_AUTO_UPDATE_CONDA=false

# Create Python 3.8 environment for video processing scripts
RUN conda install -y conda-build \
 && conda create -y --name python38 python=3.8 \
 && conda clean -ya
ENV CONDA_DEFAULT_ENV=python38
ENV CONDA_PREFIX=/usr/miniconda/envs/$CONDA_DEFAULT_ENV
ENV PATH=$CONDA_PREFIX/bin:$PATH

# Install OpenCV for video frame extraction
RUN pip install opencv-python
