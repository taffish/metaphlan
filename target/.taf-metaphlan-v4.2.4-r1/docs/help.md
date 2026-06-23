metaphlan 4.2.4-r1

Purpose:
  Species-level metagenomic taxonomic profiling with MetaPhlAn, plus
  StrainPhlAn and common MetaPhlAn profile utilities.

Usage:
  taf-metaphlan -- --help
  taf-metaphlan reads.fq.gz --input_type fastq --db_dir DB -o profile.tsv
  taf-metaphlan metaphlan --install --db_dir DB
  taf-metaphlan merge_metaphlan_tables.py sample1.tsv sample2.tsv

Database:
  The production MetaPhlAn/ChocoPhlAn database is not bundled in the image.
  Prepare or reuse a local database directory and pass it with --db_dir.

  mkdir -p metaphlan-db
  taf-metaphlan metaphlan --install --db_dir "$PWD/metaphlan-db"

  For reproducible runs, record the database index reported by MetaPhlAn and
  pass it explicitly:

  taf-metaphlan reads.fq.gz --input_type fastq \
    --db_dir "$PWD/metaphlan-db" --index DATABASE_INDEX \
    --nproc 8 --mapout sample.mapout.bz2 -o sample.profile.tsv

Common workflows:
  Profile short reads:
    taf-metaphlan reads.fq.gz --input_type fastq \
      --db_dir "$PWD/metaphlan-db" --index DATABASE_INDEX -o profile.tsv

  Profile long reads:
    taf-metaphlan longreads.fq.gz --input_type fastq --long_reads \
      --db_dir "$PWD/metaphlan-db" --index DATABASE_INDEX -o profile.tsv

  Reuse saved mapping output:
    taf-metaphlan sample.mapout.bz2 --input_type mapout \
      --db_dir "$PWD/metaphlan-db" --index DATABASE_INDEX -o profile.tsv

  Merge profile tables:
    taf-metaphlan merge_metaphlan_tables.py sample1.tsv sample2.tsv > merged.tsv

Packaged commands:
  metaphlan                 Default MetaPhlAn profiler.
  strainphlan               Strain-level population genomics workflow.
  sample2markers.py         Build marker inputs for StrainPhlAn.
  merge_metaphlan_tables.py Merge multiple MetaPhlAn profiles.
  metaphlan2krona.py        Convert profiles for Krona.
  sgb_to_gtdb_profile.py    Convert MetaPhlAn SGB profiles toward GTDB labels.
  read_fastx.py             FASTA/FASTQ helper used by upstream scripts.

Upstream help and version:
  taf-metaphlan -- --help
  taf-metaphlan -- --version
  taf-metaphlan strainphlan --help
  taf-metaphlan sample2markers.py --help

Inputs:
  FASTQ/FASTA reads          Shotgun metagenomic reads.
  SAM/mapout files           Saved mapper output; MetaPhlAn 4.2 uses mapout.
  database directory         External MetaPhlAn database passed with --db_dir.

Key outputs:
  profile.tsv                MetaPhlAn clade abundance profile.
  sample.mapout.bz2          Optional saved mapping file from --mapout.
  merged.tsv                 Optional merged profile table.
  StrainPhlAn outputs        Marker and strain-level files from helper commands.

Platform and resources:
  This app is linux/amd64 only. On arm64 hosts, use Docker/Podman amd64
  emulation. Real database installation and profiling can require substantial
  memory, disk, and network access for the initial --install step.

Boundaries:
  The image contains the MetaPhlAn runtime, not the production database.
  Smoke tests stay offline and do not validate taxonomic accuracy.

Notes:
  MetaPhlAn 4.2 changed older option names. Prefer --db_dir instead of the old
  --bowtie2db, and --mapout plus --input_type mapout instead of old
  --bowtie2out workflows.

Wrapper options:
  taf-metaphlan --help       Show this TAFFISH help.
  taf-metaphlan --version    Show TAFFISH wrapper version.
  taf-metaphlan --compile    Compile the TAFFISH wrapper.
  taf-metaphlan -- --help    Pass option-leading arguments to the default command.
