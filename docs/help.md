metaphlan 4.2.6-r1

Purpose:
  Profile shotgun metagenomes and run packaged StrainPhlAn, diversity, GTDB,
  TreeShrink, and tree helpers.

Usage:
  taf-metaphlan -- --help
  taf-metaphlan metaphlan READS --input_type fastq --db_dir DB --mapout MAP -o PROFILE
  taf-metaphlan metaphlan READS --input_type fastq --db_dir DB --no_map -o PROFILE
  taf-metaphlan metaphlan --install --db_dir DB
  taf-metaphlan merge_metaphlan_tables.py SAMPLE1 SAMPLE2 > merged.tsv

  For FASTQ/FASTA, use --mapout FILE or --no_map explicitly so mapping-file
  retention is predictable. MetaPhlAn 4.2.6 no longer requires this choice.

Database:
  The production MetaPhlAn/ChocoPhlAn database is not bundled. Download it
  once into a writable directory:

  mkdir -p metaphlan-db
  taf-metaphlan metaphlan --install --db_dir "$PWD/metaphlan-db"

  Installation needs network access and substantial disk space. Later runs
  can be offline. Record the installed index and pass --index explicitly.

Common workflows:
  Short reads:
    taf-metaphlan metaphlan reads.fq.gz --input_type fastq \
      --db_dir "$PWD/metaphlan-db" --index DATABASE_INDEX \
      --nproc 8 --mapout sample.mapout.bz2 -o sample.profile.tsv

  Long reads:
    taf-metaphlan metaphlan longreads.fq.gz --input_type fastq --long_reads \
      --db_dir "$PWD/metaphlan-db" --index DATABASE_INDEX \
      --no_map -o profile.tsv

  Reuse a saved mapout:
    taf-metaphlan metaphlan sample.mapout.bz2 --input_type mapout \
      --db_dir "$PWD/metaphlan-db" --index DATABASE_INDEX \
      -o profile.tsv

    Do not use --mapout or --no_map with mapout input. --no_map is valid only
    for FASTA/FASTQ input.

  Convert a merged profile to GTDB taxonomy:
    taf-metaphlan sgb_to_gtdb_profile.py --input merged.tsv \
      --output merged.gtdb.tsv --merged_profiles \
      --gtdb_assignment_file SGB2GTDB.tsv

  StrainPhlAn list inputs:
    taf-metaphlan strainphlan --sample_list samples.txt \
      --reference_list references.txt --database DB.pkl \
      --clade t__SGB1234 --output_dir strainphlan-out

Packaged command groups:
  metaphlan                         Default profiler.
  strainphlan, sample2markers.py    Strain-level workflow.
  merge_metaphlan_tables.py         Merge abundance profiles.
  merge_vsc_tables.py               Merge viral sequence-cluster profiles.
  sgb_to_gtdb_profile.py            Convert profiles to GTDB taxonomy.
  metaphlan2krona.py                Produce Krona-compatible text.
  calculate_diversity.R             Alpha and beta diversity matrices.
  plot_tree_graphlan.py             Render trees through GraPhlAn.
  run_treeshrink.py, treeshrink.py  TreeShrink helpers.

Command-mode note:
  A non-option-leading first argument selects a packaged executable. Main
  profiler calls with a positional input must therefore start with:
  taf-metaphlan metaphlan READS ...
Inputs and outputs:
  Reads/mappings plus an external database produce profile/mapout/BIOM files.
  Profile and list inputs feed utility and StrainPhlAn tables, figures,
  markers, alignments, and trees.

Platform and resources:
  Native platform is linux/amd64 because r-rbiom >= 3.1.0 is unavailable for
  linux/arm64 in the selected channels. On arm64 hosts the wrapper requests
  Docker/Podman amd64 emulation. Database and multi-sample runs can require
  substantial disk, memory, CPU time, and temporary space.

Boundaries:
  The image contains runtime/helpers, not the production database. Synthetic
  smoke does not validate taxonomic accuracy on real metagenomes.

Wrapper options:
  taf-metaphlan --help       Show this TAFFISH help.
  taf-metaphlan --version    Show the TAFFISH wrapper version.
  taf-metaphlan --compile    Compile the TAFFISH wrapper.
  taf-metaphlan -- --help    Pass option-leading arguments to metaphlan.
