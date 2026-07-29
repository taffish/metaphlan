# metaphlan

`metaphlan` packages MetaPhlAn for TAFFISH.

Package identity:

- name: `metaphlan`
- command: `taf-metaphlan`
- kind: `tool`
- version: `4.2.6-r1`
- license: Apache-2.0
- upstream: <https://github.com/biobakery/MetaPhlAn>

## What This App Packages

MetaPhlAn profiles bacteria, archaea, eukaryotes, and viruses in shotgun
metagenomes using clade-specific marker genes. The upstream distribution also
contains StrainPhlAn and utilities for marker reconstruction, profile merging,
diversity analysis, tree plotting, and taxonomy conversion.

This image builds the checksum-pinned official MetaPhlAn 4.2.6 GitHub tag over
a Conda runtime containing the native, Python, and R dependencies required by
upstream workflows. PyPI still published 4.2.5 when this package was prepared,
and the 4.2.6 tag retained 4.2.5 in its package metadata and module constants.
The build applies a guarded metadata-only normalization to 4.2.6 and records it
in the image provenance. The GraPhlAn helper is pinned to an official Python 3
source commit because its PyPI sdist still ships Python 2 scripts. The build
also relaxes that commit's stale exact Biopython 1.76 metadata to `>=1.76`;
dependency metadata and a real headless render are both tested. The production
ChocoPhlAn database remains external.

The R runtime installs the packages used by `calculate_diversity.R` directly;
it intentionally omits the broad `r-essentials` meta-environment and its
unrelated notebook, modeling, and Tidyverse stack.

## Scope

This app supports:

- short-read profiling with Bowtie2 and long-read profiling with Minimap2
- StrainPhlAn, including `--sample_list` and `--reference_list` inputs
- profile merging, Krona-text conversion, GTDB conversion, and BIOM output
- merged-profile GTDB conversion with a built-in or user-supplied assignment table
- upstream diversity, TreeShrink, PhyloPhlAn, and GraPhlAn helper paths

This app does not:

- include a production MetaPhlAn/ChocoPhlAn database
- download a database during wrapper startup or smoke testing
- replace read QC, host depletion, HUMAnN analysis, or a complete metagenomics flow

## Container Contents

- `metaphlan`: default profiler
- `strainphlan`, `sample2markers.py`: strain-level marker and phylogeny workflow
- `merge_metaphlan_tables.py`, `merge_vsc_tables.py`, `metaphlan2krona.py`: profile utilities
- `sgb_to_gtdb_profile.py`: single or merged profile conversion to GTDB taxonomy
- `calculate_diversity.R`: alpha and beta diversity calculations
- `plot_tree_graphlan.py`, `graphlan.py`, `graphlan_annotate.py`: tree rendering path
- Bowtie2, Minimap2, SAMtools, BLAST, PhyloPhlAn, MAFFT, RAxML, MUSCLE, and related PhyloPhlAn tools

Package inventories, source URLs, checksums, and upstream licenses are under
`/opt/metaphlan/share/`.

## Database Setup

Create a writable project-local database directory and let MetaPhlAn install
the current database into it:

```sh
mkdir -p metaphlan-db
taf-metaphlan metaphlan --install --db_dir "$PWD/metaphlan-db"
```

The installation step requires network access and substantial disk space.
Normal analysis can run offline once the database is available. For a
reproducible run, record the installed index and pass it explicitly with
`--index` instead of relying on `latest`.

## Usage

Access default upstream help:

```sh
taf-metaphlan -- --help
```

Profile reads while retaining the mapper output:

```sh
taf-metaphlan metaphlan reads.fq.gz \
  --input_type fastq \
  --db_dir "$PWD/metaphlan-db" \
  --index <database-index> \
  --nproc 8 \
  --mapout sample.mapout.bz2 \
  -o sample.profile.tsv
```

For FASTQ/FASTA input, explicitly use `--mapout FILE` to keep the mapping or
`--no_map` to discard it. MetaPhlAn 4.2.6 no longer requires this choice, but
being explicit prevents an implicit mapping file from appearing in the working
directory:

```sh
taf-metaphlan metaphlan reads.fq.gz \
  --input_type fastq \
  --db_dir "$PWD/metaphlan-db" \
  --index <database-index> \
  --no_map \
  -o profile.tsv
```

Profile long reads:

```sh
taf-metaphlan metaphlan longreads.fq.gz \
  --input_type fastq \
  --long_reads \
  --db_dir "$PWD/metaphlan-db" \
  --index <database-index> \
  --no_map \
  -o profile.tsv
```

Reuse an existing mapping file:

```sh
taf-metaphlan metaphlan sample.mapout.bz2 \
  --input_type mapout \
  --db_dir "$PWD/metaphlan-db" \
  --index <database-index> \
  -o profile.tsv
```

