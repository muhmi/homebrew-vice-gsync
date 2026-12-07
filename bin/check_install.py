import json
from pathlib import Path
import re
import subprocess


def main():
    formula = (Path(__file__).resolve().parents[1] / "Formula/vice-gsync.rb").read_text()
    version, = re.findall(r'^  version "([^"]+)"$', formula, re.M)
    info = json.loads(subprocess.check_output(
        ["brew", "info", "--json=v2", "muhmi/vice-gsync/vice-gsync"], text=True))["formulae"][0]
    assert info["versions"]["stable"] == version, info
    assert [item["version"] for item in info["installed"]] == [version], info
    for field in ("url", "sha256"):
        expected, = re.findall(rf'^  {field} "([^"]+)"$', formula, re.M)
        actual = info["urls"]["stable"]["checksum" if field == "sha256" else field]
        assert actual == expected, (field, actual, expected)
    prefix = subprocess.check_output(
        ["brew", "--prefix", "muhmi/vice-gsync/vice-gsync"], text=True).strip()
    binary = Path(prefix) / "libexec/VICE.app/Contents/Resources/bin/x64sc"
    output = subprocess.check_output([str(binary), "--version"], text=True, timeout=30)
    upstream = re.match(r"\d+\.\d+(?:\.\d+)?", version)[0]
    assert f"(VICE {upstream})" in output, output
    print(f"Installed {version}: {output.strip()}")


if __name__ == "__main__":
    main()
