# Trust & verification

PDF Craft is open source. You can audit the code, build the executable yourself, and confirm that a downloaded file matches the published checksum.

## Verify SHA256 checksum

Every release publishes a `SHA256.txt` file alongside `PDFCraft.exe` (and any `.zip` archives).

### Windows (PowerShell)

```powershell
# 1. Download PDFCraft.exe and SHA256.txt from the GitHub Release
# 2. Run from the folder that contains PDFCraft.exe:

Get-FileHash .\PDFCraft.exe -Algorithm SHA256

# 3. Compare the Hash value with the line in SHA256.txt for dist/PDFCraft.exe
```

Expected hash for **v1.2.0** `PDFCraft.exe`:

```text
E6F490453EE1B92093F4F15C0C4CA682F8CFB63C96B39EA85469F4DE3B019E9F
```

If the hashes match, the file you have is **byte-for-byte identical** to the one we built for that release.

### Regenerate hashes locally

Maintainers can rebuild checksums after `build.bat`:

```powershell
.\scripts\generate-sha256.ps1 -Version 1.2.0
```

This scans `dist/` for `.exe`, `.zip`, and `.7z` files and rewrites `SHA256.txt`.

### Build it yourself (strongest guarantee)

```powershell
git clone https://github.com/Satan2049/pdf-craft.git
cd pdf-craft
py -3.12 -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
.\build.bat
Get-FileHash .\dist\PDFCraft.exe -Algorithm SHA256
```

Your locally built hash may differ from the published release if dependencies or toolchain versions differ slightly — that is normal. Matching **source + build steps** is the highest-confidence path.

---

## VirusTotal scans

We publish VirusTotal results so you can see how common antivirus engines classify the **same binary** identified by SHA256.

| Release | File | SHA256 | VirusTotal |
|---------|------|--------|------------|
| v1.2.0 | `PDFCraft.exe` | `E6F490453EE1B92093F4F15C0C4CA682F8CFB63C96B39EA85469F4DE3B019E9F` | [View report](https://www.virustotal.com/gui/file/e6f490453ee1b92093f4f15c0c4ca682f8cfb63c96b39ea85469f4de3b019e9f?nocache=1) |

### Why some engines flag the `.exe`

`PDFCraft.exe` is a **PyInstaller one-file bundle**: Python runtime, libraries (PyMuPDF, Pillow, etc.), and app code packed into a single unsigned Windows executable.

That pattern is also used by some malware, so a few heuristic engines may report **false positives**, especially on unsigned PyInstaller apps.

At the time of v1.2.0 publication, **2 of 70+** engines reported detections (e.g. Arctic Wolf “unsafe”, Blav Pro `W32.Malware.47BAAEE4`). The vast majority of engines report **clean**.

### What you can do

1. **Verify SHA256** — confirms you have the exact file we released, not a tampered copy.
2. **Review the [source code](https://github.com/Satan2049/pdf-craft)** — no network calls, no telemetry; processing is local.
3. **Build from source** — see [BUILD.md](BUILD.md).
4. **Scan yourself** — upload the verified `.exe` to [VirusTotal](https://www.virustotal.com) or run your own endpoint AV.
5. **Report false positives** — if your organization blocks the file after SHA256 verification, contact the vendor with the VirusTotal link and our GitHub repo.

We do **not** ask you to disable security software. We provide checksums, source, and transparency so you can make an informed decision.

---

## Security issues in the app

To report vulnerabilities in PDF Craft itself (not AV false positives), see [SECURITY.md](../SECURITY.md).
