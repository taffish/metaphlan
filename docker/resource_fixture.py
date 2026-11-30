"""Deterministic synthetic sequences, real indexes and fixed offline source archives."""
import bz2
import hashlib
import json
from pathlib import Path
import pickle
import random
import subprocess
import tarfile

INDEX = 'mpa_synthetic_43'


def create(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    db = root / 'source'
    db.mkdir()
    rng = random.Random(430)
    sequences, markers, taxonomy = {}, {}, {}
    for clade, kingdom, genus, species in [('SGB1', 'Bacteria', 'SyntheticA', 'one'), ('EGB2', 'Eukaryota', 'SyntheticB', 'two')]:
        lineage = f'k__{kingdom}|p__P{clade}|c__C{clade}|o__O{clade}|f__F{clade}|g__{genus}|s__{genus}_{species}|t__{clade}'
        taxonomy[lineage] = ('2|3|4|5|6|7|8|9', 1000000)
        for number in range(25):
            name = f'{clade}_marker_{number}'
            sequences[name] = ''.join(rng.choice('ACGT') for _ in range(1200))
            markers[name] = dict(clade='t__' + clade, len=1200, ext=[])
    fasta = ''.join(f'>{name}\n{seq}\n' for name, seq in sequences.items())
    viral_sequence = ''.join(rng.choice('ACGT') for _ in range(1200))
    viral = '>VDB|Synthetic|M1-C1\n' + viral_sequence + '\n'
    (db / (INDEX + '.fna')).write_text(fasta + viral)
    (db / (INDEX + '_SGB.fna.bz2')).write_bytes(bz2.compress(fasta.encode()))
    (db / (INDEX + '_VSG.fna.bz2')).write_bytes(bz2.compress(viral.encode()))
    (db / (INDEX + '_VINFO.csv')).write_text('M-Group/Cluster\tTaxID\tDescription\nM1\t1\tSynthetic virus\n')
    (db / (INDEX + '.pkl')).write_bytes(bz2.compress(pickle.dumps(dict(taxonomy=taxonomy, markers=markers, merged_taxon={}), protocol=2)))
    with (root / 'bowtie2-build.log').open('w') as log:
        subprocess.run(['bowtie2-build', '--large-index', '--threads', '1', str(db / (INDEX + '.fna')), str(db / INDEX)], stdout=log, stderr=subprocess.STDOUT, check=True)
    archives = root / 'archives'
    archives.mkdir()
    groups = [(INDEX + '.tar', [INDEX+s for s in ['_SGB.fna.bz2', '.pkl', '_VSG.fna.bz2', '_VINFO.csv']]),
              (INDEX + '_bt2.tar', [INDEX+'.'+s+'.bt2l' for s in ['1','2','3','4','rev.1','rev.2']])]
    files = []
    for name, members in groups:
        with tarfile.open(archives / name, 'w') as archive:
            for member in members:
                info = archive.gettarinfo(str(db / member), arcname=member)
                info.uid = info.gid = info.mtime = 0
                info.uname = info.gname = ''
                info.mode = 0o644
                with (db / member).open('rb') as stream:
                    archive.addfile(info, stream)
        files.append(dict(filename=name, members=members))
    tree = INDEX+'.nwk'
    (archives / tree).write_text('(t__SGB1:0.1,t__EGB2:0.2);\n')
    files.append(dict(filename=tree, members=[]))
    for item in files:
        data = (archives / item['filename']).read_bytes()
        item.update(url='https://example.invalid/'+item['filename'], size=len(data), checksum='sha256:'+hashlib.sha256(data).hexdigest())
    rec = dict(id=INDEX, index=INDEX, version='synthetic-43', files=files, stage_bytes=64*1024**2,
               minimap2_presets=[], license='CC0-1.0 synthetic validation fixture; not a production database.',
               attribution='TAFFISH synthetic fixture', license_url='https://creativecommons.org/publicdomain/zero/1.0/',
               source='https://github.com/taffish/metaphlan')
    (root / 'recipe.json').write_text(json.dumps(rec, indent=2)+'\n')
    longrec = dict(rec, id=INDEX+'-long', minimap2_presets=['-x','asm20','-B','3','-O','3,12'])
    (root / 'recipe-long.json').write_text(json.dumps(longrec, indent=2)+'\n')
    with (root / 'reads.fastq').open('w') as out, (root / 'long.fasta').open('w') as long:
        for name, seq in sequences.items():
            long.write(f'>{name}\n{seq}\n')
            for offset in range(0, 1050, 100):
                read = seq[offset:offset+150]
                out.write(f'@{name}_{offset}\n{read}\n+\n'+ 'I'*150+'\n')
    (root/'viral.fastq').write_text(''.join(f'@viral_{i}\n{viral_sequence[i:i+150]}\n+\n'+ 'I'*150+'\n' for i in range(0,1050,100)))
    (root/'viral.fasta').write_text('>viral\n'+viral_sequence+'\n')
    return rec


if __name__ == '__main__':
    import sys
    create(sys.argv[1])
