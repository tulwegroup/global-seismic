"""Gate-A approved-host downloader.

This is the only runtime module allowed to import httpx.
"""

from __future__ import annotations

import hashlib
import ipaddress
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse

from mvp01.gatea.approval import validate_gatea_approval
from mvp01.gatea.models import GateAApproval, GateAError
from mvp01.gatea.paths import ensure_gatea_layout, gatea_root_from_env
from mvp01.governance.models import Operation
from mvp01.governance.permissions import check_permission
from mvp01.provenance.ledger import append_event


def validate_download_url(url: str, approval: GateAApproval, *, redirect: bool = False) -> None:
    """Validate a URL against Gate-A network policy."""

    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise GateAError("Only HTTPS downloads are approved.")
    if parsed.username or parsed.password:
        raise GateAError("Embedded credentials are prohibited.")
    if parsed.port not in {None, 443}:
        raise GateAError("Unapproved port in URL.")
    host = parsed.hostname
    if host is None:
        raise GateAError("URL host is missing.")
    if host in {"localhost", "127.0.0.1", "::1"}:
        raise GateAError("Localhost downloads are prohibited.")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None
    if ip and (ip.is_private or ip.is_loopback or ip.is_link_local):
        raise GateAError("Private or local IP downloads are prohibited.")
    approved_hosts = (
        approval.dataset.approved_redirect_hosts if redirect else approval.dataset.approved_hosts
    )
    if host not in approved_hosts:
        raise GateAError(f"Unapproved download host: {host}")


def _fsync_file(path: Path) -> None:
    with path.open("rb+") as handle:
        handle.flush()
        os.fsync(handle.fileno())


def download_approved_source(*, allow_redirects: bool = False) -> Path:
    """Download the exact approved source archive after all Gate-A checks pass."""

    check_permission(Operation.DOWNLOAD_F3, caller="gatea.download")
    import httpx

    root = gatea_root_from_env()
    paths = ensure_gatea_layout(root)
    approval = validate_gatea_approval(root=root, operation=Operation.DOWNLOAD_F3)
    url = str(approval.dataset.approved_download_url)
    validate_gatea_approval(
        root=root,
        operation=Operation.DOWNLOAD_F3,
        dataset_id=approval.dataset.dataset_id,
        url=url,
    )
    validate_download_url(url, approval)
    target = paths["source_immutable"] / Path(urlparse(url).path).name
    if not target.name:
        raise GateAError("Approved download URL must include a filename.")
    partial = paths["temporary"] / f"{target.name}.partial"
    digest = hashlib.sha256()
    bytes_received = 0
    started = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    headers: dict[str, str] = {}
    redirect_chain: list[str] = []
    try:
        with httpx.Client(follow_redirects=False, verify=True, timeout=30.0) as client:
            current_url = url
            for redirect_count in range(4):
                response = client.get(current_url)
                if response.status_code in {301, 302, 303, 307, 308}:
                    if not allow_redirects:
                        raise GateAError("Redirect rejected by default.")
                    if redirect_count == 3:
                        raise GateAError("More than three redirects rejected.")
                    location = response.headers.get("location")
                    if location is None:
                        raise GateAError("Redirect missing Location header.")
                    validate_download_url(location, approval, redirect=True)
                    redirect_chain.append(location)
                    current_url = location
                    continue
                if response.status_code in {401, 403}:
                    raise GateAError("UNAPPROVED_AUTHENTICATION_REQUIRED")
                response.raise_for_status()
                headers = dict(response.headers)
                with partial.open("wb") as handle:
                    for chunk in response.iter_bytes(chunk_size=1024 * 1024):
                        if not chunk:
                            continue
                        bytes_received += len(chunk)
                        if bytes_received > approval.dataset.expected_size_bytes.maximum:
                            raise GateAError("Approved maximum download size exceeded.")
                        digest.update(chunk)
                        handle.write(chunk)
                break
            else:
                raise GateAError("Redirect chain did not resolve.")
        if bytes_received < approval.dataset.expected_size_bytes.minimum:
            raise GateAError("Downloaded file is smaller than approved minimum size.")
        _fsync_file(partial)
        partial.replace(target)
        target.chmod(0o444)
    except Exception:
        if partial.exists():
            partial.unlink()
        raise
    ended = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    record = {
        "url": url,
        "final_url": current_url,
        "redirect_chain": redirect_chain,
        "started_at": started,
        "ended_at": ended,
        "bytes_received": bytes_received,
        "sha256": digest.hexdigest(),
        "response_headers": headers,
    }
    record_path = paths["evidence"] / "download_record.json"
    record_path.write_text(json.dumps(record, indent=2, sort_keys=True), encoding="utf-8")
    append_event(
        operation="gatea.download",
        input_artifact_ids=[],
        output_artifact_ids=[target.name],
        config_paths=[root / "approval" / "gate_a_approval.yaml"],
        artifact_checksums={target.name: digest.hexdigest()},
        details={"record": str(record_path)},
    )
    return target
