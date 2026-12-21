"""Download Spotify tracks and albums through YouTube.

The downloader classes resolve Spotify tracks to YouTube videos, download the
audio, and apply the corresponding cover artwork.
"""

import threading
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

from PIL import Image
from mutagen.mp4 import MP4, MP4Cover
from search_engine.fetchers import *
from spotapi import SyncCatalogue
from yt_dlp import YoutubeDL
from yt_dlp.utils import sanitize_filename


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
        return videos[0]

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
        try:
            sanitizedName = sanitize_filename(self.downloadingObject.name)
            with YoutubeDL(
                {
                    "outtmpl": f"{self.path}/{sanitizedName}/%(title)s.%(ext)s",
                    "format": "m4a/bestaudio/best",
                    "quiet": True,
                    "no_warnings": True,
                    "noprogress": True,
                    "progress_hooks": [self.progressHandler],
                }
            ) as YouTube:
                YouTube.download(songUrl)
            self.applyCover(songCover)
        except:
            self.failed.append(
                ("a song failed to download", "a song failed to download")
            )

    def applyCover(self, covertArtLink):
        """Apply the supplied cover image to downloaded MP4 audio files."""
        coverArtImage = Image.open(urlopen(covertArtLink.url))
        coverArtJpeg = self.coverArtToJpeg(coverArtImage)
        sanitizedName = sanitize_filename(self.downloadingObject.name)
        files = [
            f
            for f in Path(f"{self.path}/{sanitizedName}/").iterdir()
            if f.is_file()
        ]
        for file in files:
            try:
                music = MP4(str(file))
                music["covr"] = [
                    MP4Cover(coverArtJpeg, imageformat=MP4Cover.FORMAT_JPEG)
                ]
                music.save()
            except:
                pass

    def coverArtToJpeg(self, covertArt):
        """Convert a cover image to JPEG bytes."""
        buffer = BytesIO()
        covertArt.save(buffer, format="JPEG")
        return buffer.getvalue()


class AblumDownloader(Downloader):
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
        """Start a download thread for each resolved album track."""
        covertArtLink = fetchCoverArtLinkFromAlbum(self.downloadingObject)
        for song in self.songs:
            threading.Thread(
                target=self.safeDownload,
                args=(song, covertArtLink),
            ).start()

    def albumToYoutubeSongUrl(self, songIndex):
        """Replace an album track with its matching YouTube URL."""
        with SyncCatalogue() as spotify:
            track = spotify.get_track(self.songs[songIndex].uri)
            artist = track.first_artist.items[0].profile.name
            videos = fetchYoutubeVideos(track.name, artist)
            if len(videos) > 0:
                self.songs[songIndex] = self.selectVideo(videos).watch_url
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
            url = self.selectVideo(videos).watch_url
            threading.Thread(
                target=self.safeDownload,
                args=(url, covertArtLink),
            ).start()
        else:
            self.failed.append(
                (self.downloadingObject.name, self.downloadingObject.artists)
            )
