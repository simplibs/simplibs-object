import pytest

from simplibs.object.metadata.init_processors.inners._validations._exception_info_for_inners import _exception_info_for_inners


@pytest.mark.parametrize("name", ["Area", "Volume", "A"])
def test_it_gives_the_name_the_context_and_the_example(name) -> None:
    owner = type(name, (), {})

    assert _exception_info_for_inners(owner) == (
        name,
        f"{name}._inners validation",
        (
            "Acceptable definition:",
            f"class {name}(SimpleObject):",
            "    _inners = (FirstElement, SecondElement)",
        ),
    )
