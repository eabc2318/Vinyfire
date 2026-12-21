"""Fetch only data to get video and music info."""

from ytmusicapi import YTMusic
from spotapi import SyncCatalogue


def fetchYoutubeVideos(title: str, artist: str):
    """FetchYoutubeVideos.

    Returns a list of the results of the youtube music search.
    Each elements has a videoId that contains the id to the youtube music.

    Args:
        title: String containing the title of the video to search for.
        artist: String containing the artist(s) name(s) to search for.
    """
    return YTMusic().search(f"{artist} - {title}", filter="songs")


def fetchSpotifyInfo(title: str, artist: str, type: str = "track", limit: int = 100):
    """FetchSpotifyInfo.

    Returns an object containing a list of result (maximum 100 results) of
    type 'type' based on the title and artist provided.

    Args:
        title: String containing the title of the video to search for.
        artist: String containing the artist(s) name(s) to search for.
        type: track or album depending on what your searching for.
        limit: number of result you want.
    """
    with SyncCatalogue() as spotify:
        return spotify.search(f"{title} {artist}", types=type, limit=limit)


def fetchSpotifyMusicsInfo(title: str, artist: str, limit: int = 100):
    """FetchSpotifyMusicsInfo.

    Returns an object containing a list of songs (maximum 100 results)
    based on the title and artist provided.

    Args:
        title: String containing the title of the video to search for.
        artist: String containing the artist(s) name(s) to search for.
        limit: number of result you want.
    """
    return fetchSpotifyInfo(title, artist, "track").tracks


def fetchSpotifyAlbumsInfo(title: str, artist: str, limit: int = 100):
    """FetchSpotifyAlbumsInfo.

    Returns an object containing a list of albums (maximum 100 results)
    based on the title and artist provided.

    Args:
        title: String containing the title of the video to search for.
        artist: String containing the artist(s) name(s) to search for.
        limit: number of result you want.
    """
    return fetchSpotifyInfo(title, artist, "album").albums


def fetchCoverArtLink(album):
    """FetchCoverArtLink.

    Returns the link of the cover art of the album.

    Args:
        album: an album (same type as any element of the output of fetchSpotifyAlbumsInfo).
    """
    return album.cover_art.sources[-1]


def fetchCoverArtLinkFromTrack(track):
    """FetchCoverArtLinkFromTrack.

    Search for the album of the specified track then returns the link of the
    cover art of the album.

    Args:
        track: a track (same type as any element of the output of fetchSpotifyMusicsInfo).
    """
    with SyncCatalogue() as spotify:
        album = spotify.get_track("https://open.spotify.com/track/" + track.id).album_of_track
        return fetchCoverArtLink(album)


def fetchCoverArtLinkFromAlbum(album):
    """FetchCoverArtLinkFromAlbum.

    Returns the link of the cover art of the album.

    Args:
        album: an album (same type as any element of the output of fetchSpotifyAlbumsInfo).
    """
    return fetchCoverArtLink(album)
