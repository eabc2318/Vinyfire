import asyncio
from ..search_engine.fetchers import *
from pytubefix import YouTube
from spotapi import SyncCatalogue


class Download:
    def __init__(self, object, path):
        self.downloadingObject = object
        self.progress = 0
        self.path = path

class DownloadAblum(Download):
    def __init__(self, album, path):
        super().__init__(album, path)
        
        with SyncCatalogue() as spotify:
            self.songs = [spotify.get_track(i.uri) for i in next(spotify.get_album_tracks(album.uri))]
    
    async def downloadSingleTrack(self, track):
        return await YouTube(fetchYoutubeVideos(track.name, track.artist)[0].watch_url, on_progress_callback=self.progress).streams.get_audio_only().download(self.path)

    async def download(self):
        failedList = [asyncio.create_task(self.downloadSingleTrack(song)) for song in self.songs]
        await asyncio.gather(failedList)
        return None in failedList

    def progress(self,chunk, file_handler, bytes_remaining):
        self.progress = bytes_remaining

class DownloadTrack(Download):
    def __init__(self, track, path):
        super().__init__(track, path)

    async def download(self):
        return await YouTube(fetchYoutubeVideos(self.track.name, self.track.artist)[0].watch_url, on_progress_callback=self.progress).streams.get_audio_only().download(self.path) != None

    def progress(self,chunk, file_handler, bytes_remaining):
        self.progress = bytes_remaining