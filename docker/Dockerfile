FROM mambaorg/micromamba:1.5.10-bookworm-slim

ARG METAPHLAN_VERSION=4.2.4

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
            curl \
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

USER mambauser

ENV MAMBA_DOWNLOAD_THREADS=1
ENV MAMBA_EXTRACT_THREADS=1

RUN set -eux; \
    for attempt in 1 2 3; do \
      micromamba clean -a -y || true; \
      rm -rf /opt/conda/pkgs/*; \
      if micromamba install -y -n base \
          -c conda-forge -c bioconda \
          pip \
          "metaphlan=${METAPHLAN_VERSION}"; then \
        break; \
      fi; \
      if [ "$attempt" = "3" ]; then exit 1; fi; \
      sleep 10; \
    done; \
    micromamba clean -a -y

ENV PATH=/opt/conda/bin:${PATH}

USER root
SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN set -eux; \
    mkdir -p /opt/metaphlan/share/doc/metaphlan /opt/metaphlan/share/licenses/metaphlan /opt/metaphlan/share/testdata; \
    micromamba list -n base > /opt/metaphlan/share/doc/metaphlan/conda-packages.txt; \
    python -m pip freeze > /opt/metaphlan/share/doc/metaphlan/pip-freeze.txt; \
    python -m pip download --no-deps --no-binary :all: "MetaPhlAn==${METAPHLAN_VERSION}" -d /tmp/metaphlan-sdist; \
    tarball="$(find /tmp/metaphlan-sdist -maxdepth 1 -type f -name '*.tar.gz' | sed -n '1p')"; \
    mkdir -p /tmp/metaphlan-src; \
    tar -xzf "$tarball" -C /tmp/metaphlan-src --strip-components=1; \
    if [ -f /tmp/metaphlan-src/LICENSE.txt ]; then cp /tmp/metaphlan-src/LICENSE.txt /opt/metaphlan/share/licenses/metaphlan/LICENSE.txt; fi; \
    { \
      printf 'upstream_name=MetaPhlAn\n'; \
      printf 'upstream_version=%s\n' "${METAPHLAN_VERSION}"; \
      printf 'upstream_repo=https://github.com/biobakery/MetaPhlAn\n'; \
      printf 'upstream_release=https://github.com/biobakery/MetaPhlAn/releases/tag/%s\n' "${METAPHLAN_VERSION}"; \
      printf 'runtime_source=bioconda::metaphlan=%s\n' "${METAPHLAN_VERSION}"; \
      printf 'database_bundled=false\n'; \
    } > /opt/metaphlan/share/doc/metaphlan/source.txt; \
    rm -rf /opt/conda/pkgs /tmp/metaphlan-sdist /tmp/metaphlan-src

RUN set -eux; \
    for exe in \
      add_metadata_tree.py \
      blastn \
      bowtie2 \
      bowtie2-build \
      bowtie2-inspect \
      calculate_diversity.R \
      extract_markers.py \
      hclust2.py \
      install_metaphlan_database.py \
      makeblastdb \
      merge_metaphlan_tables.py \
      merge_vsc_tables.py \
      metaphlan \
      metaphlan2krona.py \
      minimap2 \
      python \
      python3 \
      read_fastx.py \
      Rscript \
      sample2markers.py \
      samtools \
      sgb_to_gtdb_profile.py \
      strainphlan; do \
      if [ -e "/opt/conda/bin/${exe}" ]; then ln -sf "/opt/conda/bin/${exe}" "/usr/local/bin/${exe}"; fi; \
    done

RUN cat > /opt/metaphlan/share/testdata/metaphlan-smoke.sh <<'EOF'
#!/bin/sh
set -eu

tmp="${1:-/tmp/taf-metaphlan-smoke-$$}"
rm -rf "$tmp"
mkdir -p "$tmp/db"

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

if metaphlan "$tmp/reads.fq" --input_type fastq --index mpa_missing_smoke --db_dir "$tmp/db" -o "$tmp/profile.tsv" >"$tmp/stdout.log" 2>"$tmp/stderr.log"; then
  echo "metaphlan unexpectedly succeeded without a database" >&2
  exit 1
fi
grep -Eiq "database|db|bowtie2" "$tmp/stdout.log" "$tmp/stderr.log"

rm -rf "$tmp"
EOF

RUN set -eux; \
    chmod 0755 /opt/metaphlan/share/testdata/metaphlan-smoke.sh; \
    python -c 'from metaphlan import metaphlan as m; import Bio, biom, pysam, pandas, numpy; assert m.__version__ == "4.2.4"; print(m.__version__)' | grep -Fx "${METAPHLAN_VERSION}" >/dev/null; \
    metaphlan --version 2>&1 | grep -F "${METAPHLAN_VERSION}" >/dev/null; \
    metaphlan --help 2>&1 | grep -F -- "--db_dir" >/dev/null; \
    metaphlan --help 2>&1 | grep -F -- "--long_reads" >/dev/null; \
    strainphlan --help 2>&1 | grep -F -- "--samples" >/dev/null; \
    sample2markers.py --help 2>&1 | grep -F "usage" >/dev/null; \
    merge_metaphlan_tables.py -h 2>&1 | grep -F "usage" >/dev/null; \
    test -x "$(command -v metaphlan2krona.py)"; \
    test -x "$(command -v sgb_to_gtdb_profile.py)"; \
    test -x "$(command -v read_fastx.py)"; \
    bowtie2 --version 2>&1 | grep -F "bowtie2-align" >/dev/null; \
    minimap2 --version >/dev/null; \
    samtools --version 2>&1 | grep -F "samtools" >/dev/null; \
    blastn -version 2>&1 | grep -F "blastn" >/dev/null; \
    Rscript --version >/dev/null 2>&1; \
    /opt/metaphlan/share/testdata/metaphlan-smoke.sh /tmp/metaphlan-build-smoke; \
    export LD_LIBRARY_PATH="/opt/conda/lib:${LD_LIBRARY_PATH:-}"; \
    { find /opt/conda/lib -type f -name '*.so*' -print0 | xargs -0 -r ldd > /tmp/metaphlan-ldd.txt; } || true; \
    if grep -F "not found" /tmp/metaphlan-ldd.txt; then exit 1; fi; \
    rm -f /tmp/metaphlan-ldd.txt

WORKDIR /root

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=metaphlan
