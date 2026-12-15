"""Rebuild Alpine 1.10B PCI or VL/ISA ROM with the original DOS tools.

Run with native Windows Python 3.10+. All downloads are hash-pinned and cached
locally. The emulator sees only pristine sources and build tools, never a ROM
reference. See BUILD.md for provenance and the original command lines.
"""

import argparse
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent
SOURCE_ARCHIVE_SHA256 = "a7981559f6f6d83e44257d45dd02f7170558f70c9cd86dc63ee5cfeb69e37ffd"
IMAGE_SHA256 = "c62f7aefa62a241943c56e93514d6540fed27fd727db048c249f2d155954446d"
DUMP_SHA256 = "eb94c0429e842287503bb2af8ab92d3756b6a195e4a94e536418dbf379e76447"
VLB_SHA256 = "8300ac5eae62695da4db9262a7bb21bf2377ef0cdc426357575ce5e93b1cf9d4"
MSDOS_REV = "2d04cacc5322951f187bb17e017c12920ac8ebe2"
TOOLS = {
    "TASM.EXE": {
        "version": "Borland Turbo Assembler 4.1",
        "url": "https://ftp.utcluj.ro/pub/users/cemil/asm/ALP4STUDents/Kit_Tasm/Kit_Tasm/TASM.EXE",
        "sha256": "cafc42bbd1df39ab36e775be74ccb82c0a80da7d2a6dff4dcc2f16ba0e220f95",
    },
    "LINK.EXE": {
        "version": "Microsoft Overlay Linker 3.65",
        "url": f"https://raw.githubusercontent.com/microsoft/MS-DOS/{MSDOS_REV}/v4.0/src/TOOLS/LINK.EXE",
        "sha256": "124a3c800edc16b60f696d35a9dfec798b68b78fe2ca90c5988ea76bdeab1a8a",
    },
    "EXE2BIN.EXE": {
        "version": "Microsoft MS-DOS 4.0 tool distribution",
        "url": f"https://raw.githubusercontent.com/microsoft/MS-DOS/{MSDOS_REV}/v4.0/src/TOOLS/EXE2BIN.EXE",
        "sha256": "a66a3875d7f310d95312651f38d0b43246d3bacfa720f28c49445fcc10bbfa8f",
    },
    "CHKSUM.COM": {
        "version": "Cirrus Logic Eagle VGA ROM Check Sum 1.30",
        "url": "https://www.dosdays.co.uk/media/cirrus_logic/CL543X110B_Firmware.ZIP",
        "archive_sha256": SOURCE_ARCHIVE_SHA256,
        "member": "CLTOOLS/CHKSUM.COM",
        "sha256": "9bfddf831db777948992474abc5a8b1773eeabb8574d371a7f04823f36abfaec",
    },
    "dosbox-x.exe": {
        "version": "DOSBox-X 2026.12.01, Windows x64 Release",
        "url": "https://github.com/joncampbell123/dosbox-x/releases/download/dosbox-x-v2026.12.01/dosbox-x-vsbuild-win64-2026.12.01-portable.zip",
        "archive_sha256": "631ec7d088e60695bedf567b02d586fc0d8217b6b144588a3992064200141ab6",
        "member": "bin/x64/Release/dosbox-x.exe",
        "sha256": "54348b10dad4286619b8e778ed670a46e3f77160fc3a27fb146ef485d09cbe4d",
        "license_member": "COPYING",
    },
}
CORE = "PROMVGA VGAPOD VGAA VGAB VGAC VGAD VGAE VGAF VGAG VGAH VGAI VGAUTIL VGAJ VGAK VGAL".split()
CHIP = "VCP AVGA OPTIONS REGTBL XALTSEL BIOSDATA CLUTIL FONT OEM EXT ANA_EXT RW_STATE CLVESA".split()


def digest(data):
    return sha256(data).hexdigest()


def get_tool(name, cache, offline):
    spec = TOOLS[name]
    target = cache / name
    if target.exists():
        if digest(target.read_bytes()) != spec["sha256"]:
            raise ValueError(f"Unexpected tool hash: {target}")
        return target
    if offline:
        raise ValueError(f"Tool not cached: {target}; run once without --offline")
    print(f"Downloading {spec['version']}", flush=True)
    with urlopen(spec["url"], timeout=60) as response:
        data = response.read()
    if "member" in spec:
        if digest(data) != spec["archive_sha256"]:
            raise ValueError(f"Unexpected download archive for {name}")
        with ZipFile(io.BytesIO(data)) as archive:
            # Read only the selected executable, never the archive's prebuilt ROMs.
            data = archive.read(spec["member"])
            if "license_member" in spec:
                cache.mkdir(parents=True, exist_ok=True)
                (cache / "DOSBOX-COPYING.txt").write_bytes(archive.read(spec["license_member"]))
    if digest(data) != spec["sha256"]:
        raise ValueError(f"Unexpected executable for {name}")
    cache.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return target


