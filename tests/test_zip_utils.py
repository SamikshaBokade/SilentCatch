import io
from zipfile import ZipFile

import pytest

from silentcatch import zip_utils


class UploadedFile:
    def __init__(self, contents: bytes) -> None:
        self.contents = contents

    def getvalue(self) -> bytes:
        return self.contents


def make_zip(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, contents in files.items():
            archive.writestr(name, contents)
    return buffer.getvalue()


def test_extract_zip_rejects_oversized_upload(monkeypatch, tmp_path):
    monkeypatch.setattr(zip_utils, "MAX_ZIP_UPLOAD_SIZE", 10)

    with pytest.raises(ValueError, match="10 MB"):
        zip_utils.extract_zip(
            UploadedFile(make_zip({"app.py": b"print('x')"})), tmp_path
        )


def test_extract_zip_rejects_oversized_extraction(monkeypatch, tmp_path):
    monkeypatch.setattr(zip_utils, "MAX_EXTRACTED_SIZE", 10)

    with pytest.raises(ValueError, match="50 MB"):
        zip_utils.extract_zip(
            UploadedFile(make_zip({"app.py": b"12345678901"})), tmp_path
        )


def test_extract_zip_rejects_path_traversal(tmp_path):
    archive = make_zip({"../outside.py": b"print('x')"})

    with pytest.raises(ValueError, match="unsafe"):
        zip_utils.extract_zip(UploadedFile(archive), tmp_path)


def test_extract_zip_writes_project_files(tmp_path):
    archive = make_zip({"project/app.py": b"print('x')"})

    zip_utils.extract_zip(UploadedFile(archive), tmp_path)

    assert (tmp_path / "project" / "app.py").read_bytes() == b"print('x')"
