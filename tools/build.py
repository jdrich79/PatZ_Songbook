"""Build songs.enc from a songbook JSON file, keeping every song's code permanent.

Usage: python3 tools/build.py songbook.json "group passcode" [--rename]

codes.json is the permanent record. Each song has an id ("number") and a code.
A recorded id always gets its recorded code. A new song takes the next number
under its letter. Codes of removed songs are never reused. Never edit codes.json
by hand, and keep songbook.json and the passcode out of this public project.
"""
import json, os, re, sys
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def assign(songs, record, rename=False):
    record = {k: dict(v) for k, v in record.items()}
    ids = [s['number'] for s in songs if s.get('number')]
    if len(ids) != len(set(ids)):
        raise SystemExit('Two songs share the same number.')
    top = max([int(k) for k in record] + ids + [0])
    for s in songs:
        if not s.get('number'):
            top += 1
            s['number'] = top
        key = str(s['number'])
        old = record.get(key)
        if old:
            if old['title'] != s['title'] and not rename:
                raise SystemExit(f"Song {key} was \"{old['title']}\" and is now \"{s['title']}\". "
                                 'If it is the same song with a corrected title, use --rename.')
            old['title'] = s['title']
        else:
            bare = re.sub('[^A-Za-z0-9]', '', re.sub('^(the|an?) ', '', s['title'], flags=re.I))
            letter = (bare or 'X')[0].upper()
            last = max([int(v['code'][1:]) for v in record.values() if v['code'][0] == letter] + [0])
            record[key] = {'code': letter + str(last + 1), 'title': s['title']}
        s['code'] = record[key]['code']
    return record

def lock(data, passcode):
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(hashes.SHA256(), 32, salt, 600000).derive('-'.join(passcode.lower().split()).encode())
    return salt + iv + AESGCM(key).encrypt(iv, data, None)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--rename']
    book = json.load(open(args[0]))
    path = os.path.join(ROOT, 'codes.json')
    record = json.load(open(path)) if os.path.exists(path) else {}
    record = assign(book['songs'], record, '--rename' in sys.argv)
    book['codeset'] = 2
    ver = os.path.join(ROOT, 'songs.ver')
    book['release'] = (json.load(open(ver))['release'] if os.path.exists(ver) else 0) + 1
    open(os.path.join(ROOT, 'songs.enc'), 'wb').write(lock(json.dumps(book).encode(), args[1]))
    json.dump(record, open(path, 'w'), indent=1)
    json.dump({'release': book['release']}, open(ver, 'w'))
    print('release', book['release'], '-', len(book['songs']), 'songs built,', len(record), 'codes on record')
