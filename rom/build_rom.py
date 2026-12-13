"""Build the archived Alpine 1.10B PCI BIOS with pinned Windows tools.

Original source files are never modified. See BUILD.md for compatibility changes
and the limits of this rebuild. No upstream binary is used to produce the ROM.
"""

import argparse
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent
JAPAN_DUMP_SHA256 = "eb94c0429e842287503bb2af8ab92d3756b6a195e4a94e536418dbf379e76447"
JAPAN_IMAGE_SHA256 = "c62f7aefa62a241943c56e93514d6540fed27fd727db048c249f2d155954446d"
TOOLS = {
    "jwasm": {
        "version": "2.21",
        "url": "https://github.com/Baron-von-Riedesel/JWasm/releases/download/v2.21/JWasm_v221_win32.zip",
        "zip_sha256": "6aec90bdbbfea705bdcdc64ab3bf8424cb2cecb93b88613ff0f70ff366e2cdca",
        "exe": "JWasm.exe",
        "exe_sha256": "0f8521bb5c2a41b802ca0f6d707fe5166ef8557281f16259c0be2803227f8297",
    },
    "jwlink": {
        "version": "2.0",
        "url": "https://github.com/Baron-von-Riedesel/jwlink/releases/download/v2.0/JWlinkb_v20_win32.zip",
        "zip_sha256": "8527d933548c8c9a5129a840af368c65c78425d8a57258f0cd06ad596428d33c",
        "exe": "JWlink.exe",
        "exe_sha256": "c332ee56b78905697fc076953c5c0f3cfe5ed7ef71bf2cd674e17b76c3917cf6",
    },
}
CORE = "PROMVGA VGAPOD VGAA VGAB VGAC VGAD VGAE VGAF VGAG VGAH VGAI VGAUTIL VGAJ VGAK VGAL".split()
CHIP = "VCP AVGA OPTIONS REGTBL XALTSEL BIOSDATA CLUTIL FONT OEM EXT ANA_EXT RW_STATE CLVESA".split()


def digest(data):
    return sha256(data).hexdigest()


def get_tool(name, cache, offline):
    spec = TOOLS[name]
    directory = cache / name
    exe = directory / spec["exe"]
    if exe.exists():
        if digest(exe.read_bytes()) != spec["exe_sha256"]:
            raise ValueError(f"Unexpected tool binary: {exe}")
        return exe
    if offline:
        raise ValueError(f"Tool not cached: {exe}; run once without --offline")
    print(f"Downloading {name} {spec['version']} from its upstream release")
    with urlopen(spec["url"], timeout=60) as response:
        data = response.read()
    if digest(data) != spec["zip_sha256"]:
        raise ValueError(f"Unexpected archive hash for {name}")
    with ZipFile(io.BytesIO(data)) as archive:
        executable = archive.read(spec["exe"])
        if digest(executable) != spec["exe_sha256"]:
            raise ValueError(f"Unexpected executable hash for {name}")
        directory.mkdir(parents=True, exist_ok=True)
        for member in ("License.txt", "Readme.txt"):
            (directory / member).write_bytes(archive.read(member))
        exe.write_bytes(executable)
    return exe


def replace_once(text, old, new, name):
    if text.count(old) != 1:
        raise ValueError(f"Compatibility rule no longer matches {name}: {old!r}")
    return text.replace(old, new, 1)


