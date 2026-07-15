metaphlan 4.2.5-r1

Purpose:
  Profile shotgun metagenomes with MetaPhlAn and run the packaged
  StrainPhlAn, profile, diversity, GTDB, TreeShrink, and tree helpers.

Usage:
  taf-metaphlan -- --help
  taf-metaphlan metaphlan READS --input_type fastq --db_dir DB --mapout MAP -o PROFILE
  taf-metaphlan metaphlan READS --input_type fastq --db_dir DB --no_map -o PROFILE
  taf-metaphlan metaphlan --install --db_dir DB
  taf-metaphlan merge_metaphlan_tables.py SAMPLE1 SAMPLE2 > merged.tsv

  MetaPhlAn 4.2.5 requires either --mapout FILE or --no_map.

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

Inputs:
  FASTQ/FASTA reads            Shotgun metagenomic reads.
  SAM/mapout files             Existing mapper output.
  DB directory and index       External marker database selection.
  marker/reference lists       StrainPhlAn path lists.
  profile tables               Utility and conversion inputs.

Key outputs:
  profile.tsv                  Main abundance table.
  sample.mapout.bz2            Optional retained mapping.
  TSV, BIOM, PDF/PNG           Utility-specific tables and figures.
  marker/alignment/tree files  StrainPhlAn products.

Platform and resources:
  Native platform is linux/amd64 because r-rbiom >= 3.1.0 is unavailable for
  linux/arm64 in the selected channels. On arm64 hosts the wrapper requests
  Docker/Podman amd64 emulation. Database and multi-sample runs can require
  substantial disk, memory, CPU time, and temporary space.

Boundaries:
  The image contains the runtime and known helper dependencies, not the
  production database. Offline synthetic smoke does not validate taxonomic
  accuracy on real metagenomes.

Detailed documentation:
  https://github.com/taffish/metaphlan

Wrapper options:
  taf-metaphlan --help       Show this TAFFISH help.
  taf-metaphlan --version    Show the TAFFISH wrapper version.
  taf-metaphlan --compile    Compile the TAFFISH wrapper.
  taf-metaphlan -- --help    Pass option-leading arguments to metaphlan.
