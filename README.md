# MetaPhlAn

MetaPhlAn estimates which microbial species are present in a metagenomic sample and their relative abundances.

MetaPhlAn is developed by the [MetaPhlAn project](https://github.com/biobakery/MetaPhlAn). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `metaphlan` · `4.3-r1`

📖 **Documentation** — Find installation instructions and package help on [TAFFISH Hub](https://taffish.github.io/en/apps/metaphlan/4.3-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/metaphlan) and [GHCR](https://github.com/taffish/metaphlan/pkgs/container/metaphlan).

**[Installation](#installation) · [Data and Databases](#data-and-databases) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

MetaPhlAn 4.3 defaults to `metaphlan` for taxonomic profiles. It requires a fixed local index and disables implicit database downloads. Selected companion tools handle strain analysis, reporting and data installation.

- `strainphlan` supports strain comparisons. `sample2markers.py` and `extract_markers.py` handle markers.
- `merge_metaphlan_tables.py` combines profiles, `calculate_diversity.R` summarizes diversity and `plot_tree_graphlan.py` creates static figures. `metaphlan2krona.py` exports text for a separate Krona renderer.
- `metaphlan-db` installs selected external databases. The original `metaphlan-upstream` entry point can access the network directly.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`.

```sh
taf update
taf install metaphlan 4.3-r1
```

## Data and Databases

<details>
<summary>Explicit persistent database setup</summary>

The fixed catalog contains the 4.3 short-read member
`mpa_vJan26_CHOCOPhlAnSGB_202611`, and a separate `-long` member adding the
default Minimap2 index. Select one explicitly; the helper never downloads all
members or resolves a moving `latest`.

```sh
taf-metaphlan metaphlan-db --list
taf-metaphlan metaphlan-db --database mpa_vJan26_CHOCOPhlAnSGB_202611 --dry-run
```

The official two archives plus tree total about 50.74 GB (decimal); upstream
estimates about 68 GB installed and about 71 GB more for a long-read index.
The helper conservatively requires source-cache bytes + 100 GiB short-read
staging (180 GiB for long reads) + 64 MiB free on the destination filesystem.
Use `--dry-run` for exact source sizes, hashes, license notes and plan.
Large production indexing may require at least 30 GB RAM. These are planning
figures, not a measured full-database install in this release's tiny tests.

After reviewing the intended use and sharing rights:
```sh
mkdir -p "$HOME/.local/share/taffish/databases/metaphlan"
export TAFFISH_METAPHLAN_DB_INSTALL_ROOT="$HOME/.local/share/taffish/databases/metaphlan"
TAFFISH_METAPHLAN_DB_AUTO_MOUNT=0 taf-metaphlan metaphlan-db \
  --database mpa_vJan26_CHOCOPhlAnSGB_202611 --rights-reviewed --allow-network
unset TAFFISH_METAPHLAN_DB_INSTALL_ROOT
```
The install parent is bound read-write as `/db-install`; its `4.3` child is the
resource root. Missing actual install directories fail; an environment marker
alone cannot create a persistent bind. Setup without `--allow-network` is
offline, using verified cache or the explicitly supplied `--archive-dir`.

For system-wide installation, an administrator first creates a dedicated parent
owned by the designated installer (adjust owner/group to the local policy):
```sh
sudo install -d -m 0755 -o "$(id -un)" -g "$(id -gn)" /usr/local/share/taffish/databases/metaphlan
TAFFISH_METAPHLAN_DB_AUTO_MOUNT=0 \
TAFFISH_METAPHLAN_DB_INSTALL_ROOT=/usr/local/share/taffish/databases/metaphlan \
  taf-metaphlan metaphlan-db --database mpa_vJan26_CHOCOPhlAnSGB_202611 \
  --rights-reviewed --allow-network
```
Only that administrative directory preparation needs elevated privileges.
An administrator arranges a one-time installation; ordinary users reuse the
shared library read-only without downloading or writing into it.
Run the installer as its ordinary owner, not as a root container.
Published member directories are 0755 and files 0644. All ancestor directories
must be traversable by consumers. The sibling download cache remains installer-
owned 0700. Technical read-only sharing is not a grant of database sharing rights.

</details>

## Quick Start

Start with two MetaPhlAn profiles, `sample1.tsv` and `sample2.tsv`, generated with the same database version.

```sh
taf-metaphlan-v4.3-r1 merge_metaphlan_tables.py sample1.tsv sample2.tsv > merged.tsv
```

Open `merged.tsv` to compare the two samples side by side.

## Usage

### Installed usage

Install TAFFISH and a supported container engine first. Automatic database
discovery additionally requires host Python 3 (standard library only).

```sh
taf-metaphlan --help
taf-metaphlan --version
taf-metaphlan metaphlan --help
taf-metaphlan strainphlan --help
taf-metaphlan metaphlan-db --help
```

Command mode selects the first non-option argument as an executable. Always
write `taf-metaphlan metaphlan READS ...`, not `taf-metaphlan READS ...`.
`taf-metaphlan -- --help` passes help to the default profiler.

TAFFISH command mode forwards shell text. Outer shell quotes are consumed before
the generated command runs, so retain an inner quoted string for a path with
spaces: `"'reads with spaces.fastq'"`. For programmatic invocation, shell-encode
each value (for example Python `shlex.quote`) before passing it to this wrapper.
Nested shell expressions need that same retained quoting, for example:
```sh
taf-metaphlan sh -c "'printf \"%s\\n\" \"path with spaces\"'"
```
Do not insert literal quote characters into list-file paths: their contents are
read by the upstream utility, not by a shell.
The main profiler accepts quoted filenames with spaces. Some upstream auxiliary
tools, including StrainPhlAn external-command construction and GraPhlAn plotting,
split command strings internally. Use space-free working directories and paths
for those helpers; adding shell quotes inside a list file does not repair that
upstream limitation.

### Discovery, manual binds and offline import

Discovery priority is:

1. `TAFFISH_METAPHLAN_DB_PATH`, when explicitly set (an empty value is an error).
2. `$HOME/.local/share/taffish/databases/metaphlan/4.3`.
3. `/usr/local/share/taffish/databases/metaphlan/4.3`.
4. `/opt/taffish/databases/metaphlan/4.3`.

The first existing root must validate completely: every member, recipe, inventory,
READY receipt and file checksum. A bad sibling or dangling link fails closed;
there is no silent fallback. Valid root/ancestor symlinks resolve to physical
paths; member/file symlinks are rejected. Colon/comma mount paths are rejected.
Discovery exposes the root read-only at `/metaphlan-db`, never chooses a member.

Full hashing can be expensive for a large library. To manage mounts manually
(or without host Python), set `TAFFISH_METAPHLAN_DB_AUTO_MOUNT=0`, verify the
root inside the container, then use the same explicit bind for analysis:
```sh
TAFFISH_METAPHLAN_DB_AUTO_MOUNT=0 TAFFISH_CONTAINER_BACKEND=docker \
TAFFISH_DOCKER_RUN_ARGS="--volume /srv/metaphlan/4.3:/metaphlan-db:ro" \
  taf-metaphlan metaphlan-db --db-root /metaphlan-db --verify
TAFFISH_METAPHLAN_DB_AUTO_MOUNT=0 TAFFISH_CONTAINER_BACKEND=podman \
TAFFISH_PODMAN_RUN_ARGS="--volume /srv/metaphlan/4.3:/metaphlan-db:ro" \
  taf-metaphlan metaphlan-db --db-root /metaphlan-db --verify
TAFFISH_METAPHLAN_DB_AUTO_MOUNT=0 TAFFISH_CONTAINER_BACKEND=apptainer \
TAFFISH_APPTAINER_RUN_ARGS="--bind /srv/metaphlan/4.3:/metaphlan-db:ro" \
  taf-metaphlan metaphlan-db --db-root /metaphlan-db --verify
```
The standard profile launcher still fully verifies a helper-managed selected
member. Trusted manually prepared upstream libraries do not have helper receipts;
their provenance/integrity remains the operator's responsibility.

For offline import, obtain the exact original filenames listed by `--dry-run`
from an authorized source, then bind them read-only at `/archives`.
For example (use `--volume` with Podman, `--bind` with Apptainer):
```sh
TAFFISH_METAPHLAN_DB_AUTO_MOUNT=0 \
TAFFISH_METAPHLAN_DB_INSTALL_ROOT="$HOME/.local/share/taffish/databases/metaphlan" \
TAFFISH_DOCKER_RUN_ARGS="--volume /srv/metaphlan-archives:/archives:ro" \
  taf-metaphlan metaphlan-db --database mpa_vJan26_CHOCOPhlAnSGB_202611 \
  --archive-dir /archives --rights-reviewed
```
Custom `--recipe FILE` accepts only explicit HTTPS sources, positive sizes,
checksums, an exact flat member inventory and license/source fields. It is for
trusted, independently authorized resources; it is not a way to authorize
untrusted pickle databases or bypass a fixed catalog identity.

### Recovery and integrity

Each root has a private sibling cache `.4.3.metaphlan-cache`. Downloads use
bounded HTTPS retries and resume partial files; every completed source is
size/checksum-checked. The official archive manifests provide MD5, not a signed
SHA256 authenticity guarantee. The tree has a fixed SHA256; installed members
also get a complete local SHA256 inventory and READY receipt.

Installation stages only explicitly inventoried files, checks real Bowtie2
indexes, and prepares the selected long-read index before publication. Existing
members are immutable. Interrupted staging cleanup targets only files created
by that transaction, with pinned directory/file identities; old recovery
directories and symlink targets are not disposable.

Rerun the same command after an ordinary interruption. `--force` only discards
invalid cache/partial files; it never replaces an installed member or removes an
active lock. After SIGKILL, inspect `install.active`, confirm no installer is
active, and move the stale claim aside for recovery. Never blindly remove a
lock, old staging tree or database root. Damaged installed libraries should be
preserved for diagnosis; install a verified copy into a new dedicated root and
explicitly select it.

### Analysis examples

```sh
taf-metaphlan metaphlan "'reads with spaces.fastq'" --input_type fastq \
  --db_dir /metaphlan-db/mpa_vJan26_CHOCOPhlAnSGB_202611 \
  --index mpa_vJan26_CHOCOPhlAnSGB_202611 --nproc 4 \
  --mapout sample.mapout.bz2 -o profile.tsv
taf-metaphlan metaphlan sample.mapout.bz2 --input_type mapout \
  --db_dir /metaphlan-db/mpa_vJan26_CHOCOPhlAnSGB_202611 \
  --index mpa_vJan26_CHOCOPhlAnSGB_202611 -o reused.tsv
```
Use `--no_map` instead of `--mapout` only for FASTA/FASTQ. A profile is TSV;
optional outputs include SAM, BIOM, marker files and strain alignments/trees.

For long reads, install `mpa_vJan26_CHOCOPhlAnSGB_202611-long` explicitly.
Use its directory, keep the same index name, and add `--long_reads`. The helper
prepares upstream's default `-x asm20 -B 3 -O 3,12` index. Other custom mapping
presets require a separately prepared local library; no index is built silently
during profiling.

```sh
taf-metaphlan merge_metaphlan_tables.py sample1.tsv sample2.tsv > merged.tsv
taf-metaphlan sgb_to_gtdb_profile.py --input merged.tsv --output gtdb.tsv \
  --merged_profiles --gtdb_assignment_file SGB2GTDB.tsv
taf-metaphlan strainphlan --sample_list samples.txt --reference_list references.txt \
  --database /metaphlan-db/mpa_vJan26_CHOCOPhlAnSGB_202611/mpa_vJan26_CHOCOPhlAnSGB_202611.pkl \
  --clade t__SGB1234 --output_dir strainphlan-out
```
The scientific clade, reference and parameter choices belong to the user.
4.3 introduces the Jan26 SGB/EGB database and `--stat_q_egb`. Do not combine
profiles from incompatible old/new databases; retain database provenance.
Upstream 4.3 GTDB conversion of a merged table without an `UNCLASSIFIED` row
fails with `KeyError: 's'`. Keep the default unclassified estimation and its row
when preparing merged tables for that converter; do not use
`--skip_unclassified_estimation` for this path. This upstream failure is preserved,
not patched or counted as successful conversion. A failed conversion may leave
a partial output; do not consume it. Default profiles with the row are tested.

### TAFFISH help

```sh
taf-metaphlan-v4.3-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/metaphlan/4.3-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

Each profile is a tab-separated abundance table. The merge example reads those tables, not the separate mapping files, and sends the combined table to standard output.

## Technical Details

Release: [v4.3-r1](https://github.com/taffish/metaphlan/tree/v4.3-r1) · [Package manifest](https://github.com/taffish/metaphlan/blob/188638860bdd8c399676bc25d0942e195a17932b/taffish.toml) · Image: `ghcr.io/taffish/metaphlan:4.3-r1`

<details>
<summary>Package overview</summary>

MetaPhlAn for TAFFISH: marker-based taxonomic profiling, StrainPhlAn, and the
upstream conversion, diversity and static tree-plotting utilities.

- Package: `metaphlan 4.3-r1`; command: `taf-metaphlan`; kind: `tool`.
- Image: `ghcr.io/taffish/metaphlan:4.3-r1`.
- Native platform: `linux/amd64`. The selected Conda channels provide the required
  `r-rbiom >=3.1` only for linux-64. Existing R functionality is retained.
  Docker/Podman on ARM request amd64 emulation, not native ARM support.
- Packaging license: Apache-2.0; MetaPhlAn/GraPhlAn code: MIT.
  Database rights are separate; see License and citation below.
- [Official release](https://github.com/biobakery/MetaPhlAn/releases/tag/4.3)
  · [Official manual](https://github.com/biobakery/MetaPhlAn/wiki/MetaPhlAn-4.3).

</details>

<details>
<summary>Scope and dependencies</summary>

The image installs checksum-fixed official 4.3 source with an explicit linux-64
Conda dependency lock. Bowtie2, Minimap2, SAMtools, BLAST, PhyloPhlAn, MAFFT,
RAxML, MUSCLE and the Python/R packages support the existing command suite.
The unrelated broad `r-essentials` environment is not installed.

No upstream profiling algorithm is changed. The old version-number patch is
removed: 4.3 identifies itself correctly. Two existing plotting compatibility
changes remain: the fixed official Python-3 GraPhlAn source relaxes stale
Biopython 1.76 dependency metadata, and `plot_tree_graphlan.py` uses the supported
Python `random.shuffle` call. Neither changes taxonomic inference.

The packaging-only `metaphlan` launcher requires a fixed index, disables implicit
database downloads, and validates helper-managed members. `metaphlan-upstream`
is the original expert entry point and can perform upstream network operations;
using it bypasses that packaging guard. Other upstream utilities retain their
own interfaces; explicitly select their local databases.

The app does not bundle the production CHOCOPhlAn database, run host depletion or
HUMAnN, or provide an end-to-end scientific workflow. GraPhlAn produces static
figures. `metaphlan2krona.py` produces Krona input text, not a browser application;
Krona and the separately deployed Galaxy platform are independent downstream
tools, not hidden GUI dependencies. No GUI server or listening port is added.

</details>

<details>
<summary>Verification and reproducibility</summary>

Build-time checks are limited to identity, imports, dependency consistency and
help. Independent offline runtime tests use synthetic sequences, real Bowtie2/
Minimap2 indexes, profile outputs, resource transactions and static plots.
Native xjp amd64 Docker, Podman and Apptainer acceptance passed: 300 independent
manifest checks across normal/read-only Docker and Podman plus a read-only SIF,
and 138 real-wrapper calls covering operation and resource transactions.
Additional checks cover official HTTPS partial-download recovery, a different
ordinary user's read-only consumption, and a metadata-annotated static tree.
The final image is 2,177,017,502 bytes (about 2.18 GB decimal). Python, BLAST and R
are its main runtime components; compiler/header/static-library/package caches
are excluded. These are local release-candidate results, not published CI or
registry validation.
Tiny tests prove packaging mechanisms, not full production database availability,
site deployment authorization or scientific accuracy on real metagenomes.

Source identity: official tag `4.3`, commit
`612a852fa5edd5d95ff3600ab020e9decc073dc1`, archive SHA256
`abb28f76e9b4bc33e4ac1b012ca4c1b9a668e03190a378aff3b88808e63d2863`.
Base digest and all Conda URLs/checksums are fixed in Dockerfile/lock. Live Debian
repositories and external archive retention can still drift; a hash lock is not
a promise of indefinite availability. Licenses, source provenance and package
inventories are stored under `/opt/metaphlan/share/`.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: MIT.

The code's MIT license does not automatically license the CHOCOPhlAn database.
No separate database license was identified in the official 4.3 documentation
or download directory at packaging time. This image does not embed, rehost or
redistribute the production database. Explicit official-source download support
does not promise commercial-use, redistribution or cross-user sharing rights.
Operators must review their intended use and obtain clarification when needed.
`--rights-reviewed` explicitly acknowledges the operator's review; it does not
grant permission from TAFFISH or the database rights holders.

Cite upstream according to the analysis performed:
[MetaPhlAn](https://doi.org/10.1038/s41587-023-01688-w),
[StrainPhlAn](https://doi.org/10.1101/gr.216242.116),
[original method](https://doi.org/10.1038/nmeth.2066).

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
