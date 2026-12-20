"""Check the patched SDK's Septet menu, artwork and generated records without a stock OS."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("sdk", type=Path)
parser.add_argument("--trine", type=Path, help="Also include a Trine checkout")
parser.add_argument("--cxx", help="Optional host compiler with 32-bit syntax support")
args = parser.parse_args()
sdk = args.sdk.resolve()
sys.path.insert(0, str(sdk))
from tooling import adapters, machines, native, records
from tooling.formats import require

sources = [root / "septet"]
layout = None
expected = {"septet": 7}
if args.trine:
    sources.append(args.trine.resolve() / "m3probe")
    layout = machines.read_layout(args.trine / "probe-layout.json")
    expected["trine"] = 11
entries = machines.read_collection(extra=sources)
profile, items, _ = native.configuration(entries, layout=layout)
native.check_sources(items)
services = native.selected_services(profile, items)
native.check_companion_room(items, services)
units = native.plan(items, profile)
require(sum(name == "sdk/septet_sum_hook.o" for name, _, _ in units) == 1, "Missing or duplicate mixer unit")
pages = [profile["septet_page"], *profile.get("m3_display_pages", {}).values()]
require(len(set(pages)) == 1 + 2 * bool(args.trine), "Overlapping filter screens")
require(set(pages).isdisjoint(m.identity["page"] for m in items), "Filter screen overlaps a machine")
source = (sdk / "profiles/opxy-1.2.1/content/op1_factory.json").read_bytes()
assets = native.prepare_assets(source, profile, items)
before = json.loads(source)
menu = json.loads(assets["content/op1_factory.json"])
rows = menu["filter_types"][len(before["filter_types"]):]
require(len(rows) == len(expected) and {r["type"]: r["id"] for r in rows} == expected,
        "Unexpected instrument filter IDs")
require(menu == dict(before, filter_types=before["filter_types"] + rows), "Unexpected catalog changes")
require(assets["content/display/septet.svg"] == (root / "septet/septet.svg").read_bytes(),
        "Missing or changed Septet artwork")

with tempfile.TemporaryDirectory() as tmp:
    for m in items:
        directory = Path(tmp) / m.id
        directory.mkdir()
        unit = adapters.generate_registration(directory, m)
        carrier = adapters.generate_fx_object(directory, m)
        record = records.generate(directory, m)
        screen = "sept_setup_register" if m.id == "septet" else "m3_setup_register"
        require(screen in record.read_text() and m.prefix + "_fx_register" in record.read_text(),
                "Missing startup registration for " + m.id)
        require(m.dry_parameter is None and m.dry_level == 0x7fffffff and
                "send_fade::dry(self, 0x7fffffff)" in carrier.read_text(), "Unexpected dry level")
        if args.cxx:
            flags = [args.cxx, "-m32", "-std=c++17", "-ffreestanding", "-fsyntax-only"]
            subprocess.run([*flags, *native.own_unit_defines(m),
                            *["-I" + str(p) for p in native.includes(m)], unit, carrier, record],
                           cwd=sdk, check=True)
    if args.cxx:
        platform = sdk / "sdk/platform/opxy-1.2.1"
        subprocess.run([*flags, *native.sdk_unit_defines(profile, items),
                        *["-I" + str(p) for p in native.includes()],
                        adapters.generate_screen_order(tmp), platform / "project_companion.cpp",
                        platform / "drum_send.cpp", platform / "synth_controls.cpp"], cwd=sdk, check=True)
print("PASS", expected, "display pages", pages, "and generated SDK records")
