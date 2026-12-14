"""Offline acceptance of scene and photo nodes discovered from the installed pack."""

import inspect

import numpy as np
import pytest
import torch
from app.api.routes_examples import list_examples, load_example
from app.core.graph_engine import validate_graph
from app.core.node_registry import registry
from app.core.runtime import initialize_runtime
from pixelcanvas.photo_flow import recolor_seed


@pytest.fixture(scope="module", autouse=True)
def installed_host():
    initialize_runtime()


def execute(name, inputs, params):
    return registry.get("pixelcanvas:" + name)().execute(inputs, params)


@pytest.mark.asyncio
async def test_installed_scene_thumbnails_are_separate_from_full_size_ink():
    graph = await load_example("plugin:pixelcanvas/Pixelcanvas/Generate-Scene")
    nodes = {n["id"]: n for n in graph["nodes"]}
    params = {key: node["data"]["params"] for key, node in nodes.items()}
    upstream = {(e["target"], e["targetHandle"]): (e["source"], e["sourceHandle"])
                for e in graph["edges"] if "targetHandle" in e}
    for source, thumb, view in [("scene", "source_thumb", "source_view"), ("render", "ink_thumb", "ink_view")]:
        assert nodes[thumb]["type"] == "AdaptiveAvgPool2d"
        assert params[thumb] == {"output_width": 96, "output_height": 60}
        assert upstream[thumb, "tensor"] == (source, "image")
        assert upstream[view, "data"] == (thumb, "tensor")
    assert upstream["write", "image"] == ("render", "image")
    image = execute("GenerateScene", {}, params["scene"])["image"]
    assert image.shape == (3, params["scene"]["height"], params["scene"]["width"])
    assert image.device.type == "cpu" and image.is_contiguous() and image.dtype == torch.float32
    assert 0 <= image.min() < image.max() <= 1
    traced = execute("TraceStrokes", {"image": image}, params["trace"])
    edited = execute("EditStrokes", traced, params["edit"])
    before = execute("RenderStrokes", traced, params["render"])["image"]
    after = execute("RenderStrokes", edited, params["render"])["image"]
    assert after.shape == image.shape and not torch.equal(before, after)
    ink = torch.tensor(list(bytes.fromhex(params["edit"]["color"][1:])))[:, None, None]
    assert ((after * 255).round() == ink).all(dim=0).sum() > 20


@pytest.mark.asyncio
async def test_sixth_gallery_example_can_split_then_recolor_only_the_tail():
    path = "plugin:pixelcanvas/Pixelcanvas/Split-One-Stroke"
    entries = list_examples()
    if inspect.isawaitable(entries):
        entries = await entries
    assert path in {g["path"] for g in entries}
    graph = await load_example(path)
    assert validate_graph(graph["nodes"], graph["edges"]) == []
    params = {node["type"]: node["data"]["params"] for node in graph["nodes"]}
    split = params["pixelcanvas:SplitStroke"]
    edit = params["pixelcanvas:EditStrokes"]
    assert edit["selection"] == "ids" and edit["ids"] == split["new_id"]
    assert edit["operation"] == "recolor"


@pytest.mark.parametrize("target", ["#79459a", "#d35720"])
def test_photo_keeps_original_samples_outside_mask_and_on_identity_edit(target):
    rgb = np.full((23, 79, 3), (32, 130, 136), np.uint8)
    rgb[4:20, 3:19] = rgb[4:20, 51:75] = (211, 87, 32)
    source = (torch.from_numpy(rgb).float() + .24) / 255
    snapshot = source.clone()
    result = execute("RecolorRegion", {"image": source.permute(2, 0, 1)[None]},
                     {"seed_x": 150, "seed_y": 500, "target": target, "tolerance": 16, "contiguous": True})
    expected, selected = recolor_seed(rgb, (150, 500), target, 16)
    actual = result["image"].permute(1, 2, 0)
    assert result["mask"].shape == (1, *rgb.shape[:2])
    assert actual.dtype == result["mask"].dtype == torch.float32
    np.testing.assert_array_equal(result["mask"][0].numpy(), selected)
    np.testing.assert_array_equal((actual * 255).round().numpy(), expected)
    unchanged = torch.from_numpy(expected == rgb)
    assert torch.equal(actual[unchanged], source[unchanged])
    assert torch.equal(source, snapshot)
