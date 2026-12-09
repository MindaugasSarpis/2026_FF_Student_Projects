import httpx

USER_AGENT = "Aiste Jonaityte your.email@example.com"


def get_json(url):
    response = httpx.get(url, headers={"User-Agent": USER_AGENT})
    response.raise_for_status()
    return response.json()
