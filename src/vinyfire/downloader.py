import threading
from io import BytesIO
from PIL import Image
from urllib.request import urlopen
from pathlib import Path
from mutagen.mp4 import MP4, MP4Cover
from search_engine.fetchers import *
from yt_dlp import YoutubeDL
from yt_dlp.utils import sanitize_filename
from spotapi import SyncCatalogue


class Downloader:
    def __init__(self, object, path):
        self.downloadingObject = object
        self.progress = {}
        self.path = path
        self.failed = []

    def selectVideo(self, videos):
        return videos[0]
    
    def progressHandler(self,d):
        self.progress[d.get("filename")] = d.get("_percent", "?")

    def getProgress(self):
        counter = 0
        value = 0
        for val in list(self.progress.values()):
            counter += 1
            value += val
        return value/counter if counter > 0 else 0
    
    def safeDownload(self, songUrl, songCover):
        try:
            sanitizedName = sanitize_filename(self.downloadingObject.name)
            with YoutubeDL({'outtmpl':f'{self.path}/{sanitizedName}/%(title)s.%(ext)s', 'format':'m4a/bestaudio/best', "quiet": True, "no_warnings": True, "noprogress": True, 'progress_hooks':[self.progressHandler]}) as YouTube:
                YouTube.download(songUrl)
            self.applyCover(songCover)
        except:
            self.failed.append(("a song failed to download", "a song failed to download"))
    
    def applyCover(self, covertArtLink):
        coverArtImage = Image.open(urlopen(covertArtLink.url))
        coverArtJpeg = self.coverArtToJpeg(coverArtImage)
        sanitizedName = sanitize_filename(self.downloadingObject.name)
        files = [f for f in Path(f'{self.path}/{sanitizedName}/').iterdir() if f.is_file()]
        for file in files:
            try:
                music = MP4(str(file))
                music['covr'] = [MP4Cover(coverArtJpeg, imageformat=MP4Cover.FORMAT_JPEG)]
                music.save()
            except:
                pass

    def coverArtToJpeg(self, covertArt):
        buffer = BytesIO()
        covertArt.save(buffer, format='JPEG')
        return buffer.getvalue() 



class AblumDownloader(Downloader):
    def __init__(self, album, path):
        super().__init__(album, path)
        
        with SyncCatalogue() as spotify:
            self.songs = next(spotify.get_album_tracks(self.downloadingObject.uri))
            pool = []
            for i in range(len(self.songs)):
                pool.append(threading.Thread(target=self.albumToYoutubeSongUrl, args=(i,)))
            for thread in pool:
                thread.start()
            for thread in pool:
                thread.join()
            self.songs = list(filter(None, self.songs))

    def download(self):
            covertArtLink = fetchCoverArtLinkFromAlbum(self.downloadingObject)
            for song in self.songs:
                threading.Thread(target=self.safeDownload, args=(song,covertArtLink)).start()
    
    def albumToYoutubeSongUrl(self, songIndex):
        with SyncCatalogue() as spotify:
            track = spotify.get_track(self.songs[songIndex].uri)
            artist = track.first_artist.items[0].profile.name
            videos = fetchYoutubeVideos(track.name,artist)
            if len(videos)>0:
                self.songs[songIndex] = self.selectVideo(videos).watch_url
            else:
                self.songs[songIndex] = None
                self.failed.append((track.name, artist))



class TrackDownloader(Downloader):
    def __init__(self, track, path):
        super().__init__(track, path)

    def download(self):
        videos = fetchYoutubeVideos(self.downloadingObject.name, self.downloadingObject.artists)
        covertArtLink = fetchCoverArtLinkFromTrack(self.downloadingObject)
        if len(videos) > 0:
            url = self.selectVideo(videos).watch_url
            threading.Thread(target=self.safeDownload, args=(url,covertArtLink)).start()
        else:
            self.failed.append((self.downloadingObject.name, self.downloadingObject.artists))