def adapt(name, data):
    """Translate TASM syntax in a disposable copy; retain hardware settings."""
    text = data.decode("cp437").replace("\r\r\n", "\n").replace("\r\n", "\n").replace("\x1a", "")
    if Path(name).suffix.upper() not in (".ASM", ".INC", ".FNT"):
        return text.encode("cp437")
    text = re.sub(r"(?im)^([ \t]*)(?:NOWARN|WARN)\b[^\n]*", r"\1; TASM diagnostic directive omitted", text)
    text = re.sub(r"(?im)^([ \t]*)%LIST\b", r"\1.LIST", text)
    text = re.sub(r"(?im)^([ \t]*)%NOLIST\b", r"\1.XLIST", text)
    text = re.sub(r"(?im)\b(ifn?def)[ \t]*\([ \t]*([A-Za-z_]\w*)[ \t]*\)", r"\1 \2", text)
    if name == "AVGA/OEMDEF.INC":
        for old, new in (
            ("ALPHA_BETA_MSG\tequ '   '", "ALPHA_BETA_MSG\tequ <'   '>"),
            ("cProductName\tequ \t'54xx'", "cProductName\tequ \t<'54xx'>"),
        ):
            text = replace_once(text, old, new, name)
    elif name == "AVGA/STRUC.INC":
        # TASM exports structure types; JWasm exports only linker symbols.
        for symbol in ("oemsi_rstruc", "oemsi_tstruc", "xmode_struc"):
            text = replace_once(text, "\t\tpublic\t" + symbol, "; Structure type: " + symbol, name)
        # TASM's $ here means a structure offset; use the following field's offset.
        text = replace_once(text, "XMODE_REGS_EXTRA equ\t($ - offset supp_struc)", "XMODE_REGS_EXTRA equ\ts_sr07", name)
    elif name == "AVGA/RW_STATE.ASM":
        # The archive has no ../lib directory; these headers are in our include path.
        if text.count("..\\lib\\") != 4:
            raise ValueError("Unexpected RW_STATE include layout")
        text = text.replace("..\\lib\\", "")
        text = replace_once(text, "ar14\t\tdb\t(?)", "ar14\t\tdb\t?", name)
    elif name == "AVGA/EXT.ASM":
        # Export numeric constants only after all labels in their expressions exist.
        lines = text.splitlines(keepends=True)
        expressions = [line for line in lines if re.match(r"NUM_(?:COLOR|REFRESH)_TABLES equ", line)]
        if len(expressions) != 2:
            raise ValueError("Unexpected EXT table-count expressions")
        text = "".join(line for line in lines if line not in expressions)
        text, count = re.subn(r"(?im)^([ \t]*end[ \t]*)$", lambda match: "".join(expressions) + "\n" + match[0], text)
        if count != 1:
            raise ValueError("Unexpected EXT end directive")
    elif name == "VGAL.ASM":
        # MS LINK overlays this COMMON segment on PUBLIC VGA_SEGMENT. JWlink
        # appends it instead. Make the two end labels absolute; pad in Python.
        text = replace_once(text, "VGA_Segment SEGMENT BYTE common", "VGA_Segment SEGMENT AT 0", name)
    return text.encode("cp437")


