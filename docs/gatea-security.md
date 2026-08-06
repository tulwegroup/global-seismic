# Gate-A Security

Gate-A download security requires HTTPS, exact approved URLs, approved hosts,
no embedded credentials, no localhost/private IPs, approved redirects only, TLS
verification and atomic streaming writes.

Archive security rejects traversal, absolute paths, links, device files, FIFOs,
duplicate paths, case collisions and configured size/depth/count violations.

All extracted files remain quarantined until a complete custodian classification
is supplied. Clean candidates contain only approved reference and required
geometry files and remain Gate-B controlled.
