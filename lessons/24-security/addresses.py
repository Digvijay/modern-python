from urllib.parse import urlsplit

ALLOWED = "https://photos.example"


def allowed(url: str) -> bool:
    """True for our photo server only: the scheme, the whole host and the port have to match."""
    try:
        parts = urlsplit(url)
        return parts.scheme == "https" and parts.hostname == "photos.example" and parts.port in (None, 443)
    except ValueError:  # for example a port that is not a number
        return False


if __name__ == "__main__":
    for url in (
        "https://photos.example/robin.jpg",
        "https://photos.example.elsewhere.test/robin.jpg",
        "https://photos.example@127.0.0.1/admin",
        "https://photos.example:8443/admin",
    ):
        print(f"{urlsplit(url).netloc:30} startswith: {url.startswith(ALLOWED)}  parts compared: {allowed(url)}")
