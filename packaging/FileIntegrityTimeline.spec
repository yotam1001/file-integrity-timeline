# PyInstaller spec for the Windows release.
#
# Build from the repository root:
#     python -m PyInstaller --clean --noconfirm packaging/FileIntegrityTimeline.spec
#
# Choices made to reduce antivirus false positives (see README, "Antivirus warnings"):
# - one-folder (onedir) output instead of --onefile: no self-extraction to %TEMP% at start-up,
#   which is the behaviour most heuristic "trojan/dropper" detections key on;
# - UPX disabled: packed executables are a common heuristic trigger;
# - a Windows version resource (company, product, description, version) and an icon on each exe;
# - both programs share one folder (COLLECT), so the runtime files are shipped once.

import re
from pathlib import Path

from PyInstaller.utils.win32.versioninfo import (
    FixedFileInfo,
    StringFileInfo,
    StringStruct,
    StringTable,
    VarFileInfo,
    VarStruct,
    VSVersionInfo,
)

ROOT = Path(SPECPATH).parent
ICON = str(ROOT / "packaging" / "app.ico")
VERSION = re.search(
    r'__version__\s*=\s*"([^"]+)"',
    (ROOT / "file_integrity_timeline" / "__init__.py").read_text(encoding="utf-8"),
).group(1)
_parts = [int(p) for p in re.findall(r"\d+", VERSION)[:4]]
VERSION_TUPLE = tuple(_parts + [0] * (4 - len(_parts)))
DOTTED = ".".join(str(p) for p in VERSION_TUPLE)


def version_info(internal_name: str, description: str) -> VSVersionInfo:
    return VSVersionInfo(
        ffi=FixedFileInfo(filevers=VERSION_TUPLE, prodvers=VERSION_TUPLE, OS=0x40004, fileType=0x1),
        kids=[
            StringFileInfo(
                [
                    StringTable(
                        "040904B0",
                        [
                            StringStruct("CompanyName", "yotam1001"),
                            StringStruct("FileDescription", description),
                            StringStruct("FileVersion", DOTTED),
                            StringStruct("InternalName", internal_name),
                            StringStruct("LegalCopyright", "Copyright (c) 2026 yotam1001. MIT License."),
                            StringStruct("OriginalFilename", f"{internal_name}.exe"),
                            StringStruct("ProductName", "FileIntegrityTimeline"),
                            StringStruct("ProductVersion", VERSION),
                            StringStruct("Comments", "https://github.com/yotam1001/file-integrity-timeline"),
                        ],
                    )
                ]
            ),
            VarFileInfo([VarStruct("Translation", [0x0409, 1200])]),
        ],
    )


def analysis(script: str) -> Analysis:
    return Analysis(
        [str(ROOT / script)],
        pathex=[str(ROOT)],
        noarchive=False,
    )


gui_a = analysis("launch_gui.py")
cli_a = analysis("launch_cli.py")

gui_exe = EXE(
    PYZ(gui_a.pure),
    gui_a.scripts,
    [],
    exclude_binaries=True,
    name="FileIntegrityTimeline",
    console=False,
    upx=False,
    icon=ICON,
    version=version_info("FileIntegrityTimeline", "FileIntegrityTimeline desktop app"),
)

cli_exe = EXE(
    PYZ(cli_a.pure),
    cli_a.scripts,
    [],
    exclude_binaries=True,
    name="fit-cli",
    console=True,
    upx=False,
    icon=ICON,
    version=version_info("fit-cli", "FileIntegrityTimeline command line"),
)

coll = COLLECT(
    gui_exe,
    gui_a.binaries,
    gui_a.datas,
    cli_exe,
    cli_a.binaries,
    cli_a.datas,
    upx=False,
    name="FileIntegrityTimeline",
)
