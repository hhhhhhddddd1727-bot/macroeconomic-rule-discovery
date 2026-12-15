"""Download and fingerprint a source or check an existing local snapshot.

Fingerprints distinguish archives from their uncompressed members. A changed
archive is accepted only for identical member names and contents. Changed data
are never silently substituted. No raw data are distributed by this code.
"""
import argparse, concurrent.futures, datetime as dt, hashlib, io, json, sys
import urllib.request, zipfile
from pathlib import Path
from sources import URLS
HERE = Path(__file__).resolve().parent
LOCK = HERE / 'checksums.json'
RAW = HERE / 'private' / 'raw'
META = HERE / 'private' / 'meta'


def digest(b):
    return hashlib.sha256(b).hexdigest()


def fingerprint(name, raw):
    d = dict(bytes=len(raw), sha256=digest(raw))
    if name.endswith(('.zip','.xlsx')):
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            members = sorted(n for n in z.namelist() if not n.endswith('/'))
            if not members or len(members) != len(set(members)):
                raise ValueError('Empty archive or duplicate member names')
            # Reading members to EOF validates the archive CRC as well.
            d['member_sha256'] = {}
            for n in members:
                if z.getinfo(n).file_size>550_000_000:
                    raise ValueError('Member exceeds the expected size limit')
                h=hashlib.sha256()
                with z.open(n) as member:
                    for chunk in iter(lambda:member.read(1<<20), b''):
                        h.update(chunk)
                d['member_sha256'][n]=h.hexdigest()
    elif name.endswith('.json'):
        doc = json.loads(raw)
        if ('api' not in doc or doc['api'].get('version')!='2' or
                not (doc.get('values') or doc.get('countries'))):
            raise ValueError('Not a DataMapper response')
    return d


def compare(name, record, ref):
    if record['url'] != ref['url']:
        raise ValueError(f'{name}: source changed')
    if record['sha256'] == ref['sha256']:
        if record.get('member_sha256') != ref.get('member_sha256'):
            raise ValueError(f'{name}: inconsistent member hashes')
        return 'exact'
    if record.get('member_sha256') and record['member_sha256'] == ref.get('member_sha256'):
        return 'container changed, members identical'
    raise ValueError(f'{name}: payload changed. Restore matching snapshot; do not update the lock.')


def fetch(name, download):
    p = RAW / name
    m = META / (name+'.json')
    url = URLS[name]
    if not p.exists():
        if not download:
            raise FileNotFoundError(str(p)+' missing; run with --fetch')
        with urllib.request.urlopen(url, timeout=180) as r:
            if r.status!=200:
                raise ValueError(f'{name}: HTTP {r.status}')
            b = r.read()
            now = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
            details = {'url':url,'retrieved_utc':now,
                       'last_modified_header':r.headers.get('Last-Modified'),
                       'content_type':r.headers.get_content_type()}
        f = fingerprint(name,b)
        with p.open('xb') as h:
            h.write(b)
        m.write_text(json.dumps({**details,**f},indent=2)+'\n',encoding='utf-8')
    else:
        f = fingerprint(name, p.read_bytes())
        details = json.loads(m.read_text(encoding='utf-8')) if m.exists() else {'url':url}
        if 'sha256' in details and details['sha256']!=f['sha256']:
            raise ValueError(f'{name}: metadata mismatch; verify cached files')
    return {**details,**f}


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('names',nargs='*',help='individual asset names; default: all files')
    ap.add_argument('--fetch',action='store_true',help='download absent assets')
    ap.add_argument('--record',action='store_true',help='initial researchers only; cannot overwrite lock')
    args = ap.parse_args()
    if args.record and (args.names or LOCK.exists()):
        raise RuntimeError('Run --record once for all files in a new snapshot only')
    reference = json.loads(LOCK.read_text(encoding='utf-8')) if LOCK.exists() else None
    if reference is None and not args.record:
        raise RuntimeError('No snapshot lock. Restore checksums.json to reproduce.')
    if reference and set(reference)!=set(URLS):
        raise RuntimeError('Registry and snapshot differ')
    for directory in (RAW,META):
        directory.mkdir(parents=True,exist_ok=True)
    todo = sorted(set(args.names or URLS))
    output = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        jobs = {executor.submit(fetch,n,args.fetch):n for n in todo}
        for future in concurrent.futures.as_completed(jobs):
            name = jobs[future]
            try:
                result = future.result()
                status = compare(name,result,reference[name]) if reference else 'unlocked'
                print(name, result['bytes'], status, flush=True)
                output[name] = result
            except Exception as exc:
                print(name,type(exc).__name__,exc,file=sys.stderr,flush=True)
    if len(output)!=len(todo):
        sys.exit(1)
    if args.record:
        if any('retrieved_utc' not in d for d in output.values()):
            raise RuntimeError('Cannot record without retrieval dates')
        with LOCK.open('x',encoding='utf-8') as h:
            h.write(json.dumps(output,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
