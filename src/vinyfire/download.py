import threading
from search_engine.fetchers import *
from yt_dlp import YoutubeDL
from spotapi import SyncCatalogue


class Download:
    def __init__(self, object, path):
        self.downloadingObject = object
        self.progress = 0
        self.path = path
        self.failed = []


class AblumDownloader(Download):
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
        with YoutubeDL({'format':'m4a/bestaudio/best', 'progress_hooks':[self.progressHandler]}) as YouTube:
            for song in self.songs:
                try:
                    threading.Thread(target=YouTube.download, args=(song,)).start()
                except:
                    self.failed.append(("unknown song failed to download", "unknown song failed to download"))
            
    def progressHandler(self,d):
        self.progress = d.get("_percent_str", "?")
    
    def albumToYoutubeSongUrl(self, songIndex):
        with SyncCatalogue() as spotify:
            track = spotify.get_track(self.songs[songIndex].uri)
            artist = track.first_artist.items[0].profile.name
            videos = fetchYoutubeVideos(track.name,artist)
            if len(videos)>0:
                self.songs[songIndex] = videos[0].watch_url
            else:
                self.songs[songIndex] = None
                self.failed.append((track.name, artist))


class TrackDownloader(Download):
    def __init__(self, track, path):
        super().__init__(track, path)

    def download(self):
        with YoutubeDL({'format':'m4a/bestaudio/best', 'progress_hooks':[self.progressHandler]}) as YouTube:
            videos = fetchYoutubeVideos(self.downloadingObject.name, self.downloadingObject.artists)
            if len(videos) > 0:
                url = videos[0].watch_url
                threading.Thread(target=YouTube.download, args=(url,)).start()
            else:
                self.failed.append((self.downloadingObject.name, self.downloadingObject.artists))

    def progressHandler(self,d):
        self.progress = d.get("_percent_str", "?")


"""m = fetchSpotifyMusicsInfo("when you dream", "Don Luxe")[0]
m = fetchSpotifyAlbumsInfo("GTA VI", "")[0]
a = TrackDownloader(m, ".")
a = AblumDownloader(m, ".")
a.download()
for i in range(10):
    print(10)"""
