"""Offline runtime checks; heavy analysis is deliberately outside image construction."""
import argparse
import importlib.metadata as md
import json
import os
from pathlib import Path
import subprocess
import tempfile
from resource_fixture import create, INDEX


def run(args, cwd, expected=0):
    result = subprocess.run([str(x) for x in args], cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=240)
    count = len(list(cwd.glob('command-*.json')))
    (cwd / f'command-{count:03}.json').write_text(json.dumps(dict(argv=[str(x) for x in args], code=result.returncode, output=result.stdout), indent=2)+'\n')
    if expected == 'failure':
        assert result.returncode != 0, result.stdout
    else:
        assert result.returncode == expected, result.stdout
    return result.stdout


def identity(work):
    import shutil
    assert shutil.which('metaphlan') == '/opt/metaphlan/bin/metaphlan'
    from metaphlan import metaphlan as m
    import Bio, biom, dendropy, h5py, numpy, pandas, pysam, scipy
    assert m.__version__ == md.version('metaphlan') == '4.3'
    assert md.version('graphlan') == '1.1.3.1'
    run(['python', '-m', 'pip', 'check'], work)
    assert_version(run(['metaphlan','--version'], work))
    for command, flag, tokens in [
        ('metaphlan', '--help', ['--stat_q_egb', '--long_reads', '--no_map']),
        ('metaphlan-db', '--help', ['--allow-network','--rights-reviewed']),
        ('strainphlan','--help',['--sample_list','--reference_list']),
        ('sample2markers.py','--help',['usage']), ('sgb_to_gtdb_profile.py','--help',['--gtdb_assignment_file']),
        ('graphlan.py','--version',['1.1.4']), ('graphlan_annotate.py','--version',['1.1.4'])]:
        output = run([command, flag], work)
        assert all(token in output for token in tokens), (command, output)
    output = run(['metaphlan', '--input_type','fastq'], work, 'failure')
    assert 'no implicit latest/download' in output


def assert_version(output):
    assert output == 'MetaPhlAn version 4.3 (24 Nov 2026)\nNo complete MetaPhlAn Bowtie2 database found\n', output


