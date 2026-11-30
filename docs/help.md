metaphlan 4.3-r1 — taxonomic and strain profiling

Database files are external. Host prerequisites: TAFFISH and your selected
container backend; automatic resource discovery also needs host Python 3.

Quick start:
  taf-metaphlan metaphlan --help
  taf-metaphlan strainphlan --help
  taf-metaphlan metaphlan-db --list

Inspect the fixed download plan and license boundary first:
  taf-metaphlan metaphlan-db --database mpa_vJan26_CHOCOPhlAnSGB_202611 --dry-run

After reviewing use/sharing rights, install into persistent personal storage:
  mkdir -p "$HOME/.local/share/taffish/databases/metaphlan"
  export TAFFISH_METAPHLAN_DB_INSTALL_ROOT="$HOME/.local/share/taffish/databases/metaphlan"
  TAFFISH_METAPHLAN_DB_AUTO_MOUNT=0 taf-metaphlan metaphlan-db \
    --database mpa_vJan26_CHOCOPhlAnSGB_202611 --rights-reviewed --allow-network
  unset TAFFISH_METAPHLAN_DB_INSTALL_ROOT

The short-read database download is about 51 GB. Setup needs additional cache
and staging space; inspect --dry-run before starting. No database is bundled.

Profile reads using the automatically discovered, read-only database:
  taf-metaphlan metaphlan "'reads with spaces.fastq'" --input_type fastq \
    --db_dir /metaphlan-db/mpa_vJan26_CHOCOPhlAnSGB_202611 \
    --index mpa_vJan26_CHOCOPhlAnSGB_202611 --nproc 4 \
    --mapout 'sample.mapout' -o 'profile.tsv'

Outputs: profile.tsv is the abundance table; sample.mapout can be reused with
--input_type mapout. Use --no_map only with FASTA/FASTQ input.

Shared resources:
  export TAFFISH_METAPHLAN_DB_PATH="/absolute/shared/metaphlan/4.3"
Discovery order: explicit DB_PATH, personal ~/.local/share/taffish/databases/
metaphlan/4.3, /usr/local/share/taffish/databases/metaphlan/4.3, then
/opt/taffish/databases/metaphlan/4.3. A bad higher-priority root fails closed.
Every member is fully hashed; large libraries can take time to verify.
TAFFISH_METAPHLAN_DB_AUTO_MOUNT=0 disables discovery for setup/manual binds.

Select backend without changing the resource contract:
  TAFFISH_CONTAINER_BACKEND=docker taf-metaphlan metaphlan-db --list
  TAFFISH_CONTAINER_BACKEND=podman taf-metaphlan metaphlan-db --list
  TAFFISH_CONTAINER_BACKEND=apptainer taf-metaphlan metaphlan-db --list
Automatic binds are read-only; README gives explicit per-backend bind examples.
Native platform: linux/amd64. Docker/Podman on ARM use amd64 emulation.

Long reads: explicitly install database ID ending in -long, select that directory,
and add --long_reads. --index stays unchanged. Additional disk/RAM is required.
StrainPhlAn: pass --database /metaphlan-db/MEMBER/INDEX.pkl explicitly.
Do not mix profiles from the new 4.3 database with profiles from older databases.
Merged GTDB conversion requires the default UNCLASSIFIED row; see README limits.

Verify and recover:
  taf-metaphlan metaphlan-db --db-root /metaphlan-db --verify
Rerun the same install command after interruption. Verified downloads are reused;
partial downloads resume. --force resets bad cache only, never installed members.
A damaged installed root must be preserved and diagnosed; install into a new root.
After SIGKILL, inspect a stale install.active and confirm no installer remains
before moving that claim aside. Do not delete unrelated staging/recovery data.
For offline setup, bind original archives and use --archive-dir /archives with
--rights-reviewed; omit --allow-network. See README for complete site setup.

Troubleshooting:
- Missing resources fail without downloading. Use metaphlan-db, not --install.
- Trusted manually prepared libraries need explicit --db_dir and fixed --index.
- metaphlan-upstream is the unguarded expert entry point; it may access the network.
- Command mode needs retained inner quotes for spaces, as shown above.
- Use space-free paths for StrainPhlAn/GraPhlAn helpers; see README for shell scripts.
- Personal setup needs no sudo; shared consumers need readable files/traversable parents.
- --rights-reviewed acknowledges your review; it does not grant database rights.

More details: https://github.com/taffish/metaphlan
