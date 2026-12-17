"""Перевірити, чи сервіс відповідає HTTP 200 на GET /health."""

import argparse
import sys
from http.client import HTTPException
from urllib.request import HTTPRedirectHandler, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    url = parser.parse_args().url.rstrip("/") + "/health"
    try:
        with build_opener(NoRedirect).open(url, timeout=3) as response:
            if response.status == 200:
                return 0
            reason = f"HTTP {response.status}"
    except (OSError, HTTPException, ValueError) as exc:
        reason = str(exc)
    print(f"{url}: {reason}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
