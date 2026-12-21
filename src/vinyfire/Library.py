"""Scan the configured download directory for local music files."""

from pathlib import Path

from .config import ConfigHandler

AUDIO_SUFFIXES = frozenset({".aac", ".flac", ".m4a", ".mp3", ".ogg", ".opus", ".wav"})


class Library:
    """Keep an in-memory list of paths to music in the download directory."""

    def __init__(self, config: ConfigHandler | None = None) -> None:
        """Create a library and load music from the configured directory.

        Args:
            config: Optional, equal None if nothing is placed.

        Raises:
            ValueError: If ``download_directory`` is missing or if it's not a path string.
            NotADirectoryError: If the configured path exists but is not a directory.
        """
        self.config = config if config is not None else ConfigHandler()
        
        download_directory = self.config.get("download_directory")

        if not isinstance(download_directory, str) or not download_directory.strip():
            raise ValueError("The 'download_directory' setting must be a non-empty path.")

        self.download_directory = Path(download_directory).expanduser()
        self.tracks = self._load()

    def _load(self) -> list[Path]:
        """Return supported audio files found under the download directory."""
        if not self.download_directory.exists():
            return []
        if not self.download_directory.is_dir():
            raise NotADirectoryError(self.download_directory)

        return sorted(
            (
                path
                for path in self.download_directory.rglob("*")
                if path.is_file() and path.suffix.lower() in AUDIO_SUFFIXES
            ),
            key=lambda path: str(path).casefold(),
        )