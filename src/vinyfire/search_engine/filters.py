"""Filters the results of the fetch depending on what to keep."""


def SearchFilter(predicate, elementsList):
    """SearchFilter.

    Returns a list of element based on a condition.

    Args:
        predicate: function that returns true when the element should be
        kept and false when it should be discarded.
        elementsList: a list of element.
    """
    return list(filter(None, [el if predicate(el) else None for el in elementsList]))


def StrictTitleFilter(title: str, elementsList):
    """StrictTitleFilter.

    Returns a list of songs for which the name is exaclty the title specified.

    Args:
        title: title you want to keep.
        elementsList: a list of element.
    """
    return SearchFilter(lambda p: p.name == title, elementsList)


def TitleContainsFilter(string, elementsList):
    """TitleContainsFilter.

    Returns a list of songs for which the title contains the string specified.

    Args:
        string: string in the titles you want to keep.
        elementsList: a list of element.
    """
    return SearchFilter(lambda p: string in p.name, elementsList)


def StrictArtistsFilter(artists: str, elementsList):
    """StrictArtistsFilter.

    Returns a list of songs for which the artist name is exaclty the name specified.

    Args:
        artists: artists you want to keep.
        elementsList: a list of element.
    """
    return SearchFilter(lambda p: p.artists.items[0].profile.name == artists, elementsList)


def ArtistsContainsFilter(artist: str, elementsList):
    """ArtistsContainsFilter.

    Returns a list of songs for which the artist name contains the string specified.

    Args:
        artist: artist in the artist name you want to keep.
        elementsList: a list of element.
    """
    return SearchFilter(lambda p: artist in p.artists.items[0].profile.name, elementsList)
