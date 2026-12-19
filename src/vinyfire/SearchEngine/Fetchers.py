import asyncio
from pytubefix import Search
from pytubefix.contrib.search import Filter
from spotapi import SyncCatalogue

def fetchYoutubeVideos(title:str, artist:str):
    return Search(f"{artist} - {title}").videos

#print(fetchYoutubeVideos("Flower in a Hurricane", ""))

def fetchSpotifyInfo(title:str, artist:str, type:str="track", limit:int=100):
    with SyncCatalogue() as spotify:
        return spotify.search(f"{title} {artist}", types=type, limit=limit)
    
def fetchSpotifyMusicsInfo(title:str, artist:str, limit:int=100):
    return fetchSpotifyInfo(title, artist, "track").tracks

#print(fetchSpotifyMusicsInfo("Flower in a Hurricane", ""))

def fetchSpotifyAlbumsInfo(title:str, artist:str, limit:int=100):
    return fetchSpotifyInfo(title, artist, "album").albums

#print(fetchSpotifyAlbumsInfo("Grand Theft Auto VI", ""))

def fetchCoverArtLink(album):
    return album.cover_art.sources[-1]

def fetchCoverArtLinkFromTrack(track):
    with SyncCatalogue() as spotify:
        album = spotify.get_track("https://open.spotify.com/track/"+track.id).album_of_track
        return fetchCoverArtLink(album)

#print(fetchCoverArtLinkFromTrack(print(fetchSpotifyMusicsInfo("Flower in a Hurricane", ""))[0]))

def fetchCoverArtLinkFromAlbum(album):
    return fetchCoverArtLink(album)

#print(fetchCoverArtLinkFromAlbum(fetchSpotifyAlbumsInfo("Grand Theft Auto VI", "")[0]))

"""result = fetchSpotifyMusicsInfo("Drowsy", "")
print(result[0])
print(fetchCoverArtLinkFromTrack(result[0]))
print(result[0].artists.items[0].profile.name)
print(fetchYoutubeVideos(result[0].name, result[0].artists.items[0].profile.name)[0].watch_url)"""