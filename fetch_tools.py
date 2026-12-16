"""Download the third-party pieces music-grid needs (nothing is bundled in this repo):

  tools/        sonic-annotator 1.7 (GPL) and, on Windows, the NNLS-Chroma/Chordino plugin (GPL)
  models/       Beat This! checkpoint 'final0' (MIT, 78 MB)

    python fetch_tools.py            # everything that applies to this OS
    python fetch_tools.py --check    # only report what is missing

Linux/macOS: install NNLS-Chroma yourself (distro package or the Vamp Plugin Pack) and point VAMP_PATH at it.
"""
import hashlib
import io
import os
import platform
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SA = "https://github.com/sonic-visualiser/sonic-annotator/releases/download/sonic-annotator-1.7/"
NNLS = "https://github.com/jotapemj/nnls-chroma-win64/releases/download/v1.1-win64/"  # Windows build of c4dm/nnls-chroma 1.1
CKPT = "https://cloud.cp.jku.at/public.php/dav/files/7ik4RrBKTS273gp/final0.ckpt"  # URL used by beat_this itself
FILES = [  # (url, destination, sha256 or None, zip?)
    (SA + "sonic-annotator-1.7-win64.zip", "tools", "c40717e029210cf1e1c97bc7dadea00cf4386327e67fdf9ca66027a91ea26693", True),
    (NNLS + "nnls-chroma.dll", "tools/vamp/nnls-chroma.dll", "ba0f3b35dcc77d5d48b65d72794e37a0dc1f97aa953e9e1dfdcca7bc27d22ad9", False),
    (NNLS + "nnls-chroma.n3", "tools/vamp/nnls-chroma.n3", None, False),
    (NNLS + "nnls-chroma.cat", "tools/vamp/nnls-chroma.cat", None, False),
    (NNLS + "COPYING", "tools/vamp/COPYING", None, False),
]


def get(url):
    print("download", url.rsplit("/", 1)[-1], "<-", url.split("/")[2])
    try:
        return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "music-grid"}), timeout=120).read()
    except urllib.error.URLError as e:  # e.g. a TLS-inspecting proxy that Python does not trust; curl uses the OS store
        if not isinstance(e.reason, ssl.SSLError):
            raise
        return subprocess.run(["curl", "-fsSL", url], capture_output=True, check=True).stdout


def put(url, dest, sha, is_zip):
    data = get(url)
    if sha and hashlib.sha256(data).hexdigest() != sha:
        raise SystemExit(f"checksum mismatch for {url}")
    dest = os.path.join(HERE, dest)
    if is_zip:
        zipfile.ZipFile(io.BytesIO(data)).extractall(dest)
    else:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "wb").write(data)


def main():
    check = "--check" in sys.argv
    ckpt = os.path.join(HERE, "models", "beat_this-final0.ckpt")
    if os.path.exists(ckpt):
        print("have  models/beat_this-final0.ckpt")
    elif check:
        print("MISSING models/beat_this-final0.ckpt")
    else:
        os.makedirs(os.path.dirname(ckpt), exist_ok=True)
        open(ckpt, "wb").write(get(CKPT))
    if platform.system() != "Windows":
        print("Not Windows: install sonic-annotator and the NNLS-Chroma Vamp plugin yourself "
              "(set SONIC_ANNOTATOR and MUSIC_GRID_VAMP if they are not on PATH / default Vamp folders).")
        return
    for url, dest, sha, is_zip in FILES:
        marker = os.path.join(HERE, dest if not is_zip else "tools/sonic-annotator-win64")
        if os.path.exists(marker):
            print("have ", dest)
        elif check:
            print("MISSING", dest)
        else:
            put(url, dest, sha, is_zip)


if __name__ == "__main__":
    main()
