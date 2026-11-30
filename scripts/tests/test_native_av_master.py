import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from native_av_master import master, inspect_clip


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'requires FFmpeg')
class NativePerformanceTests(unittest.TestCase):
    def test_nonzero_trim_preserves_the_corresponding_native_audio_samples(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)
            # Sparse pulses make accidental silence trimming or audio offsets observable.
            voice = np.zeros((96000, 2), dtype=np.float32)
            voice[30000:31000] = .25
            voice[60000:61000] = -.25
            sf.write(p / 'original.wav', voice, 48000, subtype='FLOAT')
            subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
                            'testsrc2=size=128x72:rate=24:duration=2', '-i', str(p/'original.wav'),
                            '-vf', 'setparams=range=limited:colorspace=bt709:color_primaries=bt709:color_trc=bt709',
                            '-c:v', 'libx264', '-qp', '0', '-c:a', 'pcm_f32le', str(p/'source.mov')], check=True)
            script = {'title': 'native timing', 'shots': [
                {'id': 'a', 'file': 'source.mov', 'first_frame': 6, 'end_frame': 30},
                {'id': 'b', 'file': 'source.mov', 'first_frame': 30, 'end_frame': 42,
                 'crop': [16, 8, 64, 36]}]}
            report = master(script, p, p/'out')
            result, rate = sf.read(p/'out/native.wav', dtype='float32', always_2d=True)
            np.testing.assert_array_equal(result, voice[12000:84000])
            self.assertEqual(rate, 48000)
            self.assertEqual(report['verified_frames'], 36)
            # Independent source crop at the cut. Both the framing and input frame must match.
            pixels = ['-an', '-frames:v', '1', '-pix_fmt', 'yuv420p', '-f', 'rawvideo', '-']
            expected = subprocess.check_output([
                'ffmpeg', '-v', 'error', '-i', str(p/'source.mov'), '-vf',
                r'select=eq(n\,30),colorspace=all=bt709:range=tv:format=yuv420p,'
                'crop=64:36:16:8,scale=128:72:flags=lanczos', *pixels])
            actual = subprocess.check_output([
                'ffmpeg', '-v', 'error', '-i', str(p/'out/picture_01.mp4'), *pixels])
            self.assertEqual(actual, expected)
            script['shots'][1]['crop'] = [100, 8, 64, 36]
            with self.assertRaisesRegex(ValueError, 'crop must fit'):
                master(script, p, p/'invalid')
            self.assertFalse((p/'invalid').exists())
            self.assertEqual(report['user_acceptance'], 'not_reviewed')
            self.assertTrue(all(s['audio_interval'] == s['video_interval'] for s in report['shots']))
            self.assertNotEqual(report['acceptance'], 'passed')
            with self.assertRaises(ValueError):
                inspect_clip(p/'source.mov', 40, 60)

    def test_declared_prop_failure_blocks_before_any_render_or_source_access(self):
        # A known bad shot must not reach FFmpeg even when its file is absent.
        for result in ("fail", "unverified", None):
            with self.subTest(result=result), tempfile.TemporaryDirectory() as directory:
                p = Path(directory)
                shot = {"id": "food-transfer", "file": "never-open.mp4",
                        "first_frame": 0, "end_frame": 24,
                        "continuity": {"story_causality": "pass", "object_identity": result,
                                       "actor_positions": "pass", "action": "pass",
                                       "evidence": ["review/transfer-frames.jpg"]}}
                with self.assertRaisesRegex(ValueError, "object_identity"):
                    master({"title": "rejected", "continuity_required": True,
                            "shots": [shot]}, p, p / "out")
                self.assertFalse((p / "out").exists())

    def test_pass_labels_without_actual_evidence_do_not_allow_rendering(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)
            shot = {"id": "unsubstantiated", "file": "never-open.mp4",
                    "continuity": {"story_causality": "pass", "object_identity": "pass",
                                   "actor_positions": "pass", "action": "pass",
                                   "evidence": ["does-not-exist.jpg"]}}
            with self.assertRaisesRegex(ValueError, "evidence file missing"):
                master({"title": "no evidence", "continuity_required": True,
                        "shots": [shot]}, p, p / "out")
            self.assertFalse((p / "out").exists())

    def test_silent_video_is_not_accepted_as_a_native_performance(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'silent.mp4'
            subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
                            'testsrc2=size=128x72:rate=24:duration=1', str(path)], check=True)
            with self.assertRaisesRegex(ValueError, 'native dialogue audio is missing'):
                inspect_clip(path, 0, 20)


if __name__ == '__main__':
    unittest.main()