def run(command, cwd, log):
    result = subprocess.run(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    output = result.stdout.decode("cp437", errors="replace")
    log.write(output)
    log.flush()
    if result.returncode:
        raise RuntimeError(f"Tool failed ({result.returncode}): {command[-1]}\n{output}")


def compare(image, reference):
    if len(image) != len(reference):
        raise ValueError("Compare images of equal size")
    offsets = [i for i, (left, right) in enumerate(zip(image, reference)) if left != right]
    ranges = []
    for offset in offsets:
        if ranges and offset == ranges[-1][1] + 1:
            ranges[-1][1] = offset
        else:
            ranges.append([offset, offset])
    return {
        "identical": not offsets,
        "different_bytes": len(offsets),
        "equal_bytes_at_same_offsets": len(image) - len(offsets),
        "first_difference": f"0x{offsets[0]:04X}" if offsets else None,
        "last_difference": f"0x{offsets[-1]:04X}" if offsets else None,
        "different_ranges_inclusive": [[f"0x{a:04X}", f"0x{b:04X}"] for a, b in ranges],
        "first_32_differences": [
            {"offset": f"0x{i:04X}", "rebuilt": f"{image[i]:02X}", "japan": f"{reference[i]:02X}"}
            for i in offsets[:32]
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "build")
    parser.add_argument("--tools-dir", type=Path, default=ROOT / ".tools")
    parser.add_argument("--offline", action="store_true", help="Require the pinned tools in the cache")
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("This recipe uses pinned Win32 binaries; run with native Windows Python 3")
    manifest = json.loads((ROOT / "src/manifest.json").read_text(encoding="utf-8"))
    sources = {}
    for name, expected in manifest["files"].items():
        data = (ROOT / "src/alpine-1.10b" / name).read_bytes()
        if digest(data) != expected:
            raise ValueError(f"Upstream source changed: {name}")
        sources[name] = adapt(name, data)
    with ZipFile(ROOT / "rom.zip") as archive:
        dump = archive.read("japan.BIN")
    if len(dump) != 65536 or digest(dump) != JAPAN_DUMP_SHA256:
        raise ValueError("Unexpected japan.BIN dump")
    reference = dump[:32768]
    if digest(reference) != JAPAN_IMAGE_SHA256:
        raise ValueError("Unexpected japan.BIN ROM image")
    tools_dir = args.tools_dir.resolve()
    assembler = get_tool("jwasm", tools_dir, args.offline)
    linker = get_tool("jwlink", tools_dir, args.offline)
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    # Keep a fresh directory each time: never consume an earlier object or ROM.
    stage = Path(tempfile.mkdtemp(prefix="stage-", dir=output)).resolve()
    if stage.parent != output:
        raise ValueError("Unexpected staging directory")
    for name, data in sources.items():
        target = stage / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    flags = ["-nologo", "-omf", "-Zm", "-Zg", "-Cu", "-DADAPTER", "-DANALOG", "-DNO_EMUL", "-DPCI",
             "-I.", "-IAVGA/54XX-046", "-IAVGA"]
    with (stage / "build.log").open("w", encoding="utf-8") as log:
        for name in CORE + CHIP:
            source = f"{name}.ASM" if name in CORE else f"AVGA/{name}.ASM"
            run([str(assembler)] + flags + [f"-Fo{name}.OBJ", f"-Fl{name}.LST", source], stage, log)
        # Preserve the original MAKEFILE + AVGA.LNK + NEWVGA.LNK ordering.
        order = ["PROMVGA"] + CHIP + CORE[1:]
        control = "format raw bin\noption map=rom.map\noption start=ROOT_BGN\ndisable 1014\nname rom.raw\n"
        control += "\n".join(f"file {name}.OBJ" for name in order) + "\n"
        (stage / "link.lnk").write_text(control, encoding="ascii")
        run([str(linker), "@link.lnk"], stage, log)
    raw = (stage / "rom.raw").read_bytes()
    if not 3 <= len(raw) <= 32767 or raw[:3] != bytes.fromhex("55 AA 40"):
        raise ValueError("Unexpected linked ROM length/header")
    map_text = (stage / "rom.map").read_text(encoding="cp437")
    for symbol in ("MODULE_END", "MODULE_STOP"):
        if not re.search(r"(?m)^00007fff\*?\s+" + symbol + r"\s*$", map_text):
            raise ValueError(f"Unexpected address for {symbol}")
    image = bytearray(raw.ljust(32768, b"\x00"))
    image[-1] = (-sum(image[:-1])) & 255
    pcir_offset = int.from_bytes(image[0x18:0x1A], "little")
    if image[pcir_offset:pcir_offset + 4] != b"PCIR" or sum(image) % 256:
        raise ValueError("Invalid PCI ROM structure/checksum")
    result = compare(image, reference)
    report = {
        "configuration": "Alpine 1.10B, AVGA/54XX-046, ADAPTER ANALOG NO_EMUL PCI",
        "source_archive_sha256": manifest["archive_sha256"],
        "source_files_verified": len(sources),
        "modules_assembled": len(CORE + CHIP),
        "tools": TOOLS,
        "raw_linked_bytes": len(raw),
        "rom_bytes": len(image),
        "header": image[:3].hex(" ").upper(),
        "checksum_mod_256": sum(image) % 256,
        "pcir_offset": f"0x{pcir_offset:04X}",
        "rebuilt_sha256": digest(image),
        "reference": "rom/rom.zip:japan.BIN[0:32768]",
        "reference_sha256": digest(reference),
        "comparison": result,
    }
    # Publish results only after the full build and validation have succeeded.
    rom_path = output / "alpine-1.10b-pci.bin"
    report_path = output / "comparison.json"
    rom_path.write_bytes(image)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Built: {rom_path} ({len(image)} bytes, checksum 0)")
    print(f"SHA-256: {digest(image)}")
    print(f"japan.BIN: identical={result['identical']}, different bytes={result['different_bytes']}")
    print(f"Report: {report_path}")
    print(f"Sources, objects, listings, map and log: {stage}")


if __name__ == "__main__":
    main()
