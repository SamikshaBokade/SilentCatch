from __future__ import annotations

import io
import stat
from pathlib import Path, PurePosixPath
from typing import Protocol
from zipfile import ZipFile


MAX_ZIP_UPLOAD_SIZE = 10 * 1024 * 1024
MAX_EXTRACTED_SIZE = 50 * 1024 * 1024
MAX_ZIP_FILES = 1000


class UploadedFile(Protocol):
    def getvalue(self) -> bytes: ...


def extract_zip(uploaded_file: UploadedFile, destination: Path) -> None:
    archive_bytes = uploaded_file.getvalue()
    if len(archive_bytes) > MAX_ZIP_UPLOAD_SIZE:
        raise ValueError("The ZIP upload exceeds the 10 MB size limit.")

    root = destination.resolve()
    with ZipFile(io.BytesIO(archive_bytes)) as archive:
        members = archive.infolist()
        if len(members) > MAX_ZIP_FILES:
            raise ValueError("The ZIP contains too many files.")

        total_size = sum(
            member.file_size for member in members if not member.is_dir()
        )
        if total_size > MAX_EXTRACTED_SIZE:
            raise ValueError("The extracted ZIP exceeds the 50 MB size limit.")

        extracted_size = 0
        for member in members:
            relative = PurePosixPath(member.filename.replace("\\", "/"))
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("The ZIP contains an unsafe file path.")

            target = (destination / Path(*relative.parts)).resolve()
            try:
                target.relative_to(root)
            except ValueError as error:
                raise ValueError("The ZIP contains an unsafe file path.") from error

            mode = member.external_attr >> 16
            if stat.S_ISLNK(mode):
                raise ValueError("The ZIP contains a symbolic link.")

            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue

            contents = archive.read(member)
            extracted_size += len(contents)
            if extracted_size > MAX_EXTRACTED_SIZE:
                raise ValueError("The extracted ZIP exceeds the 50 MB size limit.")

            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(contents)
