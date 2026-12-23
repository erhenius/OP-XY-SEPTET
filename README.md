# Septet

> **SDK 2 on main** · [Open-XY SDK 2 · 387f6132](https://github.com/etcetc000/open-xy/commit/387f61321ff725949a370529003f1bffd57339d8) · [SDK 1.46 source](https://github.com/erhenius/OP-XY-SEPTET/tree/2f7fff7f2b9e3b97d5913ee0f9617635263f46d0)
>
> The instrument filter needs the M3 filter adapter shared with Trine. The generic effect entry passes audio through. The separate filter test covers the actual seven-band DSP and response display. Check M3 selection, stereo response and saved settings on the device.
>
> The preview and a separate filter test passed, including 126 swept response comparisons. The saved-control comparison passed. Hardware validation is pending. Use the linked SDK 1.46 revision for older packages and instructions.

### Check the SDK 2 source

Use the pinned Open-XY checkout in a sibling folder named `open-xy`. From this repository's root, run the following host checks.

```sh
python3.12 ../open-xy/sdk.py test --no-cpu --machine septet
c++ -std=c++17 -DOPXY_SDK_V2 -Iseptet -I../open-xy/sdk/include -O2 tests/host.cpp -o /tmp/septet-host
/tmp/septet-host
```

---

Septet is a seven-band stereo graphic EQ for an OP-XY instrument track. It runs once on the track sum and follows the M3 filter switch. Septet 0.1.2 targets OP-XY OS 1.2.1.

![Septet M3 showcase showing gain edits, bank switching, the K4 sweep, and the K3 reset](docs/Septet-Showcase.gif)

*Rendered from Septet’s M3 artwork and response code.*

## Legacy SDK 1.46 source

**[Download the SDK 1.46 source ZIP](https://github.com/erhenius/OP-XY-SEPTET/raw/2f7fff7f2b9e3b97d5913ee0f9617635263f46d0/release/Septet-0.1.2-SDK1.46.zip)** · [Open-XY v0.0.8.5](https://github.com/etcetc000/open-xy/tree/v0.0.8.5) · OP-XY OS 1.2.1

The host checks passed. The Linux Blackfin development build matched a fresh rebuild. Hardware testing is pending. This package contains source code. Supply your own stock OS for the build.

The legacy package pins [Open-XY 0.0.8.5](https://github.com/etcetc000/open-xy/tree/v0.0.8.5) at `2c4c7f42`. Trine and Septet use the same [instrument filter patch](integration/sdk-1.46/instrument-filters.patch). Apply it once for a combined checkout. Trine uses filter 11 and Septet uses filter 7 in the default layout. Each reserves 768 bytes in the project companion. The host checks cover the menu, display allocation, generated adapters and DSP. Project copy and reopen, step locks, drum routing and on-device timing still need verification on this revision. The earlier archives and collection results refer to their original SDKs.

**Earlier SDK 1.42 collection.** The Open-XY 0.0.8 collection for OP-XY OS 1.2.1 includes Septet as `septet`. A fresh build reproduced the baseline firmware digest. For a standalone build, use this repository’s documented SDK requirements. [Collection build and verification](https://github.com/erhenius/OP-XY-Mic-Trigger/blob/c6eddfa88a5ca1095d13f3c20a773ff55aa68e36/docs/BUILDING.md#sdk-142-collection-build)

## Install the earlier SDK 1.17 release

1. In **TE Builder**, choose **File → Import Machine ZIP…** and open **Septet-0.1.2.zip**.
2. Queue **Septet 0.1.2** in **Available**, then build and stage for your XY.
3. On the XY, choose **septet** in the instrument filter picker and open M3.

See [Building from source](docs/BUILDING.md) for the standalone Open-XY build and the exact SDK revision.

## Controls

| M3 control | Main | Second bank |
|---|---|---|
| K1 turn | 80 Hz low shelf | 640 Hz bell |
| K2 turn | 160 Hz bell | 1.25 kHz bell |
| K3 turn | 320 Hz bell | 2.5 kHz bell |
| K4 turn | Mode sweep | 8 kHz high shelf |
| K2 press | Open second bank | Return to main |
| K3 press | Reset all seven bands to 0 dB | Reset all seven bands to 0 dB |
| K4 press | Cycle mode | Stock behavior |

All bands start at 0 dB and cover ±12 dB. Main controls use the stock four filter parameter words for sequencing and Morph. The four upper gains and mode are stored per track and pattern in the project's .oxy companion. Keep the companion with the .xy file.

For ordinary stereo EQ, use Series / Parallel with main-bank K4 fully left (the default). Each band at 0 dB drops out of the EQ. Turn K4 right to blend from a cascade to independent corrections. Correction Solo removes progressively more of the dry signal. At full sweep, a flat EQ in Correction Solo produces silence. Mid / Side runs from mid only through full stereo to side only. The white curve shows mid on the left half of the sweep and side on the right. The thinner gray curve shows the other channel. At center the responses coincide.

The outer bands use first-order shelves. The five bells use a three-product recurrence. Series and Parallel endpoints skip the routing multiply, and settled controls skip ramp work. The display response is generated from the DSP coefficients.

The main and second bank share the M3 display. Each dot shows its band’s gain from −12 to +12 dB. A hollow dot on the horizontal dotted line marks exactly 0 dB. Filled dots show cuts and boosts. Red outlines mark the bands assigned to the current bank. The response curve includes the combined effect of the bands and routing. The lower-left icon identifies the routing mode. A red dot immediately to its left indicates that K4 controls the sweep. Switching to the second bank hides the dot and assigns K4 to the 8 kHz shelf. The slider and its proximity-lit endpoint symbols show the sweep in either bank. The second bank dims its handle. The graph uses closed SVG contours and updates when the displayed gain or sweep changes.

## Compatibility

The SDK 1.46 port includes the shared filter integration. Morph and Trine are optional. The following compatibility notes refer to the earlier release. Morph gui2d22 can address the four main filter parameters and displays Septet with its generic filter HUD. Septet supports layouts with Grainfield, including ones where Grainfield already occupies effect slot 8.

Septet 0.1.2 adds a stereo track insert for drum filter selection. Its seven-band EQ still runs once on the track sum. See [LICENSE](LICENSE) and [component licenses](LICENSES/) for redistribution terms.
