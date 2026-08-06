"""Safe archive extraction into quarantine."""

from __future__ import annotations

import shutil
import stat
import tarfile
import zipfile
from pathlib import Path, PurePosixPath

from mvp01.gatea.models import ArchiveLimits, GateAError


def supported_archive(path: Path) -> bool:
    """Return whether an archive extension is supported."""

    name = path.name.lower()
    return name.endswith((".tar", ".tar.gz", ".tgz", ".zip"))


def _safe_name(name: str, seen: set[str], seen_lower: set[str], limits: ArchiveLimits) -> str:
    pure = PurePosixPath(name)
    if pure.is_absolute() or ".." in pure.parts:
        raise GateAError("Unsafe archive path traversal rejected.")
    normalized = pure.as_posix()
    if normalized in seen:
        raise GateAError("Duplicate archive path rejected.")
    if normalized.lower() in seen_lower:
        raise GateAError("Case-collision archive path rejected.")
    if len(pure.parts) > limits.max_depth:
        raise GateAError("Archive depth limit exceeded.")
    seen.add(normalized)
    seen_lower.add(normalized.lower())
    return normalized


def extract_archive_to_quarantine(
    archive_path: Path, quarantine_root: Path, limits: ArchiveLimits
) -> Path:
    """Extract a supported archive safely into quarantine."""

    if not supported_archive(archive_path):
        raise GateAError("Unsupported archive format.")
    destination = quarantine_root / archive_path.stem.replace(".tar", "")
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    seen: set[str] = set()
    seen_lower: set[str] = set()
    total = 0
    count = 0
    if zipfile.is_zipfile(archive_path):
        with zipfile.ZipFile(archive_path) as archive:
            for info in archive.infolist():
                normalized = _safe_name(info.filename, seen, seen_lower, limits)
                if info.is_dir():
                    continue
                count += 1
                total += info.file_size
                if count > limits.max_file_count or info.file_size > limits.max_file_size:
                    raise GateAError("Archive file limit exceeded.")
                if total > limits.max_extracted_bytes:
                    raise GateAError("Archive extracted-size limit exceeded.")
                target = (destination / normalized).resolve()
                if destination.resolve() not in target.parents:
                    raise GateAError("Archive path escapes quarantine.")
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(info) as source, target.open("wb") as out:
                    shutil.copyfileobj(source, out)
    else:
        with tarfile.open(archive_path) as archive:
            for member in archive.getmembers():
                normalized = _safe_name(member.name, seen, seen_lower, limits)
                if member.isdir():
                    continue
                if member.issym() or member.islnk() or member.isdev() or member.isfifo():
                    raise GateAError("Unsafe archive member type rejected.")
                if member.mode & stat.S_ISUID:
                    raise GateAError("Setuid archive member rejected.")
                count += 1
                total += member.size
                if count > limits.max_file_count or member.size > limits.max_file_size:
                    raise GateAError("Archive file limit exceeded.")
                if total > limits.max_extracted_bytes:
                    raise GateAError("Archive extracted-size limit exceeded.")
                target = (destination / normalized).resolve()
                if destination.resolve() not in target.parents:
                    raise GateAError("Archive path escapes quarantine.")
                target.parent.mkdir(parents=True, exist_ok=True)
                extracted = archive.extractfile(member)
                if extracted is None:
                    raise GateAError("Archive member cannot be read.")
                with extracted as source, target.open("wb") as out:
                    shutil.copyfileobj(source, out)
    return destination
