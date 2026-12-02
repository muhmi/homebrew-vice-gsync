import hashlib
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

FORMULA_PATH = Path(__file__).resolve().parents[1] / "Formula/vice-gsync.rb"


def releases():
    request = Request("https://api.github.com/repos/muhmi/vice-gsync/releases",
                      headers={"Accept": "application/vnd.github+json"})
    with urlopen(request, timeout=60) as response:
        return json.load(response)


def main():
    release = next((item for item in releases() if not item["draft"] and not item["tag_name"].startswith("brew-tap-test-") and any(
        re.fullmatch(r"vice-gsync-[\w.-]+-macos-arm64-[0-9a-f]+\.tar\.gz", asset["name"])
        for asset in item["assets"])), None)
    if release is None:
        print("No published macOS tarball release")
        return
    asset, = [asset for asset in release["assets"] if "-macos-arm64-" in asset["name"]
              and asset["name"].endswith(".tar.gz")]
    tag = release["tag_name"]
    if not re.fullmatch(r"v[\w.-]+", tag):
        raise ValueError("unsupported release tag")
    url = asset["browser_download_url"]
    expected = f"https://github.com/muhmi/vice-gsync/releases/download/{tag}/{asset['name']}"
    if url != expected:
        raise ValueError("unexpected release asset URL")
    with urlopen(url, timeout=120) as response:
        digest = hashlib.file_digest(response, "sha256").hexdigest()
    path = FORMULA_PATH
    formula = path.read_text()
    for field, value in (("url", url), ("version", tag.removeprefix("v")), ("sha256", digest)):
        formula, count = re.subn(rf'^  {field} "[^"]+"$', f'  {field} "{value}"', formula, flags=re.M)
        if count != 1:
            raise ValueError(f"expected one {field} stanza")
    path.write_text(formula)
    print(tag)


if __name__ == "__main__":
    main()
