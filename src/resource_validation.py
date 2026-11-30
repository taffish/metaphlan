"""Shared offline database integrity contract for installation and discovery."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import urlsplit

SCHEMA = 'taffish.metaphlan.db.v1'
SAFE = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,150}\Z')
FIXED = {'FORMAT', 'recipe.json', 'RESOURCE_LICENSE.txt', 'SHA256SUMS', 'READY'}

def catalog():
    return json.loads(Path(__file__).with_name('resource_catalog.json').read_text())

def safe(value):
    if not isinstance(value, str) or not SAFE.fullmatch(value) or '..' in value:
        raise ValueError('unsafe resource name')
    return value

def https(value):
    u = urlsplit(value)
    if u.scheme != 'https' or not u.netloc or u.username or u.password or u.query or u.fragment:
        raise ValueError('public HTTPS source without credentials required')

def index_files(index):
    return {index + '.' + p + '.bt2l' for p in ['1', '2', '3', '4', 'rev.1', 'rev.2']}

def mmi_name(rec):
    return rec['index'] + ''.join(rec['minimap2_presets']).replace(',', '_').replace('-', '_') + '.mmi'

def output_files(rec):
    prefix = rec['index']
    names = index_files(prefix) | {prefix + s for s in ['.pkl', '.fna', '_VSG.fna', '_VINFO.csv', '.nwk']}
    if rec['minimap2_presets']:
        names.add(mmi_name(rec))
    return names

def recipe_check(rec):
    fields = {'id', 'index', 'version', 'files', 'stage_bytes', 'minimap2_presets', 'license', 'attribution', 'license_url', 'source'}
    if not isinstance(rec, dict) or set(rec) != fields:
        raise ValueError('invalid database recipe fields')
    for field in ['id', 'index', 'version']:
        safe(rec[field])
    for field in ['license', 'attribution', 'license_url', 'source']:
        if not isinstance(rec[field], str) or not rec[field].strip() or len(rec[field]) > 10000:
            raise ValueError('missing source/license information')
    https(rec['source']); https(rec['license_url'])
    if type(rec['stage_bytes']) is not int or rec['stage_bytes'] <= 0:
        raise ValueError('positive staging space estimate required')
    # Only the documented default long-read profile is prepared by this helper.
    if rec['minimap2_presets'] not in ([], ['-x', 'asm20', '-B', '3', '-O', '3,12']):
        raise ValueError('unsupported minimap2 presets; use a separately prepared local database')
    if not isinstance(rec['files'], list) or len(rec['files']) != 3:
        raise ValueError('exact database tar, index tar and tree required')
    names, extracted = set(), set()
    for item in rec['files']:
        if not isinstance(item, dict) or set(item) != {'filename', 'url', 'size', 'checksum', 'members'}:
            raise ValueError('invalid source file metadata')
        name = safe(item['filename'])
        if name in names:
            raise ValueError('duplicate source name')
        names.add(name); https(item['url'])
        if type(item['size']) is not int or item['size'] <= 0:
            raise ValueError('positive source size required')
        if not isinstance(item['checksum'], str) or not re.fullmatch(r'(sha256:[a-f0-9]{64}|md5:[a-f0-9]{32})', item['checksum']):
            raise ValueError('fixed source checksum required')
        if not isinstance(item['members'], list):
            raise ValueError('explicit tar member inventory required')
        for member in item['members']:
            safe(member)
            if member in extracted:
                raise ValueError('duplicate archive member')
            extracted.add(member)
    prefix = rec['index']
    wanted = index_files(prefix) | {prefix + s for s in ['_SGB.fna.bz2', '.pkl', '_VSG.fna.bz2', '_VINFO.csv']}
    if extracted != wanted or names != {prefix + s for s in ['.tar', '_bt2.tar', '.nwk']}:
        raise ValueError('incomplete or unexpected source members')
    known = catalog().get(rec['id'])
    if known is not None and known != rec:
        raise ValueError('fixed catalog identity differs')
    return rec

def _open_file(name, directory=None):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        raise ValueError('not a regular database file: ' + str(name))
    return fd

def _hash(stream, algorithm='sha256'):
    h = hashlib.new(algorithm)
    for block in iter(lambda: stream.read(8 * 1024**2), b''):
        h.update(block)
    return h.hexdigest()

def digest(path):
    with os.fdopen(_open_file(path), 'rb') as stream:
        return _hash(stream)

def valid_data(path, rec):
    algorithm, checksum = rec['checksum'].split(':')
    with os.fdopen(_open_file(path), 'rb') as stream:
        return os.fstat(stream.fileno()).st_size == rec['size'] and _hash(stream, algorithm) == checksum

def _read(fd, name):
    with os.fdopen(_open_file(name, fd), 'rb') as stream:
        data = stream.read(1024**2 + 1)
    if len(data) > 1024**2:
        raise ValueError('resource metadata too large')
    return data.decode('utf-8')

def license_text(rec):
    return '\n'.join(rec[k] for k in ['license', 'attribution', 'source', 'license_url']) + '\n'

def verify_fd(fd, name, expected=None):
    rec = recipe_check(json.loads(_read(fd, 'recipe.json')))
    if name != rec['id'] or (expected is not None and rec != expected):
        raise ValueError('resource ID/recipe differs')
    fresh = os.open('.', os.O_RDONLY | os.O_DIRECTORY, dir_fd=fd)
    try:
        names = set(os.listdir(fresh))
    finally:
        os.close(fresh)
    if names != FIXED | output_files(rec):
        raise ValueError('unexpected/missing resource files: ' + name)
    if _read(fd, 'FORMAT') != SCHEMA + '\n':
        raise ValueError('resource schema mismatch')
    inventory = _read(fd, 'SHA256SUMS')
    if _read(fd, 'READY') != hashlib.sha256(inventory.encode()).hexdigest() + '\n':
        raise ValueError('invalid READY receipt')
    wanted = names - {'SHA256SUMS', 'READY'}
    seen = set()
    for line in inventory.splitlines():
        m = re.fullmatch(r'([a-f0-9]{64})  ([A-Za-z0-9][A-Za-z0-9._-]{0,150})', line)
        if not m or m[2] not in wanted or m[2] in seen:
            raise ValueError('invalid resource inventory')
        with os.fdopen(_open_file(m[2], fd), 'rb') as stream:
            before = os.fstat(stream.fileno())
            if before.st_size <= 0 or _hash(stream) != m[1]:
                raise ValueError('resource checksum/size mismatch: ' + m[2])
            after = os.fstat(stream.fileno())
            current = os.stat(m[2], dir_fd=fd, follow_symlinks=False)
            for key in ['st_dev', 'st_ino', 'st_size', 'st_mtime_ns', 'st_ctime_ns']:
                if getattr(before, key) != getattr(after, key) or getattr(after, key) != getattr(current, key):
                    raise ValueError('resource file changed during verification')
        seen.add(m[2])
    if seen != wanted or _read(fd, 'RESOURCE_LICENSE.txt') != license_text(rec):
        raise ValueError('incomplete inventory/license mismatch')
    current = os.open('.', os.O_RDONLY | os.O_DIRECTORY, dir_fd=fd)
    try:
        if set(os.listdir(current)) != names:
            raise ValueError('resource membership changed during verification')
    finally:
        os.close(current)
    return rec

def verify_member(member, expected=None):
    fd = os.open(member, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        return verify_fd(fd, member.name, expected)
    finally:
        os.close(fd)

def verify_root(root):
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        names = sorted(os.listdir(fd))
        if not names:
            raise ValueError('empty resource root')
        result = []
        for name in names:
            child = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            try:
                result.append(verify_fd(child, name))
                before = os.fstat(child)
                after = os.stat(name, dir_fd=fd, follow_symlinks=False)
                if (before.st_dev, before.st_ino) != (after.st_dev, after.st_ino) or not stat.S_ISDIR(after.st_mode):
                    raise ValueError('resource member directory changed during verification')
            finally:
                os.close(child)
        current = os.open('.', os.O_RDONLY | os.O_DIRECTORY, dir_fd=fd)
        try:
            if sorted(os.listdir(current)) != names:
                raise ValueError('resource root membership changed during verification')
        finally:
            os.close(current)
        return result
    finally:
        os.close(fd)

if __name__ == '__main__':
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: resource_validation.py ROOT')
        verify_root(Path(sys.argv[1]).resolve(strict=True))
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print('METAPHLAN_RESOURCE_ERROR ' + str(exc), file=sys.stderr)
        sys.exit(2)
