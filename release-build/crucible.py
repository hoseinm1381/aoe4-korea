"""Package the independently tested Korean archive with the previous release metadata."""
import argparse
import json
from pathlib import Path
import tempfile

import build


def package(base, archive, out):
    release = json.loads((build.HERE / "crucible.json").read_bytes())
    build.require(build.digest(archive) == release["sga"], "Expected the tested Crucible archive")
    name = f"{build.RECIPE['id']}-{release['version']}.zip"
    out.mkdir(parents=True, exist_ok=True)
    target = out / name
    build.require(not target.exists(), f"Already exists: {target}")
    with tempfile.TemporaryDirectory(dir=out) as directory:
        work = Path(directory)
        manifest = build.extract_bundle(base, release["base"], work / "original.sga")
        manifest["members"][0]["sha256"] = release["sga"]
        manifest["details"]["min_garrison"] = release["min_garrison"]
        build.package(base, work / name, manifest, archive, release=release)
        (work / name).rename(target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--out", type=Path, default=Path("dist"))
    args = parser.parse_args()
    result = package(args.base, args.archive, args.out)
    print(f"{build.digest(result)}  {result}")
