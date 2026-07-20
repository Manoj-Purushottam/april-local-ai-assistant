from typing import Callable

ConfirmFn = Callable[[str], bool]


def cli_confirm(prompt: str) -> bool:
    """Text/CLI confirmation. This is the ONLY place input() is called
    in the whole tool layer — swap this one function for voice later."""
    response = input(f"{prompt} [y/N]: ").strip().lower()
    return response in ("y", "yes")


def auto_confirm(prompt: str) -> bool:
    """Always confirms — useful for tests and non-interactive runs.
    Never use as a default in real usage."""
    return True