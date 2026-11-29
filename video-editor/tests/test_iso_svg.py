from __future__ import annotations

import math
import re

import pytest
from video_editor_core.iso_svg import (
    COS30,
    BoxFaces,
    IsoTone,
    board,
    bounds,
    box_faces,
    depth_key,
    grow_css,
    mix_hex,
    project,
    solid_tone,
    tone,
)

NUMBER = r"-?\d+\.\d{3}"
FACE_PATH = re.compile(
    rf"M {NUMBER},{NUMBER} L {NUMBER},{NUMBER} L {NUMBER},{NUMBER} L {NUMBER},{NUMBER} Z"
)


def luminance(color: str) -> float:
    channels = [int(color[index : index + 2], 16) / 255.0 for index in (1, 3, 5)]
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def test_projection_uses_the_isometric_axes():
    assert project(0, 0, 0) == (0.0, 0.0)
    assert project(2, 0, 0) == pytest.approx((2 * COS30, 1.0))
    assert project(0, 2, 0) == pytest.approx((-2 * COS30, 1.0))
    assert project(0, 0, 2) == pytest.approx((0.0, -2.0))


def test_projection_combines_both_ground_axes_and_height():
    assert project(3, 4, 2) == pytest.approx((-COS30, 1.5))
    assert project(-1, 2, 0.5) == pytest.approx((-3 * COS30, 0.0))


def test_box_faces_are_four_point_paths_in_a_fixed_command_order():
    faces = box_faces(0, 0, 2, 1, 0, 3)
    assert isinstance(faces, BoxFaces)
    for path in faces:
        assert FACE_PATH.fullmatch(path)
        assert path.count("L") == 3
        assert path.endswith(" Z")


def test_face_paths_keep_their_structure_at_every_height():
    low = box_faces(0, 0, 2, 1, 0, 0.0)
    high = box_faces(0, 0, 2, 1, 0, 7.5)
    shape = re.compile(NUMBER)
    for low_face, high_face in zip(low, high, strict=True):
        assert shape.sub("#", low_face) == shape.sub("#", high_face)


def test_top_face_starts_at_the_box_origin_at_its_raised_height():
    path = box_faces(1, 2, 3, 4, 5, 6).top
    x, y = project(1, 2, 11)
    assert path.startswith(f"M {x:.3f},{y:.3f} ")


def test_tone_orders_the_faces_from_lightest_to_darkest_and_darkens_the_stroke():
    shade = tone("#2E5E8C", "#FFFFFF")
    assert isinstance(shade, IsoTone)
    assert luminance(shade.top) > luminance(shade.left) > luminance(shade.right)
    assert luminance(shade.stroke) < luminance("#2E5E8C")
    for color in shade:
        assert re.fullmatch(r"#[0-9A-F]{6}", color)


def test_solid_tone_keeps_the_base_on_the_left_face_and_orders_the_rest():
    shade = solid_tone("#2E5E8C")
    assert shade.left == "#2E5E8C"
    assert luminance(shade.top) > luminance(shade.left) > luminance(shade.right)
    assert luminance(shade.stroke) < luminance(shade.right)


def test_mix_hex_moves_toward_the_target_and_clamps_the_amount():
    assert mix_hex("#000000", "#FFFFFF", 0.0) == "#000000"
    assert mix_hex("#000000", "#FFFFFF", 1.0) == "#FFFFFF"
    assert mix_hex("#000000", "#FFFFFF", 7.0) == "#FFFFFF"
    assert mix_hex("#000000", "#FFFFFF", 0.5) == "#808080"


def test_tone_accepts_short_hex_and_rejects_other_colours():
    assert tone("#fff", "#fff").top == "#FFFFFF"
    assert tone("#000", "#000").left == "#000000"
    with pytest.raises(ValueError, match="hex colour"):
        tone("mud", "#FFFFFF")


def test_board_draws_two_slabs_with_a_double_outline():
    markup = board(0, 0, 10, 6)
    assert markup.startswith('<g class="iso-board-slab iso-board-bottom">')
    assert markup.endswith("</g>")
    assert markup.count("<path") == 6
    assert markup.count("iso-board-slab") == 2
    assert 'stroke-width="0.036"' in markup
    assert markup == board(0, 0, 10, 6)


def test_bounds_cover_projected_points_with_the_margin_and_report_the_aspect():
    points = [
        project(x, y, z) for x in (0, 2) for y in (0, 3) for z in (0, 4)
    ]
    box = bounds(points, margin=1.5)
    xs = [point[0] for point in points]
    ys = [point[1] for point in points]
    assert box.min_x == pytest.approx(min(xs))
    assert box.max_y == pytest.approx(max(ys))
    assert box.width == pytest.approx(max(xs) - min(xs) + 3.0)
    assert box.height == pytest.approx(max(ys) - min(ys) + 3.0)
    assert box.aspect == pytest.approx(box.width / box.height)
    assert box.view_box == (
        f"{box.min_x - 1.5:.3f} {box.min_y - 1.5:.3f} "
        f"{box.width:.3f} {box.height:.3f}"
    )


def test_bounds_also_accept_world_points_and_handle_empty_input():
    world = [(0, 0, 0), (2, 0, 0), (0, 3, 0)]
    assert bounds(world, margin=0.0).aspect == pytest.approx(
        bounds([project(*point) for point in world], margin=0.0).aspect
    )
    empty = bounds([], margin=4.0)
    assert empty.width == pytest.approx(8.0)
    assert empty.height == pytest.approx(8.0)
    assert empty.aspect == pytest.approx(1.0)


def test_grow_css_animates_each_face_between_the_two_paths():
    low = box_faces(0, 0, 2, 2, 0, 0.2)
    high = box_faces(0, 0, 2, 2, 0, 3.0)
    css = grow_css("waffle_1", low, high, 0.75, "var(--d, 0s)")
    assert css.count("@keyframes") == 3
    assert css.count("animation-fill-mode: both;") == 3
    assert css.count("animation-delay: var(--d, 0s);") == 3
    assert 'from { d: path("' + low.left + '"); }' in css
    assert 'to { d: path("' + high.left + '"); }' in css
    assert ".waffle_1 .iso-face-left {" in css
    assert ".waffle_1 .iso-face-right {" in css
    assert ".waffle_1 .iso-face-top {" in css
    assert css == grow_css("waffle_1", low, high, 0.75, "var(--d, 0s)")


def test_grow_css_accepts_plain_face_sequences_and_sanitises_the_name():
    low = box_faces(0, 0, 1, 1, 0, 0)
    high = box_faces(0, 0, 1, 1, 0, 1)
    css = grow_css("2 cool", tuple(low), tuple(high), 0.4, "0s")
    assert "._2_cool .iso-face-top {" in css
    with pytest.raises(ValueError, match="three face paths"):
        grow_css("x", tuple(low)[:2], tuple(high), 0.4, "0s")


def test_depth_key_sorts_back_to_front():
    assert depth_key(0, 0) < depth_key(1, 0)
    assert depth_key(0, 1) < depth_key(0, 2)
    assert depth_key(0, 0, 2, 2) == pytest.approx(4.0)
    assert depth_key(1, 1) == pytest.approx(2.0)


def test_projection_numbers_are_deterministic_across_calls():
    assert project(1.2345, -6.789, 0.25) == project(1.2345, -6.789, 0.25)
    assert math.isfinite(project(1e6, -1e6, 3.5)[1])
