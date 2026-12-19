from simplibs.object.metadata.composite_class._tools import create_compose


def test_it_calculates_the_value_from_the_inners_as_they_are_when_nothing_is_planned(area_class, area) -> None:
    compose = create_compose(area_class.meta, "AreaBase")

    assert compose(area, {}) == (6, False)


def test_a_planned_change_of_an_inner_is_taken_instead_of_its_value_and_reported(area_class, area) -> None:
    compose = create_compose(area_class.meta, "AreaBase")
    planned = {id(area._width): (area._width, 5)}

    assert compose(area, planned) == (15, True)
    assert area.width == 2


def test_a_change_of_something_that_is_not_an_inner_is_not_reported(area_class, area, width_class) -> None:
    compose = create_compose(area_class.meta, "AreaBase")
    stranger = width_class()

    assert compose(area, {id(stranger): (stranger, 9)}) == (6, False)


def test_it_stores_nothing(area_class, area) -> None:
    create_compose(area_class.meta, "AreaBase")(area, {id(area._width): (area._width, 5)})

    assert (area.value, area.width, area.height) == (6, 2, 3)


def test_the_function_is_named_after_the_class_it_is_made_for(area_class) -> None:
    assert create_compose(area_class.meta, "AreaBase").__qualname__ == "AreaBase._compose"


def test_both_variants_of_the_composite_have_it(area_class) -> None:
    for mutable in (True, False):
        instance = area_class(mutable=mutable)
        assert instance._compose({}) == (6, False)
