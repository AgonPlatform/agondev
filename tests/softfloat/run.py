"""Build and run against a private MOS SD card."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from vectors import generate

root = Path(__file__).resolve().parents[2]
os.environ["PATH"] = str(root / "release/bin") + os.pathsep + os.environ["PATH"]
cli = Path(os.environ["EM"]) / "agon-cli-emulator" if "EM" in os.environ else Path(shutil.which("agon-cli-emulator") or "agon-cli-emulator")
mos = Path(os.getenv("MOS", cli.parent / "firmware/mos_platform.bin"))
with tempfile.TemporaryDirectory() as tmp:
    card = Path(tmp)
    shutil.copytree(root / "tests/softfloat/src", card / "src")
    generate(card / "src/vectors.inc")
    shutil.copy(root / "tests/softfloat/Makefile", card)
    subprocess.run(["make", "-s"], cwd=card, check=True)
    (card / "bin/autoexec.txt").write_text("test\n")
    with subprocess.Popen([cli, "-u", "--mos", mos, "--sdcard", card / "bin"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT) as proc:
        try:
            output = proc.communicate(timeout=4)[0]
        except subprocess.TimeoutExpired:
            proc.kill()
            output = proc.communicate()[0]
    print(output.decode(errors="replace"))
    raise SystemExit(0 if b"VECTORS_DONE" in output and b"SF_PASS" in output and b"FAIL" not in output else 1)
