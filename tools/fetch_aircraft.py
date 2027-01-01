"""Count US military aircraft in the adsb.lol archive (rules in docs/SOURCE_MAP.md).

    python tools/fetch_aircraft.py OUT_DIR URL [URL ...]

Streams the parts of one daily archive, in order, and writes one JSON file per day with
every US military aircraft seen that day, its type and the areas it was seen in. Nothing
else is kept. A day is 2 to 4 GB. Data: adsb.lol, Open Database License.
"""

from __future__ import annotations

import gzip
import io
import json
import re
import sys
import tarfile
import time
import urllib.request
from pathlib import Path

AREAS = {"middle_east": (24, 40, 25, 60), "europe": (35, 60, -12, 25)}   # lat, lat, lon, lon
US_MILITARY = range(0xADF7C8, 0xB00000)
MAX_TRACE = 64_000_000


class Parts(io.RawIOBase):
    """The parts of a split archive as one stream, resuming a dropped connection."""

    def __init__(self, urls: list[str]) -> None:
        self.urls, self.index, self.offset = urls, 0, 0
        self.response = None

    def readable(self) -> bool:
        return True

    def readinto(self, buffer) -> int:
        failures = 0
        while self.index < len(self.urls):
            try:
                if self.response is None:
                    self.response = urllib.request.urlopen(urllib.request.Request(
                        self.urls[self.index], headers={"Range": f"bytes={self.offset}-"}),
                        timeout=60)
                    if self.offset and self.response.status != 206:
                        raise RuntimeError("the server does not resume")
                    self.left = int(self.response.headers["Content-Length"])
                data = self.response.read(min(len(buffer), self.left)) if self.left else b""
                if data:
                    buffer[:len(data)] = data
                    self.offset += len(data)
                    self.left -= len(data)
                    return len(data)
                if self.left:
                    raise ConnectionError("cut off")
                self.index, self.offset, self.response = self.index + 1, 0, None
            except OSError:
                failures += 1
                self.response = None
                if failures > 8:
                    raise
                time.sleep(5 * failures)
        return 0


def count(urls: list[str]) -> dict[str, object]:
    aircraft, traces = [], 0
    with tarfile.open(fileobj=io.BufferedReader(Parts(urls), 1 << 20), mode="r|") as archive:
        for member in archive:
            name = re.search(r"trace_full_([0-9a-f]{6})\.json$", member.name)
            if not name:
                continue
            traces += 1
            if int(name[1], 16) not in US_MILITARY or member.size > MAX_TRACE:
                continue
            raw = archive.extractfile(member).read()
            trace = json.loads(gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw)
            areas = [area for area, (south, north, west, east) in AREAS.items()
                     if any(south <= p[1] <= north and west <= p[2] <= east
                            for p in trace["trace"])]
            aircraft.append([name[1], trace.get("t"), areas])
    return {"traces": traces, "us_military": aircraft}


if __name__ == "__main__":
    out, urls = Path(sys.argv[1]), sys.argv[2:]
    day = re.search(r"v(\d{4})\.(\d\d)\.(\d\d)", urls[0])
    target = out / ("-".join(day.groups()) + ".json")
    target.write_text(json.dumps(count(urls)))
    print(target)
