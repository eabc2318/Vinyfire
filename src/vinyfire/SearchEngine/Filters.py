def SearchFilter(predicate, elementsList):
    return list(filter(None, [el if predicate(el) else None for el in elementsList]))

def StrictTitleFilter(title:str, elementsList):
    return SearchFilter(lambda p:p.name==title, elementsList)

def TitleContainsFilter(string, elementsList):
    return SearchFilter(lambda p:string in p.name)

def StrictArtistsFilter(artists:str, elementsList):
    return SearchFilter(lambda p:p.artists==artists, elementsList)

def ArtistsContainsFilter(artist:str, elementsList):
    return SearchFilter(lambda p:artist in p.artists)