def analysis(work):
    fixture = work / 'fixture'
    create(fixture)
    root = work / 'database'
    run(['metaphlan-db','--recipe',fixture/'recipe.json','--recipe',fixture/'recipe-long.json', '--db-root',root,'--archive-dir',fixture/'archives','--rights-reviewed'],work)
    common = ['--db_dir',root/INDEX,'--index',INDEX,'--nproc','1']
    run(['metaphlan',fixture/'reads.fastq','--input_type','fastq',*common,'--mapout',work/'reads.mapout','-s',work/'reads.sam','-o',work/'profile.tsv'],work)
    text = (work/'profile.tsv').read_text()
    assert 't__SGB1' in text and 't__EGB2' in text, text
    run(['metaphlan',work/'reads.mapout','--input_type','mapout',*common,'-o',work/'mapout.tsv'],work)
    run(['metaphlan',work/'reads.sam','--input_type','sam','--nreads','550',*common,'-o',work/'sam.tsv'],work)
    def rows(path):
        return [line for line in path.read_text().splitlines() if not line.startswith('#')]
    assert rows(work/'profile.tsv') == rows(work/'mapout.tsv') == rows(work/'sam.tsv')
    run(['metaphlan',fixture/'long.fasta','--input_type','fasta','--long_reads','--db_dir',root/(INDEX+'-long'),'--index',INDEX,'--nproc','1','--mapout',work/'long.mapout','-o',work/'long.tsv'],work)
    assert 't__SGB1' in (work/'long.tsv').read_text()
    run(['metaphlan',work/'reads.mapout','--input_type','mapout',*common,'-t','marker_pres_table','--pres_th','0','-o',work/'markers.tsv'],work)
    assert 'SGB1_marker_' in (work/'markers.tsv').read_text()
    run(['metaphlan',work/'reads.mapout','--input_type','mapout',*common,'-t','rel_ab_w_read_stats','--stat_q_egb','0.1','-o',work/'read-stats.tsv'],work)
    assert '#Average read length 150' in (work/'read-stats.tsv').read_text()
    run(['metaphlan',work/'reads.mapout','--input_type','mapout',*common,'--biom_format_output','-o',work/'profile.biom'],work)
    assert len(json.loads((work/'profile.biom').read_text())['rows'])==2
    run(['merge_metaphlan_tables.py',work/'profile.tsv',work/'mapout.tsv','-o',work/'merged.tsv'],work)
    assert 'SyntheticA_one' in (work/'merged.tsv').read_text()
    (work/'empty.tsv').write_text(''.join(line+'\n' for line in text.splitlines() if line.startswith('#')))
    run(['merge_metaphlan_tables.py',work/'profile.tsv',work/'empty.tsv','-o',work/'merge-empty.tsv'],work)
    (work/'no-headers.tsv').touch()
    run(['merge_metaphlan_tables.py',work/'no-headers.tsv','-o',work/'merge-no-headers.tsv'],work,'failure')
    (work/'bad.tsv').write_text('#mpa_synthetic_43\nnot-a-profile\n')
    run(['merge_metaphlan_tables.py',work/'bad.tsv','-o',work/'merge-bad.tsv'],work,'failure')
    run(['metaphlan2krona.py','-p',work/'profile.tsv','-k',work/'krona.tsv'],work)
    assert (work/'krona.tsv').stat().st_size > 0
    missing = run(['metaphlan',fixture/'reads.fastq','--input_type','fastq','--db_dir',work/'missing','--index',INDEX],work,'failure')
    assert 'missing' in missing
    for label, breadth in [('viral-positive','0.75'),('viral-empty','1.0')]:
        run(['metaphlan',fixture/'viral.fastq','--input_type','fastq',*common,'--profile_vsc','--vsc_breadth',breadth,'--vsc_out',work/(label+'.tsv'),'-s',work/(label+'.sam'),'--no_map','-o',work/(label+'-profile.tsv')],work)
        lines=[x for x in (work/(label+'.tsv')).read_text().splitlines() if not x.startswith('#')]
        assert 'M-Group/Cluster' in lines[0]
        assert (len(lines)>1)==(label=='viral-positive'), lines
    run(['metaphlan',fixture/'viral.fasta','--input_type','fasta','--long_reads','--db_dir',root/(INDEX+'-long'),'--index',INDEX,'--nproc','1','--profile_vsc','--vsc_out',work/'viral-long.tsv','-s',work/'viral-long.sam','--no_map','-o',work/'viral-long-profile.tsv'],work)
    assert 'M1' in (work/'viral-long.tsv').read_text()
    (work/'gtdb-map.tsv').write_text('SGB1\td__Bacteria;p__P;c__C;o__O;f__F;g__G;s__Synthetic_A\nSGB2\td__Bacteria;p__P;c__C;o__O;f__F;g__G;s__Synthetic_B\n')
    (work/'gtdb-input.tsv').write_text('#mpa_synthetic_43\nclade_name\tsample_a\tsample_b\nk__Bacteria|t__SGB1\t60\t20\nk__Bacteria|t__SGB2\t40\t80\n')
    run(['sgb_to_gtdb_profile.py','--input',work/'gtdb-input.tsv','--output',work/'gtdb-no-unclassified.tsv','--merged_profiles','--gtdb_assignment_file',work/'gtdb-map.tsv'],work,'failure')
    content=(work/'gtdb-input.tsv').read_text().replace('k__Bacteria|t__SGB1','UNCLASSIFIED\t0\t0\nk__Bacteria|t__SGB1')
    (work/'gtdb-input.tsv').write_text(content)
    run(['sgb_to_gtdb_profile.py','--input',work/'gtdb-input.tsv','--output',work/'gtdb.tsv','--merged_profiles','--gtdb_assignment_file',work/'gtdb-map.tsv'],work)
    assert 's__Synthetic_A\t60.00000\t20.00000' in (work/'gtdb.tsv').read_text()


