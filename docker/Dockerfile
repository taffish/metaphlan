# The base is digest-bound; Debian package repositories remain live and may drift.
# On missing packages, inspect the failing source; do not weaken checks or substitute silently.
FROM mambaorg/micromamba:1.5.10-bookworm-slim@sha256:e3797091302382ea841498bc93a7b0a50f7c1448333d5e946d2d1608d0c5f43d AS builder

ARG METAPHLAN_VERSION=4.3
ARG METAPHLAN_TAG=4.3
ARG METAPHLAN_COMMIT=612a852fa5edd5d95ff3600ab020e9decc073dc1
ARG METAPHLAN_SOURCE_URL=https://github.com/biobakery/MetaPhlAn/archive/refs/tags/4.3.tar.gz
ARG METAPHLAN_SOURCE_SHA256=abb28f76e9b4bc33e4ac1b012ca4c1b9a668e03190a378aff3b88808e63d2863
ARG GRAPHLAN_PACKAGE_VERSION=1.1.3.1
ARG GRAPHLAN_CLI_VERSION=1.1.4
ARG GRAPHLAN_COMMIT=dc97f4feb0bb0bf3fa210e2699a86c5e476a647e
ARG GRAPHLAN_SOURCE_URL=https://github.com/biobakery/graphlan/archive/dc97f4feb0bb0bf3fa210e2699a86c5e476a647e.tar.gz
ARG GRAPHLAN_SOURCE_SHA256=a0dcf91295c99eb94352c8a6a980b78f298f8a364dcad1b38f93211df5a4eadb

USER root
ENV DEBIAN_FRONTEND=noninteractive

