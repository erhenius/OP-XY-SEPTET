# Build Septet from source

> For current development, use the [SDK 2 checks on main](../README.md). The packaging and device instructions below refer to earlier releases. For the 1.46 build, start from the [matching source](https://github.com/erhenius/OP-XY-SEPTET/tree/2f7fff7f2b9e3b97d5913ee0f9617635263f46d0).

The root `machine-bundle.json` is TE Builder’s build recipe. It points to `septet/`, pins the Open-XY commit and lists the required SDK patches in order with SHA-256 digests. This branch targets SDK 1.46. Verify the source candidate separately from the prior release.

## Standalone Open-XY build

Use Git, a Python version supported by the pinned Open-XY SDK, an Open-XY Blackfin toolchain for your host, and your own compatible OS 1.2.1 `os.ldr`. Keep the firmware and generated device files private.

Run these commands from the Septet checkout. Use a fresh SDK directory for this build.

```sh
septet_dir="$PWD"
sdk_dir="$septet_dir/../open-xy-septet-sdk"
git clone https://github.com/etcetc000/open-xy.git "$sdk_dir"
git -C "$sdk_dir" checkout --detach 2c4c7f426c7e9ca7e0c123f6551c1a3f0d4053ae

python3 - "$sdk_dir" <<'PY'
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sdk = Path(sys.argv[1])
manifest = json.loads(Path("machine-bundle.json").read_text())
for patch in manifest["patches"]:
    path = Path(patch["path"]).resolve()
    if hashlib.sha256(path.read_bytes()).hexdigest() != patch["sha256"]:
        raise SystemExit(f"Patch checksum failed for {path.name}")
    subprocess.run(["git", "-C", str(sdk), "apply", "--whitespace=nowarn", str(path)], check=True)
PY
```

From the patched SDK directory, fetch the pinned toolchain and build. Set `stock_os` to the absolute path of your local firmware image.

```sh
stock_os="/absolute/path/to/os.ldr"
cd "$sdk_dir"
python3 sdk.py toolchain fetch
python3 sdk.py build --machine "$septet_dir/septet" --stock-os "$stock_os" \
  --profiling off --out "$septet_dir/../septet-build-0.1.2"
```

If you already have a supported toolchain, pass its bundle directory with `--compiler` and its `bin` directory with `--toolchain` to the build command. Consult [Open-XY’s pinned toolchain documentation](https://github.com/etcetc000/open-xy/blob/2c4c7f426c7e9ca7e0c123f6551c1a3f0d4053ae/docs/toolchain.md) for host support.

## Verify and package

From the Septet checkout, with `sdk_dir` set as above, run the host DSP and graph tests and check the candidate ZIP. The optional second command tests a checkout with both filters. The syntax check needs a host C++ compiler with 32-bit support. Omit `--cxx c++` to check the catalog and records alone.

```sh
python3 tools/check_sdk.py "$sdk_dir" --cxx c++
# Optional, with the Trine candidate in the adjacent directory
python3 tools/check_sdk.py "$sdk_dir" --trine ../OP-XY-TRINE --cxx c++
c++ -std=c++11 -O2 -Iseptet -I"$sdk_dir/sdk/include" tests/host.cpp -o /tmp/septet-host
/tmp/septet-host
python3 tools/package_manager.py
python3 tools/package_manager.py --check
```

Run `python3 tools/package_manager.py` to regenerate the ZIP. The scripts in `tools/` also regenerate the checked-in coefficient, response and display assets.