def batch_and_response(variant):
    lines = ["@echo off", "set PATH=C:\\TOOLS", "C:", "cd \\SRC"]
    defines = "/dADAPTER /dANALOG /dNO_EMUL" + (" /dPCI" if variant == "pci" else "")
    for name in CORE + CHIP:
        source = name if name in CORE else "AVGA\\" + name
        lines.extend([
            f"tasm /w0 /Zd /iAVGA /iAVGA\\54XX-046 {defines} "
            f"{source},C:\\OUT\\{name} >> C:\\BUILD.LOG",
            "if errorlevel 1 goto failed",
        ])
    lines.extend([
        "cd \\OUT",
        "link /m /l /noe @LINK.RSP >> C:\\BUILD.LOG",
        # LINK returns 1 for its expected no-stack warning; 2 means a real error.
        "if errorlevel 2 goto failed",
        "exe2bin ROM.EXE ROM.BIN >> C:\\BUILD.LOG",
        "if errorlevel 1 goto failed",
        "copy ROM.BIN PRECHK.BIN > nul",
        "if errorlevel 1 goto failed",
        "chksum ROM.BIN >> C:\\BUILD.LOG",
        "if errorlevel 1 goto failed",
        "echo OK > C:\\SUCCESS.TXT",
        "goto end", ":failed", "echo FAIL > C:\\FAILED.TXT", ":end", "exit",
    ])
    order = ["PROMVGA"] + CHIP + CORE[1:]
    response = " +\r\n".join(name + ".OBJ" for name in order)
    response += "\r\nROM.EXE\r\nROM.MAP\r\n;\r\n"
    return ("\r\n".join(lines) + "\r\n").encode("ascii"), response.encode("ascii")


