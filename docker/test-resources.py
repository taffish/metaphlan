"""Synthetic offline installer regression, including immutable old resources."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from resource_fixture import create, INDEX


def snapshot(root):
    return {str(p.relative_to(root)): (os.readlink(p) if p.is_symlink() else hashlib.sha256(p.read_bytes()).hexdigest())
            for p in root.rglob('*') if p.is_file() or p.is_symlink()}


def check(work):
    fixture = work/'fixture'
    rec = create(fixture)
    root = work/'shared db'
    receipts = []
    def run(extra, ok=True, needle=None):
        cmd = ['metaphlan-db', *map(str, extra)]
        result = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        receipts.append(dict(argv=cmd, exit=result.returncode, output=result.stdout))
        (work/'receipts.json').write_text(json.dumps(receipts, indent=2)+'\n')
        assert (result.returncode == 0) == ok, result.stdout
        if needle:
            assert needle in result.stdout, result.stdout
        return result.stdout
    setup = ['--recipe',fixture/'recipe.json','--db-root',root,'--archive-dir',fixture/'archives','--rights-reviewed']
    planned = json.loads(run(setup+['--dry-run']))
    assert planned['resources'][0]['license'] and not root.exists()
    run(setup[:-1],False,'--rights-reviewed')
    run(['--recipe',fixture/'recipe.json','--db-root',root,'--rights-reviewed'],False,'network disabled')
    cache = work/('.'+root.name+'.metaphlan-cache')
    first = rec['files'][0]
    # A zero-byte partial must be recoverable, not mistaken for a complete file.
    (cache/(first['checksum'].replace(':','-')+'.partial')).touch()
    run(setup,True,'RESOURCE_READY')
    original = snapshot(root)
    run(setup,True,'RESOURCE_ALREADY_READY')
    assert snapshot(root) == original
    run(['--db-root',root,'--verify'],True,'RESOURCE_VERIFY_PASS')
    link = work/'valid link'
    link.symlink_to(root, target_is_directory=True)
    run(['--db-root',link,'--verify'])
    run([*setup[:3],link,*setup[4:]],True,'RESOURCE_ALREADY_READY')
    broken = work/'dangling'
    broken.symlink_to(work/'missing', target_is_directory=True)
    run(['--recipe',fixture/'recipe.json','--db-root',broken,'--archive-dir',fixture/'archives','--rights-reviewed'],False,'symlink')
    assert broken.is_symlink() and not (work/'missing').exists()
    old = root/INDEX/(INDEX+'.nwk')
    saved = old.read_bytes()
    old.write_bytes(b'bad\n')
    damaged = snapshot(root)
    run(setup+['--force'],False,'checksum')
    run(['--recipe',fixture/'recipe-long.json','--db-root',root,'--archive-dir',fixture/'archives','--rights-reviewed'],False,'checksum')
    assert snapshot(root) == damaged
    old.write_bytes(saved)
    outside = work/'outside'
    outside.mkdir()
    (outside/'keep').write_text('never remove\n')
    sibling = root/'old-link'
    sibling.symlink_to(outside,target_is_directory=True)
    run(setup+['--force'],False)
    assert (outside/'keep').read_text() == 'never remove\n' and sibling.is_symlink()
    sibling.unlink()
    stage = cache/'.stage-old-recovery'
    stage.mkdir()
    (stage/'keep').write_text('old interrupted session\n')
    # Install another member; unrelated recovery staging is not disposable.
    run(['--recipe',fixture/'recipe-long.json','--db-root',root,'--archive-dir',fixture/'archives','--rights-reviewed'])
    assert (stage/'keep').read_text() == 'old interrupted session\n'
    run(['--db-root',root,'--verify'])
    newroot = work/'resume'
    newcache = work/'.resume.metaphlan-cache'
    newcache.mkdir(mode=0o700)
    blob = newcache/(first['checksum'].replace(':','-')+'.download')
    blob.write_bytes(b'bad')
    recovery = ['--recipe',fixture/'recipe.json','--db-root',newroot,'--archive-dir',fixture/'archives','--rights-reviewed']
    run(recovery,False,'corrupt download cache')
    run(recovery+['--force'])
    run(recovery,True,'RESOURCE_ALREADY_READY')
    assert not (cache/'install.active').exists() and not (newcache/'install.active').exists()
    assert not list(newcache.glob('.stage-*'))
    print('RESOURCE_REGRESSION_PASS',len(receipts))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--work',type=Path)
    args = parser.parse_args()
    if args.work:
        args.work.mkdir(parents=True,exist_ok=False)
        check(args.work.resolve())
    else:
        with tempfile.TemporaryDirectory(prefix='metaphlan-resource-test-') as temp:
            check(Path(temp))
