# Pixelcanvas Strokes for CodefyUI

Trace an image once, inspect its path IDs, and recolor or move just the strokes you choose. The intermediate drawing is a portable JSON string, not a filename or a reference to a running project. This **offline** pack also includes a procedural scene generator and a photo-region recolor tool. The eight nodes run on CPU without model weights, network calls, credentials, or shell commands.

## Install for CodefyUI 3.5.0

This is a **third-party** CodefyUI plugin (MIT), not a built-in pack or an official catalog entry. Its manifest is at the root of **this repository**. The separate [Pixelcanvas engine](https://github.com/treeleaves30760/pixelcanvas) supplies the drawing algorithms. No sibling checkout, GPU, provider account or extra host capability is required to run the installed pack.

**1. Install the matching engine.** Stop your host and use its backend Python, not a global interpreter. The public `pixelcanvas==0.8.0` wheel and older development snapshots predate these APIs. Source snapshots can report that same version; `--reinstall-package pixelcanvas` replaces this distribution specifically, without requesting a reinstall or upgrade of all backend dependencies. Both installation recipes require CodefyUI 3.5.0 with `backend/.venv` already provisioned, `uv`, Git, and network access for installation.

POSIX shell (macOS/Linux):

```sh
cd /path/to/CodefyUI
export CDU="$PWD"
export CORE_SHA=8a5ed410d86a32cab3b02eafb1645888f962bea0
uv pip install --python "$CDU/backend/.venv/bin/python" --reinstall-package pixelcanvas \
  "pixelcanvas @ git+https://github.com/treeleaves30760/pixelcanvas.git@$CORE_SHA"
"$CDU/backend/.venv/bin/python" -c 'from pixelcanvas.stroke_flow import trace_paths, edit_paths, render_paths; from pixelcanvas.stroke_sculpt import select_mask, bend_paths, split_path; from pixelcanvas.stroke_pick import nearest_paths'
```

PowerShell (Windows), from the CodefyUI checkout root:

```powershell
$CoreSha = '8a5ed410d86a32cab3b02eafb1645888f962bea0'
uv pip install --python .\backend\.venv\Scripts\python.exe --reinstall-package pixelcanvas "pixelcanvas @ git+https://github.com/treeleaves30760/pixelcanvas.git@$CoreSha"
& .\backend\.venv\Scripts\python.exe -c 'from pixelcanvas.stroke_flow import trace_paths, edit_paths, render_paths; from pixelcanvas.stroke_sculpt import select_mask, bend_paths, split_path; from pixelcanvas.stroke_pick import nearest_paths'
```

**2. Install one copy of the pack.** The stable manifest ID is `pixelcanvas`, including when installed from an older monorepo checkout. Check `./cdui plugin list` first. If the old pack is installed, uninstall it (`./cdui plugin uninstall pixelcanvas`), or `unlink` a development link, before switching sources. Do not install into `custom_nodes` as a second copy.

Once the reviewed pack ref is published, the stock CLI accepts this source (replace the tag by a full **pack** commit SHA to pin exact contents):

```sh
./cdui plugin install treeleaves30760/codefyui-pixelcanvas@v0.1.0
./cdui plugin info pixelcanvas
```

PowerShell equivalent:

```powershell
& .\cdui.cmd plugin install 'treeleaves30760/codefyui-pixelcanvas@v0.1.0'
& .\cdui.cmd plugin info pixelcanvas
```

For a local checkout **instead**, run `./cdui plugin install /absolute/path/to/codefyui-pixelcanvas`. Keep the same user-data directory as the host that will run the graph. The installer reviews the source and scans its Python before loading the pack. This manifest declares **zero** capabilities and no `allowed_modules`: no `--trust-author` or `--accept-capabilities` is necessary. Start the host after installation.

**Plugin Center alternative:** after installing the engine, open **Custom & Plugins → Plugin Center → Install from a source**, enter the same `owner/repo@ref` or the pack checkout's absolute path, then **Review → Install**. You do not need both the CLI and UI installs.

After an exact backend `uv sync` or rebuild, reinstall the pinned engine: it is not a host lockfile dependency. Uninstalling the pack does not remove the Python engine.

## First run: edit a digit

Choose **Templates → Template Gallery**, select **Re-ink the upper half of a digit**, then **Open in new tab**. Alternatively, import its [graph.json](examples/Pixelcanvas/Ink-Edit/graph.json). Run it on CPU. `ImageReader` reads `test_digit.png`, the 28×28 digit shipped in CodefyUI 3.5.0's `backend/data/images`, and resizes it to 128×128. The graph selects the paths anchored in the top half and changes them to red. `Print` lists their IDs, `Visualize` previews the drawing, and `ImageWriter` writes `output/pixelcanvas/ink-edit.png` under the host's data root. Change the writer's filename before rerunning to keep both versions.

```text
ImageReader.image → TraceStrokes.image
                       ├ document → InspectStrokes.document → report → Print.value
                       └ document → EditStrokes.document → document → RenderStrokes.document
                                                                        ├ image → Visualize.data
                                                                        └ image → ImageWriter.image
```

To edit just one stroke, run the example, copy an ID from **Upper-half path IDs** in the log, switch `EditStrokes.selection` to `ids`, and paste it into `ids`. Set `operation` to `resize widths` and `width_scale` to `2`. To keep the source pixels beneath the ink, also wire `ImageReader.image` to `RenderStrokes.background`. Trace IDs refer to this drawing: inspect again after changing the source or trace settings.

### Other ready-to-import graphs

For either mug example, use the upstream `mug.jpg` (SHA-256 `66ac20bea749a16e7e1f1b542ecb91cba9c64c378cfbd33d83172bd7aba8943c`). The graph reads the uploaded basename; this pack does not resolve paths into an engine source tree.

| Goal | Example | What to change |
| --- | --- | --- |
| Generate an offline illustration from scratch | [Night Corridor: from scene to ink study](examples/Pixelcanvas/Generate-Scene/graph.json) | Switch `kit`, `time` or camera `framing`. Compare the scene and the ink preview. See [Generate Scene](docs/GenerateScene.md). |
| Edit a portable drawing without the source image | [Edit one path from portable JSON](examples/Pixelcanvas/Edit-Portable-JSON/graph.json) | `TextInput.value` holds a two-path drawing. Edit translates `sun` while `ridge` stays put. Replace the value with JSON from a Pixelcanvas `strokes trace` command. |
| Cut a connected line and edit only its second part | [Split one stroke](examples/Pixelcanvas/Split-One-Stroke/graph.json) | Start with the embedded drawing. Split the path, then use its new suffix ID as the target of the next edit. |
| Recolor an area of a photo rather than its lines | [Swap a mug's glaze](examples/Pixelcanvas/Recolor-Region/graph.json) | Download the [upstream mug.jpg fixture](https://raw.githubusercontent.com/treeleaves30760/pixelcanvas/8a5ed410d86a32cab3b02eafb1645888f962bea0/examples/stroke-flow/mug.jpg) and select the uploaded file in `ImageReader`. The example changes the glaze to violet and previews the binary mask. For another picture, choose a new seed and tolerance. |
| Keep the mug linework but change just the glaze strokes | [Re-ink only the mug's glaze lines](examples/Pixelcanvas/Glaze-Linework/graph.json) | Upload the same `mug.jpg`. `TraceStrokes` traces the original while `RecolorRegion.mask` drives `EditStrokes.mask`. Compare the two thumbnails; `ImageWriter` saves the full-size edited drawing at `output/pixelcanvas/glaze-linework.png`. Change the writer path to keep another version. |

**Thumbnails vs. saved images:** `AdaptiveAvgPool2d` feeds `Visualize` 96×60 thumbnails of the corridor scene and ink, and a 96×96 thumbnail of the recolored mug. This keeps the Execution Log previews small without resizing the `ImageWriter` input. To inspect fine detail, open `output/pixelcanvas/night-corridor-ink.png` (288×180) or `output/pixelcanvas/region-after.png` (512×512) under the host data root. The mug's binary mask goes directly to its own `Visualize`.

Already using a **text-to-image** node? Connect its RGB `IMAGE` output to `pixelcanvas:TraceStrokes.image`, or read a previously saved result using `ImageReader` so repeated edits don't run generation again. None of these offline examples requires a provider.

### Return the whole drawing to another tool

The Inspector shows a summary; long strings in its preview may be shortened. To get the actual document, work on a copy of your **offline** graph. Connect `EditStrokes.document` (or `TraceStrokes.document` for the original) to the stock `GraphOutput.value`; set its `name` to `drawing`. Save the graph under a new name. A client using CodefyUI's normal authenticated graph-as-a-function API can check `GET /api/graph/contract/{name}`, then call `POST /api/graph/run/{name}` with `{"inputs":{},"device":"cpu"}` for a graph without required inputs. On success, save the returned `outputs.drawing` **string itself** to a new `.json` file, not the surrounding HTTP response or the inspection report. Using the same backend Python as above, `python -m pixelcanvas strokes render drawing.json --out replay.png` should work with no original photo. Calling this endpoint **runs** the graph; replace any paid generator with an approved saved image before doing so.

## Node reference

Use the qualified IDs below in saved graphs. All `document` inputs and outputs are **STRING** ports carrying `pixelcanvas.stroke-paths` v1 JSON. IDs, paint order, geometry, per-vertex diameters, colors and hidden state survive transport through a graph. Do not wire an inspection report into a document port.

| Node | Ports | Controls |
| --- | --- | --- |
| `pixelcanvas:TraceStrokes` | `image` IMAGE → `document` | `max_paths`: 1–4096 (default 1000). A blank image yields an empty drawing with the original dimensions. |
| `pixelcanvas:InspectStrokes` | `document` → `report` STRING | `selection`, `offset`, `limit` (1–100). The JSON summary gives width, height, total/selected counts, and a page in paint order, including hidden paths. Each record includes `id`, `anchor_px` (x,y halfway along the line, rounded to 0.001 px), centerline `bounds_px`, `width_range_px`, point count, color and visibility. |
| `pixelcanvas:EditStrokes` | `document`, optional `mask` IMAGE → new `document` | `selection` plus one `operation`: `recolor` (`color`), `resize widths` (`width_scale`), `translate` or `bend` (`dx`,`dy` in pixels), `hide`, `show`, `delete`. Chain edits or branch the document to retain the original. |
| `pixelcanvas:PickStroke` | `document` → `report` STRING, `path_id` STRING, `at` SCALAR | Query `x`, `y` and `radius` in source pixels for nearby centerlines. Read the nearest-first candidate report. A miss returns empty `path_id` and zero `at`. For a hit with `can_split: false`, `path_id` stays the closest ID and the `at` output is zero; the report keeps the measured fraction. Do not split an endpoint or a dot. |
| `pixelcanvas:SplitStroke` | `document`, optional `path_id` STRING and `at` SCALAR → new `document` | Use one inspected ID and a fraction strictly between 0 and 1 measured along the stroke length, or wire `PickStroke.path_id` and `PickStroke.at` into the corresponding inputs. Set `new_id` to a fresh ID. The prefix retains its ID; use `new_id` to edit the suffix separately. |
| `pixelcanvas:RenderStrokes` | `document`, optional `background` IMAGE → `image` IMAGE | `paper` (`#rrggbb`, white by default); a wired background takes its place and must match the document size. |
| `pixelcanvas:GenerateScene` | no input → `image` IMAGE | Draw one of the scene kits with chosen lighting, perspective and dimensions. No reference, credentials, or prompt required. |
| `pixelcanvas:RecolorRegion` | `image` IMAGE → `image`, `mask` IMAGE | Pick `seed_x`, `seed_y` in **0–1000**, target color, Lab `tolerance`, and `contiguous`. The mask is one channel, 1 where selected. |

**Stroke selections** are `all`, `ids` (comma-separated IDs), or `box` (`x0,y0,x1,y1` in source **pixels**, x right/y down). A box selects whole paths by their current anchor, inclusive at the top/left, exclusive at the bottom/right. It does not clip strokes or select the underlying pixels. Translations and diameters also use pixels. These units differ from RecolorRegion's seed controls.

**Masked edits:** Wire a segmentation or `RecolorRegion.mask` into `EditStrokes.mask` with `selection=all`, or combine it with `ids` or `box` to narrow the edit. The mask must be a one-channel IMAGE, `1,H,W` or `1,1,H,W`, at the exact document size. No RGB, rescaling or byte conversion: true or a finite normalized float **≥ 0.5** selects. Edit tests the pixel at `[floor(y),floor(x)]` of the current half-length anchor (off-canvas misses), changes the whole matching stroke and leaves all other records intact. An all-black mask changes nothing.

**Bow a line:** Inspect the drawing, set `selection=ids` to one reported ID, choose `operation=bend`, `dx=0`, `dy=-8`. Render to see its middle move up eight source pixels without shifting either end. Like ComfyUI's `move_x`/`move_y`, `dx`/`dy` run `bend_paths(doc, ids=..., delta=(dx,dy))`, centered at half length (`at=.5`) with `radius=.3` of path length on either side. Disconnect the mask to select from anywhere in the drawing.

**Images:** consume dense Torch `C,H,W` or `1,C,H,W`, with 1, 3 or 4 channels. Float inputs must be finite in `[0,1]`; `uint8` inputs use `[0,255]`. Grayscale is repeated, RGBA is composited onto white. Image dimensions are checked before copying to CPU: at most 4096 per side and 4,194,304 pixels. The stroke engine validates documents (8 MiB JSON limit) and bounds path count, points and render work. Rendered images are contiguous RGB float32 `3,H,W` in `[0,1]`. Multiple images in one batch are rejected rather than silently dropping all but the first.

**Agent skill:** enabling the pack exposes [edit-pixelcanvas-strokes](skills/edit-pixelcanvas-strokes/SKILL.md) under `plugin:pixelcanvas` in CodefyUI's skill catalog. If Graph Copilot is installed, select `/edit-pixelcanvas-strokes` to guide inspection and selective edits. Manual graph execution does not require a Copilot or any LLM provider.

## Isolated development verification

From this pack checkout, use a disposable CodefyUI checkout with its own venv and data directory. In a POSIX shell with Git and uv:

```sh
(
set -eu
PACK="$PWD"
trial=$(mktemp -d)
git clone --depth 1 --branch 3.5.0 https://github.com/CodefyUI/CodefyUI.git "$trial/host"
cd "$trial/host"
export CODEFYUI_USER_DATA_DIR="$trial/user" CODEFYUI_PORT=19643  # use an unused local port
(cd backend && uv sync --frozen --extra dev --python 3.11)
uv pip install --python backend/.venv/bin/python --reinstall-package pixelcanvas \
  'pixelcanvas @ git+https://github.com/treeleaves30760/pixelcanvas.git@8a5ed410d86a32cab3b02eafb1645888f962bea0'
./cdui plugin install "$PACK"
installed="$CODEFYUI_USER_DATA_DIR/plugins/pixelcanvas"
(cd backend && .venv/bin/python -B -m pytest -q -p no:cacheprovider "$installed/tests")
backend/.venv/bin/python -B backend/run_graph.py "$installed/examples/Pixelcanvas/Ink-Edit/graph.json"
)
```

The trial needs no server or GUI. `ink-edit.png` is written under the disposable backend's `data/output/pixelcanvas/`.

The graph executes the host's `ImageReader`, qualified plugin nodes, `Print`, `Visualize` and `ImageWriter`. Tests load all six examples through the installed gallery and validate them, resolve the installed nodes from the real registry, compare document bytes and rendered pixels with `pixelcanvas.stroke_flow`, and check tensor layouts, selection errors, immutable edits and size guards. No host source patches, plugin links, or import-validator exceptions are required.

License: [MIT](LICENSE) (SPDX-License-Identifier: MIT).
