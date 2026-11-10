"""Download the two course archives and extract only the 15 trainingQ scenes."""

import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import zipfile


ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "MiddEval3-data-Q.zip": "a1411f283b523541e0d2e8b3a1dd6618974a0e539aea0122490791a041fffc09",
    "MiddEval3-GT0-Q.zip": "489b6a4015951a3c865aa54c0f37dcb648b5d0efad8019264e22499cef35ca45",
}


def main():
    destination = ROOT / "data" / "middlebury"
    destination.mkdir(parents=True, exist_ok=True)
    records = []
    for name, expected in FILES.items():
        url = "https://vision.middlebury.edu/stereo/submit3/zip/" + name
        archive_path = destination / name
        if not archive_path.exists():
            partial = archive_path.with_suffix(".zip.partial")
            print("Downloading", name, flush=True)
            subprocess.run([
                "curl", "--fail", "--location", "--silent", "--show-error",
                "--retry", "2", "--connect-timeout", "20", "--max-time", "180",
                "--output", str(partial), url,
            ], check=True)
            if hashlib.sha256(partial.read_bytes()).hexdigest() != expected:
                raise ValueError(f"Unexpected SHA-256 for {name}; inspect the source before reuse")
            partial.rename(archive_path)
        digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
        if digest != expected:
            raise ValueError(f"SHA-256 mismatch: {name}")
        extracted = []
        with zipfile.ZipFile(archive_path) as archive:
            for member in archive.infolist():
                path = PurePosixPath(member.filename)
                if path.is_absolute() or ".." in path.parts:
                    raise ValueError("Unsafe archive member")
                split_name = next((s for s in ("trainingQ", "trainQ") if s in path.parts), None)
                if split_name is None or member.is_dir():
                    continue
                # The course calls this trainQ; the official ZIP spells it trainingQ.
                relative = Path("trainingQ", *path.parts[path.parts.index(split_name) + 1:])
                target = destination / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(member))
                extracted.append({"source_member": member.filename, "local_path": str(relative)})
        if not extracted:
            raise ValueError(f"No trainingQ data in {name}")
        records.append({"url": url, "archive": name, "sha256": digest,
                        "bytes": archive_path.stat().st_size, "extracted": extracted})
        print("Verified and extracted", name, flush=True)
    scenes = sorted(p for p in (destination / "trainingQ").iterdir() if p.is_dir())
    if len(scenes) != 15:
        raise ValueError(f"Expected 15 scenes, found {len(scenes)}")
    for scene in scenes:
        for name in ["im0.png", "im1.png", "calib.txt", "disp0GT.pfm"]:
            if not (scene / name).is_file():
                raise FileNotFoundError(scene / name)
    (destination / "downloads.json").write_text(json.dumps(records, indent=2) + "\n")
    print("Ready:", ", ".join(scene.name for scene in scenes), flush=True)


if __name__ == "__main__":
    main()
