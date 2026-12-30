import io
import tarfile
import tempfile
import zipfile
from pathlib import Path

NAMES = ["january.csv", "../march.csv", "february.csv"]


def show(title, folder):
    print(title, sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file()))


with tempfile.TemporaryDirectory(prefix=".scratch-", dir=Path.cwd()) as scratch:
    tar_file, zip_file = Path(scratch, "old.tar"), Path(scratch, "old.zip")
    with tarfile.open(tar_file, "w") as tar, zipfile.ZipFile(zip_file, "w") as archive:
        for name in NAMES:
            tar.addfile(tarfile.TarInfo(name), io.BytesIO())
            archive.writestr(name, "")

    inbox = Path(scratch, "tar-inbox")
    try:
        with tarfile.open(tar_file) as tar:
            tar.extractall(inbox)
    except tarfile.FilterError as error:
        print("tar:", type(error).__name__)
    show("tar left behind:", inbox)

    inbox = Path(scratch, "zip-inbox")
    with zipfile.ZipFile(zip_file) as archive:
        archive.extractall(inbox)
    show("zip left behind:", inbox)

    big = Path(scratch, "big.zip")
    with zipfile.ZipFile(big, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("counts.csv", bytes(50_000_000))
    with zipfile.ZipFile(big) as archive:
        unpacked = sum(entry.file_size for entry in archive.infolist())
    print(f"one byte in the big zip becomes {unpacked // big.stat().st_size} bytes")
