"""Errors the CLI turns into exit code 2 with a one-line message."""


class InputError(Exception):
    """Bad input the user can fix: a missing file, invalid XML, a missing setting."""
