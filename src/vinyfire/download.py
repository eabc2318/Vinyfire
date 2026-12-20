import threading
import mutagen
from search_engine.fetchers import *
from yt_dlp import YoutubeDL
from spotapi import SyncCatalogue


class Download:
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
    
    def safeDownload(self, songUrl):
        try:
            with YoutubeDL({'outtmpl':f'{self.path}/{self.downloadingObject.name}/%(title)s.%(ext)s', 'format':'m4a/bestaudio/best', "quiet": True, "no_warnings": True, "noprogress": True, 'progress_hooks':[self.progressHandler]}) as YouTube:
                YouTube.download(songUrl)
        except:
            self.failed.append(("a song failed to download", "a song failed to download"))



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
            for song in self.songs:
                threading.Thread(target=self.safeDownload, args=(song,)).start()
    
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

    def applyCover(self):
        covertArt = fetchCoverArtLinkFromAlbum(self.downloadingObject)



class TrackDownloader(Download):
    def __init__(self, track, path):
        super().__init__(track, path)

    def download(self):
        videos = fetchYoutubeVideos(self.downloadingObject.name, self.downloadingObject.artists)
        if len(videos) > 0:
            url = self.selectVideo(videos).watch_url
            threading.Thread(target=self.safeDownload, args=(url,)).start()
        else:
            self.failed.append((self.downloadingObject.name, self.downloadingObject.artists))
    
    def applyCover(self):
        covertArt = fetchCoverArtLinkFromTrack(self.downloadingObject)

"""if __name__ == '__main__':
    m = fetchSpotifyMusicsInfo("when you dream", "Don Luxe")[0]
    #m = fetchSpotifyAlbumsInfo("GTA VI", "")[0]
    a = TrackDownloader(m, ".")
    #a = AblumDownloader(m, "C:/Users/User/Documents/vinyfire/album")
    a.download()
    while True:
        print(a.getProgress())"""

