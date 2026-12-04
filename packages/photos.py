import json
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen

from django.templatetags.static import static

BUNDLED = {
    ('coorg', 'india'): 'coorg.jpg',
    ('jaipur', 'india'): 'jaipur.jpg',
    ('bali', 'indonesia'): 'bali.jpg',
    ('manali', 'india'): 'manali.jpg',
    ('goa', 'india'): 'goa.jpg',
    ('udaipur', 'india'): 'udaipur.jpg',
}


def bundled_photo(city, country):
    return BUNDLED.get((city.strip().casefold(), country.strip().casefold()))


def fallback_photo():
    return static('img/dolomites.jpg')


def find_photo(city, country):
    query = urlencode({
        'action': 'query', 'format': 'json', 'formatversion': 2,
        'generator': 'search', 'gsrsearch': f'{city} {country}',
        'gsrnamespace': 0, 'gsrlimit': 6,
        'prop': 'pageimages', 'piprop': 'thumbnail|name', 'pithumbsize': 960,
        'pilicense': 'free',
    })
    request = Request(
        'https://en.wikipedia.org/w/api.php?' + query,
        headers={'User-Agent': 'NorthboundTravel/1.0 (academic Django demo)'},
    )
    try:
        with urlopen(request, timeout=6) as response:
            pages = json.load(response).get('query', {}).get('pages', [])
    except (OSError, ValueError):
        return '', ''
    for page in sorted(pages, key=lambda entry: entry.get('index', 0)):
        title = page['title'].casefold()
        if title not in {city.casefold(), f'{city}, {country}'.casefold(),
                         f'{city} ({country})'.casefold()}:
            continue
        photo = page.get('thumbnail', {}).get('source', '').split('?', 1)[0]
        parts = urlsplit(photo)
        if parts.scheme != 'https' or parts.netloc not in {'upload.wikimedia.org', 'thumb.wikimedia.org'}:
            continue
        if len(photo) <= 500:
            filename = page.get('pageimage')
            source = ('https://commons.wikimedia.org/wiki/File:' + quote(filename)
                      if filename and '/wikipedia/commons/' in parts.path
                      else f"https://en.wikipedia.org/?curid={page['pageid']}")
            return photo, source if len(source) <= 200 else f"https://en.wikipedia.org/?curid={page['pageid']}"
    return '', ''
