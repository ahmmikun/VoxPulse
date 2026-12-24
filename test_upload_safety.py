import pathlib
import unittest
from upload_safety import private_upload

class FakeUpload:
    def __init__(self, filename):
        self.filename = filename
    def save(self, path):
        pathlib.Path(path).write_bytes(b"synthetic")

class UploadSafetyTest(unittest.TestCase):
    def test_user_filename_is_never_used_as_destination(self):
        with private_upload(FakeUpload("../../outside.wav")) as (path, scratch):
            self.assertEqual(path.parent, scratch)
            self.assertEqual(path.name, "input.wav")
            self.assertEqual(path.read_bytes(), b"synthetic")
            with private_upload(FakeUpload("../../outside.wav")) as (other, _):
                self.assertNotEqual(path, other)
        self.assertFalse(path.exists())

    def test_unknown_suffix(self):
        with self.assertRaises(ValueError):
            with private_upload(FakeUpload("unsafe.py")):
                self.fail("unexpected upload")

if __name__ == "__main__":
    unittest.main()
