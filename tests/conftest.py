"""Shared fixtures: real minimal objects of the composite layer (block E of the conftest menu) and the recorder of subtests.

The recorder differs from the one in the guide in one point: the testing tools of the library fail with `pytest.fail`,
which does not derive from `AssertionError`, so the recorder takes both for a failed check.
"""

import contextlib

import pytest

from simplibs.object import create_simple_object


@pytest.fixture
def width_class():
    """A real atom class `Width` (int, default 2)."""
    return create_simple_object("Width", default=2, value_type=int)


@pytest.fixture
def height_class():
    """A real atom class `Height` (int, default 3)."""
    return create_simple_object("Height", default=3, value_type=int)


@pytest.fixture
def area_class(width_class, height_class):
    """A real composite class `Area` of `Width` and `Height`: the logic multiplies, `_decompose` splits by three."""
    return create_simple_object(
        "Area",
        inners=(width_class, height_class),
        value_type=int,
        logic=lambda width, height: width * height,
        decompose=lambda value: (value // 3, 3),
    )


@pytest.fixture
def deaf_area_class(width_class, height_class):
    """A broken composite: its logic ignores `height`, so a change of `height` never reaches the value."""
    return create_simple_object(
        "DeafArea",
        inners=(width_class, height_class),
        value_type=int,
        logic=lambda width, height: width * 3,
        decompose=lambda value: (value // 3, 3),
    )


@pytest.fixture
def lossy_area_class(width_class, height_class):
    """A broken composite: `_decompose` is not the reverse of the logic, so a written value never comes back."""
    return create_simple_object(
        "LossyArea",
        inners=(width_class, height_class),
        value_type=int,
        logic=lambda width, height: width * height,
        decompose=lambda value: (1, 1),
    )


@pytest.fixture
def area(area_class):
    """An instance of the composite class `Area`."""
    return area_class()


@pytest.fixture
def depth_class():
    """A real atom class `Depth` (int, default 2)."""
    return create_simple_object("Depth", default=2, value_type=int)


@pytest.fixture
def volume_class(area_class, depth_class):
    """A real composite class `Volume` of the composite `Area` and `Depth`: two levels, `_decompose` splits by two."""
    return create_simple_object(
        "Volume",
        inners=(area_class, depth_class),
        value_type=int,
        logic=lambda area, depth: area * depth,
        decompose=lambda value: (value // 2, 2),
    )


@pytest.fixture
def volume(volume_class):
    """An instance of the composite class `Volume`."""
    return volume_class()


@pytest.fixture
def plain_class(width_class, height_class):
    """A real composite class `Plain` of `Width` and `Height` that has no `_decompose`, so no value can be assigned."""
    return create_simple_object(
        "Plain",
        inners=(width_class, height_class),
        value_type=int,
        logic=lambda width, height: width * height,
    )


class Recorder:
    """Stands in for the `subtests` fixture: it writes down which checks passed and which failed, with the message."""

    def __init__(self) -> None:
        self.passed: list[str] = []
        self.failed: dict[str, str] = {}

    @contextlib.contextmanager
    def test(self, msg=None, *args, **kwargs):
        name = msg if msg is not None else kwargs.get("name", "")
        try:
            yield
        except (AssertionError, pytest.fail.Exception) as exc:
            self.failed[name] = str(exc)
        else:
            self.passed.append(name)


@pytest.fixture
def recorder() -> Recorder:
    """A fresh recorder in place of `subtests`."""
    return Recorder()
