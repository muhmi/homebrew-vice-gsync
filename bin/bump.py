import hashlib
import json
import os
from pathlib import Path
import re
from urllib.request import Request, urlopen

FORMULA_PATH = Path(__file__).resolve().parents[1] / "Formula/vice-gsync.rb"


def releases():
    url = "https://api.github.com/repos/muhmi/vice-gsync/releases?per_page=100"
    items = []
    while url:
        request = Request(url, headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
            "Cache-Control": "no-cache",
        })
        with urlopen(request, timeout=60) as response:
            print(json.dumps({key: response.headers.get(key) for key in
                              ("Date", "Cache-Control", "ETag", "X-GitHub-Request-Id")}))
            items.extend(json.load(response))
            link = response.headers.get("Link", "")
            next_page = re.search(r'<([^>]+)>; rel="next"', link)
            url = next_page[1] if next_page else None
    return items


def macos_assets(release):
    return [asset for asset in release["assets"] if re.fullmatch(
        r"vice-gsync-[\w.-]+-macos-arm64-[0-9a-f]+\.tar\.gz", asset["name"])]


def select_release(items):
    return max((item for item in items if not item["draft"]
                and not item["tag_name"].startswith("brew-tap-test-")
                and macos_assets(item)),
               key=lambda item: (item["published_at"], item["id"]), default=None)


def stanzas(formula, field):
    return re.findall(rf'^  {field} "([^"]+)"$', formula, re.M)


def main():
    release = select_release(releases())
    if release is None:
        raise ValueError("No published macOS tarball release")
    asset, = macos_assets(release)
    tag = release["tag_name"]
    if not re.fullmatch(r"v[\w.-]+", tag):
        raise ValueError("unsupported release tag")
    url = asset["browser_download_url"]
    expected = f"https://github.com/muhmi/vice-gsync/releases/download/{tag}/{asset['name']}"
    if url != expected:
        raise ValueError("unexpected release asset URL")
    formula = FORMULA_PATH.read_text()
    if stanzas(formula, "url") == [url] and stanzas(formula, "sha256") == [asset["digest"].removeprefix("sha256:")]:
        print(f"{tag} unchanged")
        return
    with urlopen(url, timeout=120) as response:
        digest = hashlib.file_digest(response, "sha256").hexdigest()
    if asset.get("digest") != f"sha256:{digest}":
        raise ValueError("release asset digest mismatch")
    for field, value in (("url", url), ("version", tag.removeprefix("v")), ("sha256", digest)):
        formula, count = re.subn(rf'^  {field} "[^"]+"$', f'  {field} "{value}"', formula, flags=re.M)
        if count != 1:
            raise ValueError(f"expected one {field} stanza")
    FORMULA_PATH.write_text(formula)
    print(tag)


if __name__ == "__main__":
    main()