Do not add `--no_map` when the input itself is a saved mapout; that option is
valid only for FASTA/FASTQ input. The corrected mapout path is the upstream
behavioral change in 4.2.6.

Merge profiles and convert a merged profile to GTDB taxonomy:

```sh
taf-metaphlan merge_metaphlan_tables.py sample1.tsv sample2.tsv > merged.tsv
taf-metaphlan sgb_to_gtdb_profile.py \
  --input merged.tsv \
  --output merged.gtdb.tsv \
  --merged_profiles \
  --gtdb_assignment_file SGB2GTDB.tsv
```

`--gtdb_assignment_file` is optional when the profile header identifies an
index for which MetaPhlAn bundles a matching conversion table.

Use list files with StrainPhlAn:

```sh
taf-metaphlan strainphlan \
  --sample_list samples.txt \
  --reference_list references.txt \
  --database "$PWD/metaphlan-db/<database>.pkl" \
  --clade t__SGB1234 \
  --output_dir strainphlan-out
```

## Command Mode

TAFFISH tool apps support automatic command mode. A non-option-leading first
argument such as `strainphlan` or `calculate_diversity.R` selects that packaged
executable. Because a profile input path is also non-option-leading, invoke the
main profiler explicitly as `taf-metaphlan metaphlan READS ...`; otherwise the
path would be interpreted as an executable. Use `taf-metaphlan -- --help` and
`taf-metaphlan -- --version` for option-leading arguments to the default
`metaphlan` command.

## Inputs

| Input | Meaning | Notes |
| --- | --- | --- |
| FASTQ/FASTA | shotgun metagenomic reads | select the matching `--input_type` |
| SAM/mapout | existing mapper output | 4.2 uses `--input_type mapout` for a saved mapout |
| database directory | external marker database | pass with `--db_dir` and preferably a fixed `--index` |
| marker/reference lists | StrainPhlAn input paths | one path per non-empty line |
| profile tables | MetaPhlAn abundance output | utilities accept single or merged tables as documented upstream |

## Output Notes

The main profile is a tab-separated abundance table whose header records the
MetaPhlAn and database versions. Optional outputs include compressed mapping
files, BIOM profiles, merged tables, GTDB-labelled profiles, diversity
matrices, GraPhlAn figures, marker files, alignments, and strain trees.

## Resources, Databases, and Platform

Database installation is usually the largest disk and network operation.
Profiling cost depends on read volume, database index, mapper, and thread
count; StrainPhlAn can require considerably more CPU, memory, and temporary
space across many samples.

The image is native `linux/amd64` only. The 4.2.6 dependency closure requires
`r-rbiom >= 3.1.0`, which is not currently available for `linux/arm64` in the
selected Conda channels. On an arm64 host, the wrapper automatically requests
Docker/Podman amd64 emulation; this is compatibility execution, not native
arm64 support.

## Boundaries

The image packages the complete upstream command surface and known external
executables, but scientific results still depend on the independently
versioned database and user parameters. Smoke tests use synthetic inputs and
do not establish taxonomic accuracy on real metagenomes.

## Troubleshooting

- If the database is missing, run `taf-metaphlan metaphlan --install --db_dir DIR` or pass the correct existing directory and index.
- For FASTQ/FASTA input, add `--mapout FILE` or `--no_map` to control mapping-file retention explicitly.
- For saved mapout input, use `--input_type mapout` without `--mapout` or `--no_map`.
- Translate older `--bowtie2db` examples to `--db_dir`, and older `--bowtie2out` examples to `--mapout` plus `--input_type mapout`.
- On arm64 hosts, select Docker or Podman normally; `src/main.taf` supplies the required `--platform linux/amd64` runtime argument.

## Testing

The smoke tests cover:

- exact MetaPhlAn 4.2.6 and GraPhlAn runtime identity
- Python distribution dependency consistency
- all upstream entry points and known native, Python, and R helper dependencies
- main, StrainPhlAn, and GTDB-conversion option surfaces
- tiny FASTQ parsing, table merging, and a successful offline 4.2.6 mapout-input profile
- an offline merged-profile GTDB conversion with a local assignment table
- a small R diversity matrix and headless GraPhlAn image

They do not download the production database or replace full scientific
validation on representative metagenomes.

## License and Citation

TAFFISH app packaging: Apache-2.0.

Upstream MetaPhlAn and GraPhlAn are MIT-licensed. Cite MetaPhlAn and
StrainPhlAn according to the analysis performed:

- <https://doi.org/10.1038/s41587-023-01688-w>
- <https://doi.org/10.1101/gr.216242.116>
- <https://doi.org/10.1038/nmeth.2066>
