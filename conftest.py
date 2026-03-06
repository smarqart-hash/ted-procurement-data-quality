"""pytest Konfiguration — verhindert Collection von scripts/ als Test-Dateien."""

collect_ignore_glob = ["scripts/**/*.py"]


def pytest_collect_file(parent, file_path):
    """Verhindert Collection von Dateien ausserhalb des tests/-Ordners."""
    if "scripts" in file_path.parts:
        return None
