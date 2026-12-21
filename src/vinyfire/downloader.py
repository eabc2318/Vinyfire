"""Download Spotify tracks and albums through YouTube.

The downloader classes resolve Spotify tracks to YouTube videos, download the
audio, and apply the corresponding cover artwork.
"""

import shutil
import threading
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

from mutagen.mp4 import MP4, MP4Cover
from PIL import Image
from spotapi import SyncCatalogue
from yt_dlp import YoutubeDL
from yt_dlp.utils import sanitize_filename

from vinyfire.search_engine.fetchers import (
    fetchCoverArtLinkFromAlbum,
    fetchCoverArtLinkFromTrack,
    fetchYoutubeVideos,
)
from vinyfire.search_engine.filters import SearchFilter


def _detect_js_runtimes() -> dict[str, dict[str, str]]:
    """Detect an available JavaScript runtime (Node or Deno) for yt-dlp."""
    node_path = shutil.which("node")
    if not node_path:
        try:
            import nodejs_wheel

            node_path = str(nodejs_wheel.executable_path("node"))
        except Exception:
            node_path = None
    if node_path:
        return {"node": {"path": node_path}}

    deno_path = shutil.which("deno")
    if deno_path:
        return {"deno": {"path": deno_path}}
    return {}


class Downloader:
    """Provide shared download, progress, and cover-art functionality."""

    def __init__(self, object, path):
        """Initialize a downloader for an object and an output directory."""
        self.downloadingObject = object
        self.progress = {}
        self.path = path
        self.failed = []

    def selectVideo(self, videos):
        """Select the video to download from the search results."""

        def titleFilter(elementsList):
            return SearchFilter(
                lambda p: self.downloadingObject.name in p["title"],
                elementsList,
            )

        filtered = titleFilter(videos)
        return filtered[0] if len(filtered) > 0 else videos[0]

    def progressHandler(self, d):
        """Update the recorded progress for a downloaded file."""
        self.progress[d.get("filename")] = d.get("_percent", "?")

    def getProgress(self):
        """Return the average download progress, or zero when idle."""
        counter = 0
        value = 0
        for val in list(self.progress.values()):
            counter += 1
            value += val
        return value / counter if counter > 0 else 0

    def safeDownload(self, songUrl, songCover):
        """Download a song and apply its cover art; record failures."""
        sanitizedName = sanitize_filename(self.downloadingObject.name)
        ydl_opts = {
            "outtmpl": f"{self.path}/{sanitizedName}/%(title)s.%(ext)s",
            "format": "m4a/bestaudio/best",
            "quiet": True,
            "no_warnings": True,
            "noprogress": True,
            "remote_components": ["ejs:github"],
            "progress_hooks": [self.progressHandler],
        }
        js_runtimes = _detect_js_runtimes()
        if js_runtimes:
            ydl_opts["js_runtimes"] = js_runtimes
        try:
            with YoutubeDL(ydl_opts) as YouTube:
                YouTube.download(songUrl)
            self.applyCover(songCover)
        except Exception as error:
            self.failed.append((self.downloadingObject.name, str(error)))

    def applyCover(self, covertArtLink):
        """Apply the supplied cover image to downloaded MP4 audio files."""
        coverArtImage = Image.open(urlopen(covertArtLink.url))
        coverArtJpeg = self.coverArtToJpeg(coverArtImage)
        sanitizedName = sanitize_filename(self.downloadingObject.name)
        files = [f for f in Path(f"{self.path}/{sanitizedName}/").iterdir() if f.is_file()]
        for file in files:
            try:
                music = MP4(str(file))
                music["covr"] = [MP4Cover(coverArtJpeg, imageformat=MP4Cover.FORMAT_JPEG)]
                music.save()
            except Exception:
                pass

    def coverArtToJpeg(self, covertArt):
        """Convert a cover image to JPEG bytes."""
        buffer = BytesIO()
        covertArt.save(buffer, format="JPEG")
        return buffer.getvalue()


class AlbumDownloader(Downloader):
    """Resolve and download all tracks belonging to a Spotify album."""

    def __init__(self, album, path):
        """Initialize the album downloader and resolve its YouTube tracks."""
        super().__init__(album, path)

        with SyncCatalogue() as spotify:
            self.songs = next(spotify.get_album_tracks(self.downloadingObject.uri))
            pool = []
            for i in range(len(self.songs)):
                pool.append(
                    threading.Thread(
                        target=self.albumToYoutubeSongUrl,
                        args=(i,),
                    )
                )
            for thread in pool:
                thread.start()
            for thread in pool:
                thread.join()
            self.songs = list(filter(None, self.songs))

    def download(self):
        """Start a download thread."""
        threading.Thread(
            target=self.downloadAlbum,
            args=(),
        ).start()

    def downloadAlbum(self):
        """Start a download for each resolved album track."""
        coverArtLink = fetchCoverArtLinkFromAlbum(self.downloadingObject)
        for song in self.songs:
            self.safeDownload(song, coverArtLink)

    def albumToYoutubeSongUrl(self, songIndex):
        """Replace an album track with its matching YouTube URL."""
        with SyncCatalogue() as spotify:
            track = spotify.get_track(self.songs[songIndex].uri)
            artist = track.first_artist.items[0].profile.name
            videos = fetchYoutubeVideos(track.name, artist)
            if len(videos) > 0:
                videoId = self.selectVideo(videos)["videoId"]
                self.songs[songIndex] = f"https://music.youtube.com/watch?v={videoId}"
            else:
                self.songs[songIndex] = None
                self.failed.append((track.name, artist))


class TrackDownloader(Downloader):
    """Resolve and download a single Spotify track."""

    def __init__(self, track, path):
        """Initialize the downloader for one track."""
        super().__init__(track, path)

    def download(self):
        """Find a YouTube match and start downloading the track."""
        videos = fetchYoutubeVideos(
            self.downloadingObject.name,
            self.downloadingObject.artists,
        )
        covertArtLink = fetchCoverArtLinkFromTrack(self.downloadingObject)
        if len(videos) > 0:
            videoId = self.selectVideo(videos)["videoId"]
            url = f"https://music.youtube.com/watch?v={videoId}"
            threading.Thread(
                target=self.safeDownload,
                args=(url, covertArtLink),
            ).start()
        else:
            self.failed.append((self.downloadingObject.name, self.downloadingObject.artists))
