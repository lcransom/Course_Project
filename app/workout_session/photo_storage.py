import os
import secrets
from pathlib import Path


class PhotoUploadError(Exception):
    """Raised when an uploaded progress photo is unsupported or invalid."""


class ProgressPhotoStorage:
    _signatures = {
        ".jpg": lambda header: header.startswith(b"\xff\xd8\xff"),
        ".jpeg": lambda header: header.startswith(b"\xff\xd8\xff"),
        ".png": lambda header: header.startswith(b"\x89PNG\r\n\x1a\n"),
        ".webp": lambda header: (
            len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WEBP"
        ),
    }

    @classmethod
    def save(cls, uploaded_file, folder):
        if uploaded_file is None or not uploaded_file.filename:
            raise PhotoUploadError("Choose a progress photo to upload.")

        extension = Path(uploaded_file.filename).suffix.lower()
        signature_check = cls._signatures.get(extension)
        if signature_check is None:
            raise PhotoUploadError("Use a JPG, PNG, or WebP image.")

        header = uploaded_file.stream.read(12)
        uploaded_file.stream.seek(0)
        if not signature_check(header):
            raise PhotoUploadError("The selected file is not a valid supported image.")

        os.makedirs(folder, exist_ok=True)
        safe_filename = f"{secrets.token_hex(16)}{extension}"
        uploaded_file.save(os.path.join(folder, safe_filename))
        return safe_filename

    @staticmethod
    def delete(filename, folder):
        if not filename or Path(filename).name != filename:
            return
        path = Path(folder, filename)
        if path.is_file():
            path.unlink()
