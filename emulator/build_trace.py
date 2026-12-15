"""Build a pinned 86Box 6.0 with a narrow, read-only ROM I/O observer (Linux)."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import urllib.request

REV = '4fef696a4eead1d55a28d6ac0e5bd2864e5454da'
ARCHIVE_SHA = 'e9717e0644adbf2680bce32b00e763da9fba33eb0d4ef2f4fccdf8d62db4d040'
URL = 'https://codeload.github.com/86Box/86Box/tar.gz/' + REV
HOOK = r'''
/* MK-543xVL observer: does not alter guest values or device dispatch. */
static void mk543x_trace(int write, int width, uint16_t port, uint32_t value)
{
    static FILE *trace;
    static int tried, stopped;
    if (stopped) return;
    if (!tried) {
        const char *path = getenv("MK543X_TRACE");
        tried = 1;
        if (path && *path) trace = fopen(path, "w");
        if (trace) fprintf(trace, "MK543X_IO,1\n");
    }
    if (!trace) return;
    /* The isolated DOS runner emits this marker before its REGS capture. */
    if (write && width == 1 && port == 0xe9 && value == 0x19) {
        fprintf(trace, "END,DOS_MARKER\n");
        fclose(trace); trace = NULL; stopped = 1;
        return;
    }
    if (CS != 0xc000) return;
    if (!((port >= 0x3b0 && port <= 0x3df) || port == 0x46e8 ||
          port == 0x102 || port == 0x100)) return;
    fprintf(trace, "IO,%c,%d,%04X,%04X,%04X,%04X,%08X\n",
            write ? 'W' : 'R', width, CS, cpu_state.oldpc & 0xffff,
            cpu_state.pc & 0xffff, port, value);
    fflush(trace);
}
'''


def patch_io(text):
    if 'mk543x_trace' in text:
        raise ValueError('Observer already installed')
    text = text.replace('#define NPORTS 65536', HOOK + '\n#define NPORTS 65536', 1)
    for op, write in [('in', 0), ('out', 1)]:
        for suffix, width in [('b', 1), ('w', 2), ('l', 4)]:
            pattern = r'(?m)^(    io_log\(".*' + (op + ' ' if op == 'in' else op) + suffix + r'\(.*;)$'
            call = f'    mk543x_trace({write}, {width}, port, {"val" if write else "ret"});'
            text, n = re.subn(pattern, lambda m: call + '\n' + m[1], text)
            if n != 1:
                raise ValueError('Pinned I/O anchor changed: ' + op + suffix)
    return text


def build(cache, archive=None, offline=False):
    cache.mkdir(parents=True, exist_ok=True)
    archive = archive or cache / '86box-source.tar.gz'
    if not archive.exists():
        if offline:
            raise FileNotFoundError(archive)
        with urllib.request.urlopen(URL, timeout=90) as r:
            archive.write_bytes(r.read())
    if sha256(archive.read_bytes()).hexdigest() != ARCHIVE_SHA:
        raise ValueError('86Box source archive hash mismatch')
    source = cache / ('86Box-' + REV)
    if not source.exists():
        with tarfile.open(archive) as t:
            t.extractall(cache, filter='data')
    # Regenerate only io.c from the verified archive, including on rebuild.
    with tarfile.open(archive) as t:
        original = t.extractfile('86Box-' + REV + '/src/io.c').read().decode()
    patched = patch_io(original)
    (source / 'src/io.c').write_text(patched, encoding='utf8', newline='\n')
    out = cache / 'build'
    flags = ['-G', 'Ninja', '-DCMAKE_BUILD_TYPE=Release', '-DQT=OFF',
             '-DDYNAREC=OFF', '-DRELEASE=ON', '-DDISCORD=OFF',
             '-DFLUIDSYNTH=OFF', '-DRTMIDI=OFF', '-DMUNT=OFF',
             '-DSOUNDCANVAS=OFF', '-DOPENAL=ON', '-DCMAKE_POLICY_VERSION_MINIMUM=3.5']
    subprocess.run(['cmake', '-S', str(source), '-B', str(out), *flags], check=True)
    subprocess.run(['cmake', '--build', str(out), '--parallel', '4'], check=True)
    binary = out / 'src/86Box'
    if not binary.exists():
        raise FileNotFoundError(binary)
    result = {'source_commit': REV, 'archive_sha256': ARCHIVE_SHA,
              'observer_source_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
              'io_original_sha256': sha256(original.encode()).hexdigest(),
              'io_patched_sha256': sha256(patched.encode()).hexdigest(),
              'binary_sha256': sha256(binary.read_bytes()).hexdigest(),
              'binary': str(binary), 'cmake_flags': flags,
              'compiler': subprocess.check_output(['cc', '--version'], text=True).splitlines()[0],
              'emulator_timing_is_hardware_timing': False}
    (cache / 'trace-build.json').write_text(json.dumps(result, indent=2) + '\n')
    print('Built trace-only emulator:', binary, flush=True)
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache', type=Path, default=Path.home()/'.cache/543xvl-trace')
    p.add_argument('--archive', type=Path)
    p.add_argument('--offline', action='store_true')
    a = p.parse_args()
    if os.name != 'posix':
        p.error('Use Linux or WSL; the regular Windows emulator is unchanged')
    build(a.cache.resolve(), a.archive, a.offline)