def plots(work):
    run(['Rscript','-e','stopifnot(requireNamespace("optparse",quietly=TRUE),requireNamespace("ape",quietly=TRUE),requireNamespace("rbiom",quietly=TRUE),packageVersion("rbiom") >= "3.1.0",requireNamespace("compositions",quietly=TRUE),requireNamespace("BiocManager",quietly=TRUE),requireNamespace("microbiome",quietly=TRUE))'],work)
    (work/'merged.tsv').write_text('#mpa_synthetic_43\nclade_name\tsample_a\tsample_b\nk__Bacteria|p__Firmicutes|t__SGB1\t60\t20\nk__Bacteria|p__Proteobacteria|t__SGB2\t40\t80\n')
    (work/'r-out').mkdir()
    run(['calculate_diversity.R','--file','merged.tsv','--out_directory','r-out','--outfile_prefix','smoke','--diversity','beta','--metric','bray-curtis'],work)
    assert 'sample_a' in (work/'r-out/smoke_bray-curtis.tsv').read_text()
    (work/'tree.nwk').write_text('(sample_a:0.1,sample_b:0.2,sample_c:0.3);\n')
    run(['plot_tree_graphlan.py','--ifn_tree','tree.nwk','--ofn_prefix','tree','--figure_extension','.png'],work)
    assert (work/'tree.png').read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
    assert (work/'tree.xml').stat().st_size > 0


def strain(work):
    import bz2
    fixture = work/'fixture'
    create(fixture)
    run(['metaphlan-db','--recipe',fixture/'recipe.json','--db-root',work/'db','--archive-dir',fixture/'archives','--rights-reviewed'],work)
    original = (fixture/'reads.fastq').read_text().splitlines()
    sams = []
    for sample in range(4):
        lines = list(original)
        for start in range(0,len(lines),4):
            offset = int(lines[start].rsplit('_',1)[-1])
            position = 350 + sample*130
            if lines[start].startswith('@SGB1_') and offset <= position < offset+150:
                bases = list(lines[start+1])
                k = position-offset
                bases[k] = {'A':'C','C':'G','G':'T','T':'A'}[bases[k]]
                lines[start+1] = ''.join(bases)
        fastq = work/f'sample{sample}.fastq'
        fastq.write_text('\n'.join(lines)+'\n')
        sam = work/f'sample{sample}.sam'
        sams.append(sam)
        run(['metaphlan',fastq,'--input_type','fastq','--db_dir',work/'db'/INDEX,'--index',INDEX,'--nproc','1','--no_map','-s',sam,'-o',work/f'sample{sample}.tsv'],work)
    consensus = work/'consensus'
    consensus.mkdir()
    run(['sample2markers.py','-i',*sams,'-f','sam','-d',work/'db'/INDEX/(INDEX+'.pkl'),'-o',consensus,'-n','1'],work)
    samples = sorted(consensus.glob('*.json.bz2'))
    assert len(samples)==4
    assert all(json.loads(bz2.decompress(p.read_bytes()))['consensus_markers'] for p in samples)
    trees = work/'strain'
    trees.mkdir()
    run(['strainphlan','-s',*samples,'-d',work/'db'/INDEX/(INDEX+'.pkl'),'-c','t__SGB1','-o',trees,'-n','1'],work)
    tree = trees/'RAxML_bestTree.t__SGB1.StrainPhlAn4.tre'
    assert tree.stat().st_size > 0
    from Bio import Phylo
    assert len(Phylo.read(tree,'newick').get_terminals())==4


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['identity','analysis','plots','strain'])
    parser.add_argument('--work', type=Path)
    args = parser.parse_args()
    if args.work:
        args.work.mkdir(parents=True, exist_ok=False)
        os.environ['MPLCONFIGDIR'] = str(args.work.resolve()/'mpl-cache')
        globals()[args.mode](args.work.resolve())
    else:
        with tempfile.TemporaryDirectory(prefix='metaphlan-check-') as temp:
            os.environ['MPLCONFIGDIR'] = str(Path(temp)/'mpl-cache')
            globals()[args.mode](Path(temp))
    print('METAPHLAN_CHECK_PASS', args.mode)