RUN set -eux; \
    for attempt in 1 2 3 4 5; do \
      if apt-get -o Acquire::Retries=3 update \
       && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
            ca-certificates \
            curl \
            tar; then \
        break; \
      fi; \
      if [ "$attempt" = "5" ]; then exit 1; fi; \
      apt-get clean; \
      rm -rf /var/lib/apt/lists/*; \
      sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/*

USER mambauser

ENV MAMBA_DOWNLOAD_THREADS=1
ENV MAMBA_EXTRACT_THREADS=1
ENV PATH=/opt/conda/bin:${PATH}
ENV PYTHONNOUSERSITE=1

# Exact Conda URLs/hashes bind identity, not future archive availability.
# If an archive disappears, restore the verified bytes or audit a new release.
COPY docker/conda-linux-64.lock /tmp/conda-linux-64.lock
RUN micromamba install -y -n base --file /tmp/conda-linux-64.lock \
    && micromamba clean -a -y \
    && rm -rf /opt/conda/pkgs /home/mambauser/.cache

RUN set -eux; \
    download() { \
      url="$1"; output="$2"; \
      curl --retry 5 --retry-delay 2 --retry-all-errors -fsSL "$url" -o "$output"; \
    }; \
    download "${METAPHLAN_SOURCE_URL}" "/tmp/metaphlan-${METAPHLAN_VERSION}.tar.gz"; \
    echo "${METAPHLAN_SOURCE_SHA256}  /tmp/metaphlan-${METAPHLAN_VERSION}.tar.gz" | sha256sum -c -; \
    mkdir -p /tmp/metaphlan-build; \
    tar -xzf "/tmp/metaphlan-${METAPHLAN_VERSION}.tar.gz" \
      -C /tmp/metaphlan-build --strip-components=1; \
    python -m pip install --no-cache-dir --no-deps --no-build-isolation \
      /tmp/metaphlan-build

RUN set -eux; \
    download() { \
      url="$1"; output="$2"; \
      curl --retry 5 --retry-delay 2 --retry-all-errors -fsSL "$url" -o "$output"; \
    }; \
    download "${GRAPHLAN_SOURCE_URL}" "/tmp/graphlan-${GRAPHLAN_COMMIT}.tar.gz"; \
    echo "${GRAPHLAN_SOURCE_SHA256}  /tmp/graphlan-${GRAPHLAN_COMMIT}.tar.gz" | sha256sum -c -; \
    mkdir -p /tmp/graphlan-build; \
    tar -xzf "/tmp/graphlan-${GRAPHLAN_COMMIT}.tar.gz" \
      -C /tmp/graphlan-build --strip-components=1; \
    grep -F 'install_requires = ["biopython==1.76", "matplotlib>=1.1", "scipy"]' \
      /tmp/graphlan-build/setup.py >/dev/null; \
    sed -i 's/biopython==1\.76/biopython>=1.76/' /tmp/graphlan-build/setup.py; \
    grep -F 'install_requires = ["biopython>=1.76", "matplotlib>=1.1", "scipy"]' \
      /tmp/graphlan-build/setup.py >/dev/null; \
    python -m pip install --no-cache-dir --no-deps --no-build-isolation \
      /tmp/graphlan-build; \
    plot_helper="$(python -c 'import metaphlan, os; print(os.path.join(os.path.dirname(metaphlan.__file__), "utils", "plot_tree_graphlan.py"))')"; \
    grep -F "random.shuffle(color_names_plus, for_shuffle)" "$plot_helper" >/dev/null; \
    sed -i 's/random\.shuffle(color_names_plus, for_shuffle)/random.shuffle(color_names_plus)/' "$plot_helper"; \
    grep -F "random.shuffle(color_names_plus)" "$plot_helper" >/dev/null

USER root

RUN set -eux; \
    mkdir -p \
      /opt/metaphlan/share/doc/metaphlan \
      /opt/metaphlan/share/licenses/graphlan \
      /opt/metaphlan/share/licenses/metaphlan; \
    mkdir -p /tmp/graphlan-src; \
    tar -xzf "/tmp/graphlan-${GRAPHLAN_COMMIT}.tar.gz" \
      -C /tmp/graphlan-src --strip-components=1; \
    install -m 0644 /tmp/metaphlan-build/license.txt \
      /opt/metaphlan/share/licenses/metaphlan/LICENSE.txt; \
    install -m 0644 /tmp/metaphlan-build/CHANGELOG.md \
      /opt/metaphlan/share/doc/metaphlan/CHANGELOG.md; \
    install -m 0644 /tmp/metaphlan-build/README.md \
      /opt/metaphlan/share/doc/metaphlan/upstream-README.md; \
    install -m 0644 /tmp/graphlan-src/license.txt \
      /opt/metaphlan/share/licenses/graphlan/LICENSE.txt; \
    micromamba list -n base > /opt/metaphlan/share/doc/metaphlan/conda-packages.txt; \
    python -m pip freeze > /opt/metaphlan/share/doc/metaphlan/pip-freeze.txt; \
    python -c 'import importlib.metadata as m; rows = sorted("{}=={}".format(d.metadata["Name"], d.version) for d in m.distributions() if d.metadata["Name"]); print("\n".join(rows))' \
      > /opt/metaphlan/share/doc/metaphlan/python-packages.txt; \
    { \
      printf 'upstream_name=MetaPhlAn\n'; \
      printf 'upstream_version=%s\n' "${METAPHLAN_VERSION}"; \
      printf 'upstream_tag=%s\n' "${METAPHLAN_TAG}"; \
      printf 'upstream_commit=%s\n' "${METAPHLAN_COMMIT}"; \
      printf 'upstream_repo=https://github.com/biobakery/MetaPhlAn\n'; \
      printf 'upstream_release=https://github.com/biobakery/MetaPhlAn/releases/tag/%s\n' "${METAPHLAN_TAG}"; \
      printf 'runtime_source_kind=github-tag-source\n'; \
      printf 'runtime_source=%s\n' "${METAPHLAN_SOURCE_URL}"; \
      printf 'runtime_source_sha256=%s\n' "${METAPHLAN_SOURCE_SHA256}"; \
      printf 'dependency_source=conda-forge+bioconda\n'; \
      printf 'graphlan_package_version=%s\n' "${GRAPHLAN_PACKAGE_VERSION}"; \
      printf 'graphlan_cli_version=%s\n' "${GRAPHLAN_CLI_VERSION}"; \
      printf 'graphlan_commit=%s\n' "${GRAPHLAN_COMMIT}"; \
      printf 'graphlan_source=%s\n' "${GRAPHLAN_SOURCE_URL}"; \
      printf 'graphlan_sha256=%s\n' "${GRAPHLAN_SOURCE_SHA256}"; \
      printf 'graphlan_dependency_patch=biopython ==1.76 to >=1.76\n'; \
      printf 'compatibility_patch=plot_tree_graphlan.py Python 3.11+ random.shuffle API\n'; \
      printf 'database_bundled=false\n'; \
    } > /opt/metaphlan/share/doc/metaphlan/source.txt; \
    find /opt/conda -type f \( -name '*.a' -o -name '*.la' \) -delete; \
    find /opt/conda/lib -maxdepth 1 -type f -name '*.a.*' -delete; \
    rm -rf \
      /opt/conda/include \
      /opt/conda/lib/gcc \
      /opt/conda/lib/R/include \
      /opt/conda/libexec/gcc \
      /opt/conda/man \
      /opt/conda/share/doc \
      /opt/conda/share/info \
      /opt/conda/share/man \
      /opt/conda/x86_64-conda-linux-gnu; \
    rm -f \
      /opt/conda/bin/ar \
      /opt/conda/bin/as \
      /opt/conda/bin/c++ \
      /opt/conda/bin/cc \
      /opt/conda/bin/g++ \
      /opt/conda/bin/gcc \
      /opt/conda/bin/gcov* \
      /opt/conda/bin/gfortran \
      /opt/conda/bin/ld \
      /opt/conda/bin/nm \
      /opt/conda/bin/objcopy \
      /opt/conda/bin/objdump \
      /opt/conda/bin/ranlib \
      /opt/conda/bin/readelf \
      /opt/conda/bin/strings \
      /opt/conda/bin/strip \
      /opt/conda/bin/x86_64-conda-linux-gnu-*; \
    rm -rf \
      "/tmp/metaphlan-${METAPHLAN_VERSION}.tar.gz" \
      "/tmp/graphlan-${GRAPHLAN_COMMIT}.tar.gz" \
      /tmp/metaphlan-build \
      /tmp/graphlan-build \
      /tmp/graphlan-src \
      /root/.cache

FROM mambaorg/micromamba:1.5.10-bookworm-slim@sha256:e3797091302382ea841498bc93a7b0a50f7c1448333d5e946d2d1608d0c5f43d

ARG METAPHLAN_VERSION=4.3
ARG METAPHLAN_COMMIT=612a852fa5edd5d95ff3600ab020e9decc073dc1
ARG GRAPHLAN_PACKAGE_VERSION=1.1.3.1
ARG GRAPHLAN_CLI_VERSION=1.1.4
ARG GRAPHLAN_COMMIT=dc97f4feb0bb0bf3fa210e2699a86c5e476a647e

USER root
ENV DEBIAN_FRONTEND=noninteractive

RUN set -eux; \
    for attempt in 1 2 3 4 5; do \
      if apt-get -o Acquire::Retries=3 update \
       && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
            bash \
            bzip2 \
            ca-certificates \
            coreutils \
            findutils \
            grep \
            gzip \
            libx11-6 \
            sed \
            tar \
            xz-utils \
            curl; then \
        break; \
      fi; \
      if [ "$attempt" = "5" ]; then exit 1; fi; \
      apt-get clean; \
      rm -rf /var/lib/apt/lists/*; \
      sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/conda /opt/conda
COPY --from=builder /opt/metaphlan /opt/metaphlan

ENV PATH=/opt/metaphlan/bin:/opt/conda/bin:${PATH}
ENV PYTHONNOUSERSITE=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV MPLBACKEND=Agg

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN set -eux; \
    metaphlan_package_dir="$(python -c 'import metaphlan, os; print(os.path.dirname(metaphlan.__file__))')"; \
    chmod 0755 "${metaphlan_package_dir}/utils/calculate_diversity.R"; \
    ln -sf "${metaphlan_package_dir}/utils/calculate_diversity.R" /usr/local/bin/calculate_diversity.R; \
    for exe in \
      add_metadata_tree.py \
      blastn \
      bowtie2 \
      bowtie2-build \
      bowtie2-inspect \
      create_toy_database.py \
      diamond \
      extract_markers.py \
      fasttree \
      fix_relab_mpa4.py \
      graphlan.py \
      graphlan_annotate.py \
      hclust2.py \
      iqtree \
      mafft \
      makeblastdb \
      mash \
      merge_metaphlan_tables.py \
      merge_vsc_tables.py \
      metaphlan \
      metaphlan2krona.py \
      minimap2 \
      muscle \
      phylophlan \
      phylophlan_write_config_file \
      plot_tree_graphlan.py \
      python \
      python3 \
      raxmlHPC \
      read_fastx.py \
      Rscript \
      run_treeshrink.py \
      sample2markers.py \
      samtools \
      sgb_to_gtdb_profile.py \
      skani \
      strain_transmission.py \
      strainphlan \
      treeshrink.py \
      trimal; do \
      if [ -e "/opt/conda/bin/${exe}" ]; then \
        ln -sf "/opt/conda/bin/${exe}" "/usr/local/bin/${exe}"; \
      fi; \
    done

RUN set -eux; \
    mkdir -p /opt/metaphlan/share/testdata


COPY src/resource_validation.py src/resource_catalog.json /opt/metaphlan/share/
COPY docker/metaphlan-db /opt/metaphlan/bin/metaphlan-db
COPY docker/metaphlan-launch.py /opt/metaphlan/bin/metaphlan
COPY docker/metaphlan-check.py docker/resource_fixture.py docker/test-resources.py /opt/metaphlan/share/testdata/

# Keep build gates lightweight: identity, imports, help and traversal permissions.
# Analysis, database transactions, R plots and all read-only/backend tests run later.
RUN set -eu; \
    chmod 0755 /opt/metaphlan /opt/metaphlan/bin /opt/metaphlan/share /opt/metaphlan/share/testdata; \
    chmod 0755 /opt/metaphlan/bin/*; \
    chmod 0644 /opt/metaphlan/share/*.py /opt/metaphlan/share/*.json /opt/metaphlan/share/testdata/*.py; \
    ln -s /opt/conda/bin/metaphlan /opt/metaphlan/bin/metaphlan-upstream; \
    python -c 'import importlib.metadata as md; from metaphlan import metaphlan as m; import Bio, biom, dendropy, h5py, numpy, pandas, pysam, scipy; assert m.__version__ == "4.3"; assert md.version("metaphlan") == "4.3"; assert md.version("graphlan") == "1.1.3.1"'; \
    python -m pip check; \
    metaphlan --help > /tmp/metaphlan-help; \
    grep -F -- --stat_q_egb /tmp/metaphlan-help; \
    metaphlan-db --help; \
    dpkg-query -W > /opt/metaphlan/share/doc/metaphlan/system-packages.tsv; \
    chmod 0644 /opt/metaphlan/share/doc/metaphlan/system-packages.tsv; \
    rm /tmp/metaphlan-help

WORKDIR /tmp
ENV TAFFISH_ENV=TAFFISH TAFFISH_NAME=metaphlan
# PATH is fully declared above; base activation would shadow the guarded launcher.
ENTRYPOINT []
CMD ["metaphlan", "--help"]
