import os

def _get_allowed_dirs() -> list[str]:
    """
    Builds the allowed-directories list by checking both the classic
    Windows path and the OneDrive-redirected path for each folder,
    including whichever ones actually exist. Handles machines where
    Documents/Desktop are redirected into OneDrive and machines where
    they aren't, without hardcoding an assumption either way.
    """
    home = os.path.expanduser("~")
    onedrive = os.path.join(home, "OneDrive")

    candidates = [
        os.path.join(home, "Documents"),
        os.path.join(home, "Downloads"),
        os.path.join(home, "Desktop"),
        os.path.join(onedrive, "Documents"),
        os.path.join(onedrive, "Downloads"),
        os.path.join(onedrive, "Desktop"),
    ]

    existing = [d for d in candidates if os.path.exists(d)]

    if not existing:
        raise RuntimeError(
            "No valid Documents/Downloads/Desktop directories found. "
            "Check ALLOWED_DIRS configuration."
        )

    return existing


ALLOWED_DIRS = _get_allowed_dirs()


def is_path_allowed(path: str) -> bool:
    """
    Resolves the path fully (following .. and symlinks) and checks it
    falls inside one of the allowed directories. Uses a proper path-
    boundary check (via os.path.commonpath) rather than raw string
    prefix matching, so 'Documents2' can't falsely pass a check meant
    for 'Documents'.
    """
    resolved = os.path.realpath(path)

    for allowed_dir in ALLOWED_DIRS:
        allowed_resolved = os.path.realpath(allowed_dir)
        try:
            if os.path.commonpath([resolved, allowed_resolved]) == allowed_resolved:
                return True
        except ValueError:
            # raised if paths are on different drives (e.g. C:\ vs D:\) — not allowed
            continue

    return False