def compare(image, reference):
    differences = [i for i, (a, b) in enumerate(zip(image, reference)) if a != b]
    size_difference = abs(len(image) - len(reference))
    return {
        "identical": not differences and not size_difference,
        "different_bytes": len(differences) + size_difference,
        "rebuilt_bytes": len(image),
        "reference_bytes": len(reference),
        "rebuilt_sha256": digest(image),
        "reference_sha256": digest(reference),
        "first_differing_offsets": [f"0x{i:04X}" for i in differences[:32]],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("pci", "vlb"), default="pci",
                        help="pci reproduces japan.BIN; vlb builds the original VL/ISA configuration")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--tools-dir", type=Path, default=ROOT / ".tools/original")
    parser.add_argument("--offline", action="store_true", help="Use only already cached, verified tools")
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("Run this recipe with native Windows Python 3.10+")
    manifest = json.loads((ROOT / "src/manifest.json").read_text(encoding="utf-8"))
    if manifest["archive_sha256"] != SOURCE_ARCHIVE_SHA256:
        raise ValueError("Unexpected source archive")
    sources = {}
    for name, expected in manifest["files"].items():
        data = (ROOT / "src/alpine-1.10b" / name).read_bytes()
        if digest(data) != expected:
            raise ValueError(f"Upstream source changed: {name}")
        sources[name] = data
    cache = args.tools_dir.resolve()
    executables = {name: get_tool(name, cache, args.offline) for name in TOOLS}
    default_output = ROOT / "build" if args.variant == "pci" else ROOT / "build/vlb"
    output = (args.output_dir or default_output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix="dos-", dir=output)).resolve()
    if stage.parent != output:
        raise ValueError("Unexpected staging directory")
    for name, data in sources.items():
        target = stage / "SRC" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    for directory in ("TOOLS", "LIB", "OUT"):
        (stage / directory).mkdir()
    # RW_STATE.ASM refers to ../lib/*.inc. Restore the absent layout without
    # modifying any source: the headers are identical copies of archived files.
    for name in ("CONFIG.INC", "BIOSDATA.INC", "ARGFRAME.INC"):
        (stage / "LIB" / name).write_bytes(sources[name])
    (stage / "LIB/OPTIONS.INC").write_bytes(sources["AVGA/OPTIONS.INC"])
    for name, path in executables.items():
        if name != "dosbox-x.exe":
            shutil.copyfile(path, stage / "TOOLS" / name)
    batch, response = batch_and_response(args.variant)
    (stage / "BUILD.BAT").write_bytes(batch)
    (stage / "OUT/LINK.RSP").write_bytes(response)
    config = ("[sdl]\noutput=surface\n[dosbox]\nmemsize=16\n"
              "[cpu]\ncore=normal\ncycles=max\n[mixer]\nnosound=true\n"
              "[autoexec]\nmount c .\nc:\ncall BUILD.BAT\nexit\n")
    (stage / "dosbox.conf").write_text(config, encoding="ascii", newline="\n")
    print(f"Assembling {args.variant.upper()}: 28 pristine modules with TASM, then LINK / EXE2BIN / CHKSUM", flush=True)
    with (stage / "emulator.log").open("wb") as log:
        result = subprocess.run(
            [str(executables["dosbox-x.exe"]), "-silent", "-fastlaunch", "-defaultconf",
             "-conf", "dosbox.conf", "-exit", "-nopromptfolder"],
            cwd=stage, stdout=log, stderr=subprocess.STDOUT,
            timeout=180, creationflags=subprocess.CREATE_NO_WINDOW,
        )
    if result.returncode or not (stage / "SUCCESS.TXT").exists() or (stage / "FAILED.TXT").exists():
        raise RuntimeError(f"DOS build failed; inspect {stage / 'BUILD.LOG'} and emulator.log")
    for name in CORE + CHIP:
        if not (stage / "OUT" / (name + ".OBJ")).is_file():
            raise ValueError(f"Missing newly assembled object: {name}")
    exe = (stage / "OUT/ROM.EXE").read_bytes()
    header = struct.unpack_from("<14H", exe)
    declared_length = (header[2] - 1) * 512 + (header[1] or 512)
    load_image = exe[header[4] * 16:declared_length]
    pre_checksum = (stage / "OUT/PRECHK.BIN").read_bytes()
    image = (stage / "OUT/ROM.BIN").read_bytes()
    if exe[:2] != b"MZ" or header[3] != 0 or pre_checksum != load_image or len(pre_checksum) != 32767:
        raise ValueError("Unexpected EXE2BIN conversion or relocations")
    if len(image) != 32768 or image[:-1] != pre_checksum or sum(image) % 256:
        raise ValueError("Unexpected CHKSUM result")
    if image[:3] != bytes.fromhex("55 AA 40"):
        raise ValueError("Unexpected option-ROM header")
    # Recreate the 64 KiB dump's erased upper half independently of the reference.
    full_dump = image + b"\xff" * 32768
    # Only now read the reference; rom.zip was never mounted in the emulator.
    with ZipFile(ROOT / "rom.zip") as archive:
        reference = archive.read("japan.BIN")
    if digest(reference) != DUMP_SHA256 or digest(reference[:32768]) != IMAGE_SHA256:
        raise ValueError("Unexpected reference dump")
    comparison32 = compare(image, reference[:32768])
    comparison64 = compare(full_dump, reference)
    report = {
        "configuration": "Alpine 1.10B, AVGA/54XX-046, ADAPTER ANALOG NO_EMUL" +
                         (" PCI" if args.variant == "pci" else " (PCI undefined: VL/ISA)"),
        "source_archive_sha256": SOURCE_ARCHIVE_SHA256,
        "source_files_verified": len(sources),
        "source_modifications": [],
        "modules_assembled": len(CORE + CHIP),
        "tools": TOOLS,
        "exe2bin_bytes": len(pre_checksum),
        "exe_relocations": header[3],
        "checksum_byte_appended_by_chksum": f"0x{image[-1]:02X}",
        "header": image[:3].hex(" ").upper(),
        "checksum_mod_256": sum(image) % 256,
        "rom32_vs_japan_first_32k": comparison32,
    }
    if args.variant == "pci":
        report["dump64_vs_complete_japan"] = comparison64
    else:
        report["upstream_reference"] = {
            "member": "AVGA/54XX-046/VGA.BIN",
            "sha256": VLB_SHA256,
            "rebuilt_sha256": digest(image),
            "hash_matches": digest(image) == VLB_SHA256,
        }
    report_data = json.dumps(report, indent=2) + "\n"
    (stage / "comparison.json").write_text(report_data, encoding="utf-8", newline="\n")
    if args.variant == "pci" and (not comparison32["identical"] or not comparison64["identical"]):
        raise ValueError(f"Rebuild differs from japan.BIN; see {stage / 'comparison.json'}")
    if args.variant == "vlb" and digest(image) != VLB_SHA256:
        raise ValueError(f"Rebuild differs from original VL/ISA VGA.BIN; see {stage / 'comparison.json'}")
    (output / f"alpine-1.10b-{args.variant}.bin").write_bytes(image)
    from source_map import build as export_source_map
    export_source_map(stage / 'OUT/ROM.MAP', output / f'alpine-1.10b-{args.variant}.bin', output / 'source-map.json')
    report_name = "comparison.json" if args.variant == "pci" else "vlb-comparison.json"
    log_name = "build-original.log" if args.variant == "pci" else "build-vlb.log"
    (output / report_name).write_text(report_data, encoding="utf-8", newline="\n")
    shutil.copyfile(stage / "BUILD.LOG", output / log_name)
    print(f"32 KiB ROM: {digest(image)}")
    if args.variant == "pci":
        (output / "japan-rebuilt.bin").write_bytes(full_dump)
        print(f"64 KiB dump: {digest(full_dump)}")
        print("PASS: both byte comparisons are identical (0 differing bytes)")
    else:
        print("PASS: SHA-256 matches the original VL/ISA VGA.BIN")
        print(f"VLB vs PCI japan.BIN first 32 KiB: {comparison32['different_bytes']} differing bytes")
    print(f"Results: {output}")
    print(f"Pristine sources, commands, objects, map and logs: {stage}")


if __name__ == "__main__":
    main()
