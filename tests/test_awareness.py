import hashlib,json,tempfile,unittest,wave
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
import awareness_server as app
class LabTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name);self.hashes={}
        for i,k in enumerate(('genuine','synthetic')):
            p=self.root/(k+'.wav')
            with wave.open(str(p),'wb') as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(bytes([i,0])*1600)
            self.hashes[k]=hashlib.sha256(p.read_bytes()).hexdigest()
        (self.root/'genuine.json').write_text(json.dumps({'sha256':self.hashes['genuine'],'ID':'original_198_2','label':'real','dialect':'Egypt'}))
        for k,v in [('AUDIO',self.root),('EXPECTED',self.hashes),('ORDER',['genuine','synthetic'])]:
            q=patch.object(app,k,v);q.start();self.addCleanup(q.stop)
        self.client=TestClient(app.app)
    def test_status(self):
        r=self.client.get('/api/status');self.assertEqual(r.json(),{'ready':True,'slots':['A','B']});self.assertEqual(r.headers['cache-control'],'no-store')
    def test_keys(self):
        self.assertEqual(self.client.get('/api/report-keys').json(),{'A':{'sha256':self.hashes['genuine']},'B':{'sha256':self.hashes['synthetic']}})
    def test_audio(self):
        self.assertEqual(self.client.get('/audio/A').content,(self.root/'genuine.wav').read_bytes());self.assertEqual(self.client.get('/audio/C').status_code,404)
    def test_evidence(self):
        d=self.client.get('/api/evidence').json();self.assertEqual(d['A']['label'],'real');self.assertEqual(d['B']['provenance'],'presenter_supplied_unverified')
    def test_observations(self):
        self.assertEqual(self.client.get('/api/observations').json(),{})
        report={'md5':hashlib.md5((self.root/'genuine.wav').read_bytes()).hexdigest(),'verdict':'real','service':'Test','date':'2026-12-09','note':'fixture'}
        with patch.object(app,'OBSERVED',{'genuine':report}):
            self.assertEqual(self.client.get('/api/observations').json(),{self.hashes['genuine']:report})
    def test_tamper(self):
        (self.root/'synthetic.wav').write_bytes(b'invalid');self.assertEqual(self.client.get('/api/status').status_code,503)
    def test_missing_metadata(self):
        (self.root/'genuine.json').unlink();self.assertEqual(self.client.get('/api/status').status_code,503)
if __name__=='__main__':unittest.main()
