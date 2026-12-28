# Debian trixie-slim. Resolve both native manifests before changing the
# index digest. Restore a missing base by digest or revalidate both builds.
FROM debian:trixie-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979 AS base

# The signed trixie indexes can advance independently of the base image.
# For a retired package use a verified Debian snapshot matching the recorded
# versions and repeat the ABI, license and smoke checks on both architectures.
RUN apt-get -o Acquire::Retries=3 update \
 && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
        libdeflate0 libhwy1t64 libisal2 python3 python-is-python3 \
 && rm -rf /var/lib/apt/lists/*

FROM base AS build
# These development packages use the same signed trixie repositories.
# Resolve version skew against the runtime package list before rebuilding.
RUN apt-get -o Acquire::Retries=3 update \
 && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
        ca-certificates curl g++ libdeflate-dev libhwy-dev libisal-dev make \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /build
# v0.7.1. A changed archive must be checked against this commit's tree and
# notices. Recover the original bytes from a trusted copy if necessary.
RUN curl -fLsS --retry 3 --connect-timeout 30 --max-time 180 \
        https://codeload.github.com/OpenGene/fastplong/tar.gz/b3b0da05c164959f7dc1762c0901f46975549c97 \
        -o source.tar.gz \
 && echo '8c8e7c1778533979db515374b1ea3df956dbd7f05ce57af69c4b2105e2c7196a  source.tar.gz' | sha256sum -c - \
 && tar -xzf source.tar.gz --strip-components=1 \
 && make -j2 \
 && make install PREFIX=/stage \
 && strip --strip-debug /stage/bin/fastplong \
 && install -m 0755 parallel.py /stage/bin/parallel.py

FROM base
ENV TAFFISH_ENV=TAFFISH TAFFISH_NAME=fastplong PYTHONDONTWRITEBYTECODE=1

RUN install -d -m 0755 /usr/local/share/fastplong
COPY --from=build /stage/bin/ /usr/local/bin/
COPY LICENSE docker/THIRD-PARTY.txt docker/smoke.py /usr/local/share/fastplong/
RUN test -x /usr/local/bin/fastplong \
 && test -x /usr/local/bin/parallel.py \
 && python3 /usr/local/share/fastplong/smoke.py cli \
 && python3 /usr/local/share/fastplong/smoke.py files
