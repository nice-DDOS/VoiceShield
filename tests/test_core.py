import io, unittest, hashlib
from unittest.mock import patch
import numpy as np
import soundfile as sf
from core import analyze, read_audio

def sample(seconds=2,sr=16000):
    t=np.arange(int(seconds*sr))/sr
    b=io.BytesIO();sf.write(b,.25*np.sin(2*np.pi*440*t),sr,format='WAV');return b.getvalue()

class TestCore(unittest.TestCase):
    def test_signal(self):
        raw=sample()
        with patch('core.MODEL') as m:
            m.is_file.return_value=False
            r=analyze(raw)
        self.assertEqual(r['metadata']['sha256'],hashlib.sha256(raw).hexdigest())
        self.assertEqual(r['metadata']['duration'],2)
        self.assertEqual(r['detection']['state'],'unavailable')
        self.assertAlmostEqual(r['signal']['rms_dbfs'],-15.05,places=1)
    def test_limit(self):
        with self.assertRaises(ValueError):read_audio(sample(31))
    def test_silence(self):
        b=io.BytesIO();sf.write(b,np.zeros(32000),16000,format='WAV')
        with patch('core.MODEL') as m:
            m.is_file.return_value=True
            self.assertEqual(analyze(b.getvalue())['detection']['state'],'inconclusive')
    def test_mock_inference(self):
        with patch('core.MODEL') as m,patch('core.session') as s:
            m.is_file.return_value=True;s.return_value.run.return_value=[np.array([[2.,0.]])]
            d=analyze(sample(5))['detection']
            self.assertEqual(d['state'],'unvalidated');self.assertAlmostEqual(d['windows'][0]['synthetic_score'],.8808,places=4)

if __name__=='__main__':unittest.main()
