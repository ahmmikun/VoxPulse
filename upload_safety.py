"""Per-request scratch files; never trust uploaded filenames."""
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import contextmanager

@contextmanager
def private_upload(file):
    with TemporaryDirectory(prefix="voxpulse-") as scratch:
        suffix = Path(file.filename or "").suffix.lower()
        if suffix not in {".mp3", ".wav", ".aiff", ".aif", ".m4a", ".ogg", ".flac"}:
            raise ValueError("Unsupported audio file")
        path = Path(scratch) / ("input" + suffix)
        file.save(str(path))
        yield path, Path(scratch)
