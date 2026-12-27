FROM debian:12-slim@sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    build-essential cmake ninja-build git ca-certificates coreutils procps util-linux \
    python3 python3-numpy python3-pandas python3-matplotlib python3-venv \
    clang-16 libomp-16-dev libclang-rt-16-dev fonts-dejavu-core \
    && apt-get clean && rm -rf /var/lib/apt/lists/* \
    && git config --system --add safe.directory '*'
ENV TZ=Asia/Ho_Chi_Minh OMP_DYNAMIC=FALSE OMP_PROC_BIND=close OMP_PLACES=cores \
    MPLBACKEND=Agg PYTHONUNBUFFERED=1
WORKDIR /work
