from pytubefix import Search
from pytubefix.contrib.search import Filter
from spotapi import SyncCatalogue

def fetchYoutubeVideos(title:str, artist:str):
    return Search(f"{artist} - {title}").videos

def fetchSpotifyInfo(title:str, artist:str, type:str="track", limit:int=100):
    with SyncCatalogue() as spotify:
        return spotify.search(f"{title} {artist}", types=type, limit=limit)
    
def fetchSpotifyMusicsInfo(title:str, artist:str, limit:int=100):
    return fetchSpotifyInfo(title, artist, "track").tracks

def fetchSpotifyAlbumsInfo(title:str, artist:str, limit:int=100):
    return fetchSpotifyInfo(title, artist, "album").albums

def fetchCoverArtLink(album):
    return album.cover_art.sources[-1]

def fetchCoverArtLinkFromTrack(track):
    with SyncCatalogue() as spotify:
        album = spotify.get_track("https://open.spotify.com/track/"+track.id).album_of_track
        return fetchCoverArtLink(album)

def fetchCoverArtLinkFromAlbum(album):
    return fetchCoverArtLink(album)