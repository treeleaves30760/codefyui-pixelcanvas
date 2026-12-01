# Pixelcanvas Strokes for CodefyUI

Trace an image once, inspect its path IDs, and recolor or move just the strokes you choose. The intermediate drawing is a portable JSON string, not a filename or a reference to a running project. The pack also includes a procedural scene generator and a photo-region recolor tool. These eight nodes run on CPU without model weights, network calls, credentials, or shell commands. A ninth node, `pixelcanvas:GenerateImage`, is an **opt-in, paid** OpenAI image source: it never sends a request unless the worker has `PIXELCANVAS_OPENAI_IMAGE_KEY` set **and** you switch on `allow_paid_request` (see [Opt-in paid image generation](#opt-in-paid-image-generation)).

This repository is the home of the PixelCanvas CodefyUI nodes; it absorbed the former `codefyui-pixelcanvas-openai` pack. The drawing engine is the [PixelCanvas core](https://github.com/treeleaves30760/pixelcanvas) (also the Claude Code / Codex / agy plugin); the ComfyUI nodes live in [ComfyUI-PixelCanvas](https://github.com/treeleaves30760/ComfyUI-PixelCanvas).

## Install for CodefyUI 3.5.0

This is a **third-party** CodefyUI plugin (MIT), not a built-in pack or an official catalog entry. Its manifest is at the root of **this repository**. The separate [Pixelcanvas engine](https://github.com/treeleaves30760/pixelcanvas) supplies the drawing algorithms. No sibling checkout, GPU or provider account is required to run the offline nodes.

**1. Install the matching engine.** Stop your host and use its backend Python, not a global interpreter. The public `pixelcanvas==0.8.0` wheel and older development snapshots predate these APIs. Source snapshots can report that same version; `--reinstall-package pixelcanvas` replaces this distribution specifically, without requesting a reinstall or upgrade of all backend dependencies. Both installation recipes require CodefyUI 3.5.0 with `backend/.venv` already provisioned, `uv`, Git, and network access for installation.

POSIX shell (macOS/Linux):

```sh
cd /path/to/CodefyUI
export CDU="$PWD"
export CORE_SHA=e7123f7d8760fe0ad78d7b0071f413210173c40e
uv pip install --python "$CDU/backend/.venv/bin/python" --reinstall-package pixelcanvas \
  "pixelcanvas @ git+https://github.com/treeleaves30760/pixelcanvas.git@$CORE_SHA"
"$CDU/backend/.venv/bin/python" -c 'from pixelcanvas.stroke_flow import trace_paths, edit_paths, render_paths; from pixelcanvas.stroke_sculpt import select_mask, bend_paths, split_path; from pixelcanvas.stroke_pick import nearest_paths'
```

PowerShell (Windows), from the CodefyUI checkout root:

```powershell
$CoreSha = 'e7123f7d8760fe0ad78d7b0071f413210173c40e'
uv pip install --python .\backend\.venv\Scripts\python.exe --reinstall-package pixelcanvas "pixelcanvas @ git+https://github.com/treeleaves30760/pixelcanvas.git@$CoreSha"
& .\backend\.venv\Scripts\python.exe -c 'from pixelcanvas.stroke_flow import trace_paths, edit_paths, render_paths; from pixelcanvas.stroke_sculpt import select_mask, bend_paths, split_path; from pixelcanvas.stroke_pick import nearest_paths'
```

**2. Install one copy of the pack.** The stable manifest ID is `pixelcanvas`, including when installed from an older monorepo checkout. Check `./cdui plugin list` first. If the old pack is installed, uninstall it (`./cdui plugin uninstall pixelcanvas`), or `unlink` a development link, before switching sources. If the retired `pixelcanvas-openai` companion is installed, uninstall it too (`./cdui plugin uninstall pixelcanvas-openai`); its node is now `pixelcanvas:GenerateImage` in this pack. Do not install into `custom_nodes` as a second copy.

The stock CLI accepts this source (replace `main` by a full **pack** commit SHA to pin exact contents):

```sh
./cdui plugin install --accept-capabilities treeleaves30760/codefyui-pixelcanvas@main
./cdui plugin info pixelcanvas
```

PowerShell equivalent:

```powershell
& .\cdui.cmd plugin install --accept-capabilities 'treeleaves30760/codefyui-pixelcanvas@main'
& .\cdui.cmd plugin info pixelcanvas
```

For a local checkout **instead**, run `./cdui plugin install --accept-capabilities /absolute/path/to/codefyui-pixelcanvas`. Keep the same user-data directory as the host that will run the graph. The installer reviews the source and scans its Python before loading the pack. The manifest declares two capabilities, `network` and `process-env`, and no `allowed_modules`; the installer asks you to accept them (`--accept-capabilities` on the CLI). Only `GenerateImage` uses them. They are pack-wide grants, not a sandbox scoped to one host and key, so on a worker that should never reach a provider simply leave `PIXELCANVAS_OPENAI_IMAGE_KEY` unset: without it the node refuses before any connection. No `--trust-author` is necessary. Start the host after installation.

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

For either mug example, upload [example_inputs/mug.png](example_inputs/mug.png) as `mug.png`. PixelCanvas drew this mug itself with its own brush and shape tools ([script](example_inputs/make_mug.sh)); no photo or image model. The graph reads the uploaded basename; this pack does not resolve paths into an engine source tree.

| Goal | Example | What to change |
| --- | --- | --- |
| Generate an offline illustration from scratch | [Night Corridor: from scene to ink study](examples/Pixelcanvas/Generate-Scene/graph.json) | Switch `kit`, `time` or camera `framing`. Compare the scene and the ink preview. See [Generate Scene](docs/GenerateScene.md). |
| Edit a portable drawing without the source image | [Edit one path from portable JSON](examples/Pixelcanvas/Edit-Portable-JSON/graph.json) | `TextInput.value` holds a two-path drawing. Edit translates `sun` while `ridge` stays put. Replace the value with JSON from a Pixelcanvas `strokes trace` command. |
| Cut a connected line and edit only its second part | [Split one stroke](examples/Pixelcanvas/Split-One-Stroke/graph.json) | Start with the embedded drawing. Split the path, then use its new suffix ID as the target of the next edit. |
| Recolor an area of a photo rather than its lines | [Swap a mug's glaze](examples/Pixelcanvas/Recolor-Region/graph.json) | Upload [mug.png](example_inputs/mug.png) and select it in `ImageReader`. The example changes the glaze to violet and previews the binary mask. For another picture, choose a new seed and tolerance. |
| Keep the mug linework but change just the glaze strokes | [Re-ink only the mug's glaze lines](examples/Pixelcanvas/Glaze-Linework/graph.json) | Upload the same `mug.png`. `TraceStrokes` traces the original while `RecolorRegion.mask` drives `EditStrokes.mask`. Compare the two thumbnails; `ImageWriter` saves the full-size edited drawing at `output/pixelcanvas/glaze-linework.png`. Change the writer path to keep another version. |

**Thumbnails vs. saved images:** `AdaptiveAvgPool2d` feeds `Visualize` 96×60 thumbnails of the corridor scene and ink, and a 96×96 thumbnail of the recolored mug. This keeps the Execution Log previews small without resizing the `ImageWriter` input. To inspect fine detail, open `output/pixelcanvas/night-corridor-ink.png` (288×180) or `output/pixelcanvas/region-after.png` (512×512) under the host data root. The mug's binary mask goes directly to its own `Visualize`.

Already using a **text-to-image** node? Connect its RGB `IMAGE` output to `pixelcanvas:TraceStrokes.image`, or read a previously saved result using `ImageReader` so repeated edits don't run generation again. None of these offline examples requires a provider. The two paid templates are described [below](#opt-in-paid-image-generation).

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
| `pixelcanvas:GenerateImage` | optional `prompt` STRING → `image` IMAGE | **Paid, off by default.** `prompt`, `model`, `allow_paid_request`. See [Opt-in paid image generation](#opt-in-paid-image-generation). |
| `pixelcanvas:RecolorRegion` | `image` IMAGE → `image`, `mask` IMAGE | Pick `seed_x`, `seed_y` in **0–1000**, target color, Lab `tolerance`, and `contiguous`. The mask is one channel, 1 where selected. |

**Stroke selections** are `all`, `ids` (comma-separated IDs), or `box` (`x0,y0,x1,y1` in source **pixels**, x right/y down). A box selects whole paths by their current anchor, inclusive at the top/left, exclusive at the bottom/right. It does not clip strokes or select the underlying pixels. Translations and diameters also use pixels. These units differ from RecolorRegion's seed controls.

**Masked edits:** Wire a segmentation or `RecolorRegion.mask` into `EditStrokes.mask` with `selection=all`, or combine it with `ids` or `box` to narrow the edit. The mask must be a one-channel IMAGE, `1,H,W` or `1,1,H,W`, at the exact document size. No RGB, rescaling or byte conversion: true or a finite normalized float **≥ 0.5** selects. Edit tests the pixel at `[floor(y),floor(x)]` of the current half-length anchor (off-canvas misses), changes the whole matching stroke and leaves all other records intact. An all-black mask changes nothing.

**Bow a line:** Inspect the drawing, set `selection=ids` to one reported ID, choose `operation=bend`, `dx=0`, `dy=-8`. Render to see its middle move up eight source pixels without shifting either end. Like ComfyUI's `move_x`/`move_y`, `dx`/`dy` run `bend_paths(doc, ids=..., delta=(dx,dy))`, centered at half length (`at=.5`) with `radius=.3` of path length on either side. Disconnect the mask to select from anywhere in the drawing.

**Images:** consume dense Torch `C,H,W` or `1,C,H,W`, with 1, 3 or 4 channels. Float inputs must be finite in `[0,1]`; `uint8` inputs use `[0,255]`. Grayscale is repeated, RGBA is composited onto white. Image dimensions are checked before copying to CPU: at most 4096 per side and 4,194,304 pixels. The stroke engine validates documents (8 MiB JSON limit) and bounds path count, points and render work. Rendered images are contiguous RGB float32 `3,H,W` in `[0,1]`. Multiple images in one batch are rejected rather than silently dropping all but the first.

**Agent skill:** enabling the pack exposes [edit-pixelcanvas-strokes](skills/edit-pixelcanvas-strokes/SKILL.md) under `plugin:pixelcanvas` in CodefyUI's skill catalog. If Graph Copilot is installed, select `/edit-pixelcanvas-strokes` to guide inspection and selective edits. Manual graph execution does not require a Copilot or any LLM provider.

## Opt-in paid image generation

`pixelcanvas:GenerateImage` turns a text prompt into one RGB image through the OpenAI Images API. **Each live run costs money on your OpenAI account.** It is off twice over: the node sends nothing unless the execution worker has `PIXELCANVAS_OPENAI_IMAGE_KEY` in its environment **and** the graph's `allow_paid_request` switch is on. Everything else in this pack works without it.

**Try it without spending anything.** Open **Generate one image (paid; off by default)** in the gallery, or load [graph.json](examples/Pixelcanvas/Generate-One-Image/graph.json). It wires `Start → GenerateImage → ImageWriter` with the switch off. Run it unchanged to see the refusal without reading a key or contacting OpenAI.

**Generate, edit, and save both versions.** [Generate then ink (paid; off by default)](examples/Pixelcanvas/Generate-Then-Ink/graph.json) fans one generated `IMAGE` out to an `ImageWriter`, `TraceStrokes`, and the background of `RenderStrokes`. `EditStrokes` recolors the traced paths cobalt before `RenderStrokes` overlays them on the original. The two writers save **`output/pixelcanvas/generated-source.png`** and **`output/pixelcanvas/generated-ink.png`** under the host data root. To keep editing without generating again, copy the graph, upload `generated-source.png` in `ImageReader` (RGB, no resize), **remove `GenerateImage`** and the original-source writer, wire `Start.trigger → ImageReader`, and wire `ImageReader.image` to `TraceStrokes.image` and `RenderStrokes.background`.

### Enable a live request (manual, billable)

1. On a **trusted execution worker**, use your service's secret manager to inject an OpenAI project key into `PIXELCANVAS_OPENAI_IMAGE_KEY`. Restart the worker so it inherits the variable. The node reads the key **only** from that worker variable: not `OPENAI_API_KEY`, the browser, CodefyUI's chat provider configuration, or a graph-supplied key. Never put a credential in a graph, prompt, command line, or shared `.env` file.
2. Review the prompt and model. The default is [`gpt-image-2.5-flare`](https://developers.openai.com/api/docs/models/gpt-image-2.5-flare); you can enter [`gpt-image-2.5-sunburst`](https://developers.openai.com/api/docs/models/gpt-image-2.5-sunburst) or another exact model ID your account supports. A connected STRING `prompt` replaces the prompt parameter. Prompts are graph data and are sent to OpenAI; do not use confidential inputs.
3. Check [provider pricing and account limits](https://developers.openai.com/api/docs/pricing), enable `allow_paid_request`, and run **once**. Inspect the PNG, then turn the switch off **before saving or sharing**. Use `ImageReader` on the saved PNG for repeated local edits instead of re-running generation.

A different node or new graph run can incur another charge. Within the same loaded worker, revisiting the **same run/node pair** in a loop, even after success, refuses to send again. The graph switch is not an authorization boundary: anyone allowed to submit graphs to a credentialed worker can enable it. Use only a dedicated private, single-process worker and a restricted project key. Do not run this graph across distributed ranks. To disable live generation, remove the worker variable and restart.

**Worker budget and retries.** For a single manual check, set `PIXELCANVAS_OPENAI_MAX_CALLS=1` in the execution worker's environment. The default is 8 attempted calls per loaded worker process; accepted limits are 1–256. Before sending, the node reserves one slot for the public `(execution_id, current_node_id)` pair. CodefyUI's **Retry** setting can re-invoke a failed node, but the same pair will not send another POST from this loaded worker, even after a timeout or image-decoding error. A slot is consumed even if the request fails before a billable image is produced. Use **Fail fast / 0 retries** for a clearer error message. The counter and claims are in memory, not account-wide, durable, or a currency limit: a new worker process, plugin reload, or restart starts a fresh budget. Check the provider's usage before retrying an ambiguous result or resetting the worker.

### Wire contract

- One authenticated `POST https://api.openai.com/v1/images/generations` (host hard-coded, certificate and hostname verified). JSON fields: `model`, `prompt` (1–8192 characters, not blank), `size: "1024x1024"`, `quality: "low"`, `output_format: "png"`, `n: 1`. No SDK, custom endpoint, proxy, redirect, remote result download, or transport retry. An HTTP failure is reported by status only, with a fixed message: no provider bodies, request headers or key.
- Only an uncompressed JSON response with one inline `data[0].b64_json` image is used. Reads are capped at 8 MiB + 64 KiB even when `Content-Length` is missing. The decoded file must be a single-frame 1024×1024 PNG within 6 MiB. The socket timeout is 180 s; elapsed time is checked between body reads, not a guarantee of a hard wall-clock cutoff during DNS or response headers. After a timeout the provider may still have billed the request; check before rerunning.
- `image` is an actual CodefyUI `IMAGE`: a contiguous CPU `torch.float32` RGB tensor `(3, 1024, 1024)` in `[0, 1]`, not a path, URL, or preview string. The node is non-cacheable. No other output contains the request or response.

The request and inline response follow OpenAI's [Create image reference](https://developers.openai.com/api/reference/resources/images/methods/generate) and [image generation guide](https://developers.openai.com/api/docs/guides/image-generation).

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
  'pixelcanvas @ git+https://github.com/treeleaves30760/pixelcanvas.git@e7123f7d8760fe0ad78d7b0071f413210173c40e'
./cdui plugin install --no-confirm --accept-capabilities "$PACK"
installed="$CODEFYUI_USER_DATA_DIR/plugins/pixelcanvas"
(cd backend && .venv/bin/python -B -m pytest -q -p no:cacheprovider "$installed/tests")
backend/.venv/bin/python -B backend/run_graph.py "$installed/examples/Pixelcanvas/Ink-Edit/graph.json"
)
```

The trial needs no server or GUI. `ink-edit.png` is written under the disposable backend's `data/output/pixelcanvas/`.

The graph executes the host's `ImageReader`, qualified plugin nodes, `Print`, `Visualize` and `ImageWriter`. Tests load all eight examples through the installed gallery and validate them, resolve the installed nodes from the real registry, compare document bytes and rendered pixels with `pixelcanvas.stroke_flow`, and check tensor layouts, selection errors, immutable edits and size guards. `tests/test_generate_image.py` replaces the worker environment lookup and the HTTPS transport: it checks the outgoing request, pixel values, refusal paths and resource caps, and runs **Generate then ink** end to end with one simulated POST. No real credentials or billable requests are used; these tests do not verify model access, provider billing, or live output. No host source patches, plugin links, or import-validator exceptions are required.

License: [MIT](LICENSE) (SPDX-License-Identifier: MIT).
