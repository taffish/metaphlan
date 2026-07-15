FROM mambaorg/micromamba:1.5.10-bookworm-slim AS builder

ARG METAPHLAN_VERSION=4.2.5
ARG METAPHLAN_TAG=4.2.5
ARG METAPHLAN_COMMIT=bd764e4cedce407a5daeea38bc072b19b521548d
ARG METAPHLAN_WHEEL_URL=https://files.pythonhosted.org/packages/cb/f0/ca9c847c46822a6b987b139b72a028fdd60c943099d8d750eed3ffa917f6/metaphlan-4.2.5-py3-none-any.whl
ARG METAPHLAN_WHEEL_SHA256=4b5e5c6472c2527751c5ffb08fa0d4bd80b5a06400868c169cd97ebee59bb655
ARG METAPHLAN_SDIST_URL=https://files.pythonhosted.org/packages/ba/87/9d2d65fff3001bcb5d7ea2da0437140553f5aa315166780e6d102e95f218/metaphlan-4.2.5.tar.gz
ARG METAPHLAN_SDIST_SHA256=5bc18f3a95f00ab5978f9d7473f1dad7f28cdbb4be3b4bb69f049a4e49570f8f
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

RUN set -eux; \
    for attempt in 1 2 3; do \
      micromamba clean -a -y || true; \
      rm -rf /opt/conda/pkgs/*; \
      if micromamba install -y -n base \
          -c conda-forge -c bioconda \
          pip \
          setuptools \
          wheel \
          "python>=3.9" \
          "bowtie2>=2.3.0" \
          "minimap2>=2.26" \
          dendropy \
          numpy \
          "phylophlan>=3.1" \
          biom-format \
          matplotlib-base \
          biopython \
          pandas \
          scipy \
          requests \
          "blast>=2.6.0" \
          "muscle>=3.8.1551" \
          pysam \
          "raxml>=8.2.10" \
          "samtools>=1.9" \
          "r-base>=4" \
          r-essentials \
          r-optparse \
          "r-rbiom>=3.1.0" \
          r-ape \
          r-compositions \
          r-biocmanager \
          bioconductor-microbiome \
          h5py \
          cmseq \
          hclust2; then \
        break; \
      fi; \
      if [ "$attempt" = "3" ]; then exit 1; fi; \
      sleep 10; \
    done; \
    micromamba clean -a -y; \
    rm -rf /opt/conda/pkgs /home/mambauser/.cache

RUN set -eux; \
    download() { \
      url="$1"; output="$2"; \
      curl --retry 5 --retry-delay 2 --retry-all-errors -fsSL "$url" -o "$output"; \
    }; \
    download "${METAPHLAN_WHEEL_URL}" "/tmp/metaphlan-${METAPHLAN_VERSION}-py3-none-any.whl"; \
    echo "${METAPHLAN_WHEEL_SHA256}  /tmp/metaphlan-${METAPHLAN_VERSION}-py3-none-any.whl" | sha256sum -c -; \
    download "${METAPHLAN_SDIST_URL}" "/tmp/metaphlan-${METAPHLAN_VERSION}.tar.gz"; \
    echo "${METAPHLAN_SDIST_SHA256}  /tmp/metaphlan-${METAPHLAN_VERSION}.tar.gz" | sha256sum -c -; \
    python -m pip install --no-cache-dir --no-deps \
      "/tmp/metaphlan-${METAPHLAN_VERSION}-py3-none-any.whl"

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

ARG METAPHLAN_GITHUB_SOURCE_URL=https://github.com/biobakery/MetaPhlAn/archive/refs/tags/4.2.5.tar.gz
ARG METAPHLAN_GITHUB_SOURCE_SHA256=aff4456a07de26e2956a04feb87233459bd56c2c5e867c972a3be2e3bc72cf78

RUN set -eux; \
    mkdir -p \
      /opt/metaphlan/share/doc/metaphlan \
      /opt/metaphlan/share/licenses/graphlan \
      /opt/metaphlan/share/licenses/metaphlan; \
    curl --retry 5 --retry-delay 2 --retry-all-errors -fsSL \
      "${METAPHLAN_GITHUB_SOURCE_URL}" \
      -o "/tmp/metaphlan-${METAPHLAN_VERSION}-github.tar.gz"; \
    echo "${METAPHLAN_GITHUB_SOURCE_SHA256}  /tmp/metaphlan-${METAPHLAN_VERSION}-github.tar.gz" \
      | sha256sum -c -; \
    mkdir -p /tmp/metaphlan-src; \
    tar -xzf "/tmp/metaphlan-${METAPHLAN_VERSION}-github.tar.gz" \
      -C /tmp/metaphlan-src --strip-components=1; \
    mkdir -p /tmp/graphlan-src; \
    tar -xzf "/tmp/graphlan-${GRAPHLAN_COMMIT}.tar.gz" \
      -C /tmp/graphlan-src --strip-components=1; \
    install -m 0644 /tmp/metaphlan-src/license.txt \
      /opt/metaphlan/share/licenses/metaphlan/LICENSE.txt; \
    install -m 0644 /tmp/metaphlan-src/CHANGELOG.md \
      /opt/metaphlan/share/doc/metaphlan/CHANGELOG.md; \
    install -m 0644 /tmp/metaphlan-src/README.md \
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
      printf 'runtime_source=%s\n' "${METAPHLAN_WHEEL_URL}"; \
      printf 'runtime_sha256=%s\n' "${METAPHLAN_WHEEL_SHA256}"; \
      printf 'pypi_sdist=%s\n' "${METAPHLAN_SDIST_URL}"; \
      printf 'pypi_sdist_sha256=%s\n' "${METAPHLAN_SDIST_SHA256}"; \
      printf 'upstream_source=%s\n' "${METAPHLAN_GITHUB_SOURCE_URL}"; \
      printf 'upstream_source_sha256=%s\n' "${METAPHLAN_GITHUB_SOURCE_SHA256}"; \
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
    rm -rf \
      /opt/conda/include \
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
      "/tmp/metaphlan-${METAPHLAN_VERSION}-py3-none-any.whl" \
      "/tmp/metaphlan-${METAPHLAN_VERSION}.tar.gz" \
      "/tmp/metaphlan-${METAPHLAN_VERSION}-github.tar.gz" \
      "/tmp/graphlan-${GRAPHLAN_COMMIT}.tar.gz" \
      /tmp/graphlan-build \
      /tmp/graphlan-src \
      /tmp/metaphlan-src \
      /root/.cache

FROM mambaorg/micromamba:1.5.10-bookworm-slim

ARG METAPHLAN_VERSION=4.2.5
ARG METAPHLAN_COMMIT=bd764e4cedce407a5daeea38bc072b19b521548d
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
            xz-utils; then \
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

ENV PATH=/opt/conda/bin:${PATH}
ENV PYTHONNOUSERSITE=1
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

RUN cat > /opt/metaphlan/share/testdata/metaphlan-smoke.sh <<'EOF'
#!/bin/sh
set -eux

tmp="${1:-/tmp/taf-metaphlan-smoke-$$}"
mode="${2:-all}"
rm -rf "$tmp"
mkdir -p "$tmp"

cat > "$tmp/reads.fq" <<'FASTQ'
@r1
ACGTACGTACGTACGTACGTACGTACGTACGT
+
IIIIIIIIIIIIIIIIIIIIIIIIIIIIIIII
FASTQ

read_fastx.py "$tmp/reads.fq" > "$tmp/read_stats.tsv" 2>&1
test -s "$tmp/read_stats.tsv"
grep -F "32.0" "$tmp/read_stats.tsv" >/dev/null

cat > "$tmp/sample1.tsv" <<'TSV'
#mpa_vJan25_CHOCOPhlAnSGB_202503
#clade_name	NCBI_tax_id	relative_abundance	additional_species
k__Bacteria	2	100.0	
k__Bacteria|p__Firmicutes	1239	100.0	
TSV

cat > "$tmp/sample2.tsv" <<'TSV'
#mpa_vJan25_CHOCOPhlAnSGB_202503
#clade_name	NCBI_tax_id	relative_abundance	additional_species
k__Bacteria	2	100.0	
k__Bacteria|p__Proteobacteria	1224	100.0	
TSV

merge_metaphlan_tables.py "$tmp/sample1.tsv" "$tmp/sample2.tsv" > "$tmp/merged.tsv"
test -s "$tmp/merged.tsv"
grep -F "k__Bacteria" "$tmp/merged.tsv" >/dev/null

if metaphlan "$tmp/reads.fq" \
  --input_type fastq \
  -o "$tmp/profile.tsv" \
  >"$tmp/stdout.log" 2>"$tmp/stderr.log"; then
  echo "metaphlan unexpectedly accepted a run without --mapout or --no_map" >&2
  exit 1
fi
grep -F "Specify with --mapout where you want to save the intermediate mapping file or use --no_map not to save it" \
  "$tmp/stdout.log" "$tmp/stderr.log" >/dev/null

cat > "$tmp/gtdb-assignment.tsv" <<'TSV'
SGB1	d__Bacteria;p__Firmicutes;c__Bacilli;o__Order1;f__Family1;g__Genus1;s__Species_one
SGB2	d__Bacteria;p__Proteobacteria;c__Gamma;o__Order2;f__Family2;g__Genus2;s__Species_two
TSV

cat > "$tmp/merged-profile.tsv" <<'TSV'
#mpa_smoke
clade_name	sample_a	sample_b
k__Bacteria|p__Firmicutes|t__SGB1	60	20
k__Bacteria|p__Proteobacteria|t__SGB2	40	80
TSV

sgb_to_gtdb_profile.py \
  --input "$tmp/merged-profile.tsv" \
  --output "$tmp/gtdb-profile.tsv" \
  --merged_profiles \
  --gtdb_assignment_file "$tmp/gtdb-assignment.tsv" \
  >"$tmp/gtdb.stdout.log" 2>"$tmp/gtdb.stderr.log"
test -s "$tmp/gtdb-profile.tsv"
grep -F 's__Species_one	60.00000	20.00000' "$tmp/gtdb-profile.tsv" >/dev/null
grep -F 's__Species_two	40.00000	80.00000' "$tmp/gtdb-profile.tsv" >/dev/null

if [ "$mode" = "all" ]; then
  mkdir -p "$tmp/r-out"
  (
    cd "$tmp"
    calculate_diversity.R \
      --file merged-profile.tsv \
      --out_directory r-out \
      --outfile_prefix smoke \
      --diversity beta \
      --metric bray-curtis \
      >r-diversity.stdout.log 2>r-diversity.stderr.log
  )
  test -s "$tmp/r-out/smoke_bray-curtis.tsv"
  grep -F "sample_a" "$tmp/r-out/smoke_bray-curtis.tsv" >/dev/null

  printf '(sample_a:0.1,sample_b:0.2,sample_c:0.3);\n' > "$tmp/tree.nwk"
  plot_tree_graphlan.py \
    --ifn_tree "$tmp/tree.nwk" \
    --ofn_prefix "$tmp/tree" \
    --figure_extension .png \
    >"$tmp/graphlan.stdout.log" 2>"$tmp/graphlan.stderr.log"
  test -s "$tmp/tree.xml"
  test -s "$tmp/tree.png"
fi

rm -rf "$tmp"
EOF

RUN set -eux; \
    chmod 0755 /opt/metaphlan/share/testdata/metaphlan-smoke.sh; \
    python -c 'from metaphlan import metaphlan as m; import Bio, biom, dendropy, h5py, numpy, pandas, pysam, scipy; assert m.__version__ == "4.2.5"; print(m.__version__)' \
      | grep -Fx "${METAPHLAN_VERSION}" >/dev/null; \
    python -c 'import importlib.metadata as m; assert m.version("metaphlan") == "4.2.5"; assert m.version("graphlan") == "1.1.3.1"'; \
    python -m pip check; \
    grep -F "upstream_commit=${METAPHLAN_COMMIT}" /opt/metaphlan/share/doc/metaphlan/source.txt >/dev/null; \
    grep -F "graphlan_commit=${GRAPHLAN_COMMIT}" /opt/metaphlan/share/doc/metaphlan/source.txt >/dev/null; \
    grep -F "runtime_sha256=4b5e5c6472c2527751c5ffb08fa0d4bd80b5a06400868c169cd97ebee59bb655" \
      /opt/metaphlan/share/doc/metaphlan/source.txt >/dev/null; \
    test -s /opt/metaphlan/share/licenses/graphlan/LICENSE.txt; \
    test -s /opt/metaphlan/share/licenses/metaphlan/LICENSE.txt; \
    graphlan.py --version 2>&1 | grep -F "${GRAPHLAN_CLI_VERSION}" >/dev/null; \
    graphlan_annotate.py --version 2>&1 | grep -F "${GRAPHLAN_CLI_VERSION}" >/dev/null; \
    metaphlan --version 2>&1 | grep -F "${METAPHLAN_VERSION}" >/dev/null; \
    metaphlan --help 2>&1 | grep -F -- "--db_dir" >/dev/null; \
    metaphlan --help 2>&1 | grep -F -- "--long_reads" >/dev/null; \
    metaphlan --help 2>&1 | grep -F -- "--no_map" >/dev/null; \
    strainphlan --help 2>&1 | grep -F -- "--sample_list" >/dev/null; \
    strainphlan --help 2>&1 | grep -F -- "--reference_list" >/dev/null; \
    sgb_to_gtdb_profile.py --help 2>&1 | grep -F -- "--merged_profiles" >/dev/null; \
    sgb_to_gtdb_profile.py --help 2>&1 | grep -F -- "--gtdb_assignment_file" >/dev/null; \
    for exe in \
      add_metadata_tree.py \
      blastn \
      bowtie2 \
      bowtie2-build \
      bowtie2-inspect \
      calculate_diversity.R \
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
      metaphlan2krona.py \
      minimap2 \
      muscle \
      phylophlan \
      phylophlan_write_config_file \
      plot_tree_graphlan.py \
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
      command -v "$exe" >/dev/null; \
    done; \
    Rscript -e 'stopifnot(requireNamespace("optparse", quietly=TRUE), requireNamespace("ape", quietly=TRUE), requireNamespace("rbiom", quietly=TRUE), packageVersion("rbiom") >= "3.1.0", requireNamespace("compositions", quietly=TRUE), requireNamespace("BiocManager", quietly=TRUE), requireNamespace("microbiome", quietly=TRUE))'; \
    /opt/metaphlan/share/testdata/metaphlan-smoke.sh /tmp/metaphlan-build-smoke buildtime; \
    export LD_LIBRARY_PATH="/opt/conda/lib:${LD_LIBRARY_PATH:-}"; \
    { find /opt/conda/lib -type f -name '*.so*' -print0 | xargs -0 -r ldd > /tmp/metaphlan-ldd.txt; } || true; \
    if grep -F "not found" /tmp/metaphlan-ldd.txt; then exit 1; fi; \
    rm -f /tmp/metaphlan-ldd.txt

WORKDIR /root

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=metaphlan
