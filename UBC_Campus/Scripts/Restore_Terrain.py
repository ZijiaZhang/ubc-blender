"""Rebuild the original elevation TIFFs from byte-exact parts using Python 3.11+."""
import hashlib
import os
from pathlib import Path
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1] / 'References' / 'Terrain'


def sha256(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def restore(path):
    path = Path(path)
    manifest = path.with_name(path.name + '.sha256')
    expected, filename = manifest.read_text(encoding='ascii').strip().split(maxsplit=1)
    if filename != path.name:
        raise ValueError(f'Mismatched filename in {manifest}')
    if path.exists():
        if sha256(path) != expected:
            raise FileExistsError(f'Local raster differs from the archived source. Move it aside first. {path}')
        return path
    parts = sorted(path.parent.glob(path.name + '.part[0-9]'))
    if not parts:
        raise FileNotFoundError(f'No source parts for {filename}')
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
        try:
            for part in parts:
                with part.open('rb') as src:
                    shutil.copyfileobj(src, out, 1024 * 1024)
            out.close()
            if sha256(tmp) != expected:
                raise ValueError(f'Incomplete or corrupt terrain parts for {filename}')
            if path.exists():
                raise FileExistsError(path)
            os.replace(tmp, path)
        finally:
            out.close()
            tmp.unlink(missing_ok=True)
    return path


if __name__ == '__main__':
    for kind in ('dtm', 'dsm'):
        print(restore(ROOT / f'2_3-mosaic-1m-{kind}-crop.tif'))

