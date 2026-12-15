"""Offline release-contract tests. Archive fixtures are strings, never economic data."""
import io
import csv
import hashlib
import json
import unittest
import zipfile
from fetch import compare, fingerprint, LOCK, HERE, digest
from sources import URLS
from wdi import CUT, START, reserved


def bundle(value=b'payload', method=zipfile.ZIP_STORED):
    b=io.BytesIO()
    with zipfile.ZipFile(b,mode='w',compression=method) as z:
        z.writestr('asset.txt',value)
    return dict(url='unit:test',**fingerprint('asset.zip',b.getvalue()))


class TestSnapshot(unittest.TestCase):
    def test_repacked(self):
        old=bundle()
        new=bundle(method=zipfile.ZIP_DEFLATED)
        self.assertNotEqual(old['sha256'],new['sha256'])
        self.assertEqual(compare('x',old,new),'container changed, members identical')

    def test_changed(self):
        with self.assertRaises(ValueError):
            compare('x',bundle(b'revised'),bundle())

    def test_lock(self):
        declared=json.loads(LOCK.read_bytes())
        self.assertEqual(set(declared),set(URLS))
        for name,m in declared.items():
            self.assertEqual(m['url'],URLS[name])
            self.assertTrue(m['retrieved_utc'].endswith('+00:00'))
            self.assertRegex(m['sha256'],r'^[0-9a-f]{64}$')
            if name.endswith(('.zip','.xlsx')):
                self.assertGreater(len(m['member_sha256']),0)
                for d in m['member_sha256'].values():
                    self.assertRegex(d,r'^[0-9a-f]{64}$')

    def test_development_bounds(self):
        info=json.loads((HERE/'wdi_coverage.json').read_bytes())
        self.assertEqual(info['rows'],info['economies']*(CUT-START+1))
        self.assertEqual((info['start'],info['end']),(1980,2012))
        for code in ('AAA','BBB','CCC','DDD','EEE'):
            n=int(hashlib.sha256(('phase3:'+code).encode('ascii')).hexdigest()[:2],16)
            self.assertEqual(reserved(code),n<64)

    def test_local_tables_if_present(self):
        d=json.loads((HERE/'inventory.json').read_bytes())
        records=[d[k]['development'] for k in ['usmpd','eampd','bs']]+[d['development']]
        records.append(dict(name='wdi_dev.csv',**json.loads((HERE/'wdi_coverage.json').read_bytes())))
        for manifest in ('weo_coverage.json','weo_validation_coverage.json','metadata_coverage.json'):
            records.append(json.loads((HERE/manifest).read_bytes()))
        if not any((HERE/'private'/r['name']).exists() for r in records):
            self.skipTest('No private inputs: release-contract tests only')
        for r in records:
            path=HERE/'private'/r['name']
            if path.exists():
                self.assertEqual(r['sha256'],digest(path.read_bytes()))

    def test_fiscal_locks(self):
        for p in ['weo_checksums.json','weo_metadata_checksums.json','weo_individual_checksums.json']:
            for m in json.loads((HERE/p).read_bytes()).values():
                self.assertTrue(m['url'].startswith('https://api.imf.org/'))
                self.assertRegex(m['sha256'],r'^[0-9a-f]{64}$')
        final=json.loads((HERE/'weo_validation_coverage.json').read_bytes())
        self.assertTrue(final['development_matched'])
        self.assertEqual(final['additional_empty_historical_keys'],33)
        self.assertEqual(final['rows'],197*45)

    def test_development_scope(self):
        dev=HERE/'private'/'weo_dev.csv'
        if not dev.exists():
            self.skipTest('Run weo.py to generate data')
        with dev.open(encoding='utf8') as h:
            keys={(r['iso3'],int(r['year'])) for r in csv.DictReader(h)}
        self.assertEqual(len(keys),141*33)
        self.assertTrue(all(not reserved(k) and START<=y<=CUT for k,y in keys))

if __name__=='__main__':
    unittest.main()
