from typing import NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_instance_not_writable(instance) -> NoReturn:
    """Raise `OBJECT_RANDOMIZE_INSTANCE_NOT_WRITABLE_ERROR`."""
    raise SimpleRuntimeError(
        error_name="OBJECT_RANDOMIZE_INSTANCE_NOT_WRITABLE_ERROR",
        label=instance.meta.class_name,
        value=instance.meta.class_name,
        problem=f"The instance of '{instance.meta.class_name}' is immutable or locked.",
        context="Filling the instance with random data while `skip_immutable` is `False`.",
        how_to_fix=("Use a mutable, unlocked instance, or leave `skip_immutable=True`.",),
        exception=ValueError,
    )

_DESIGN_NOTES = """
# raise_instance_not_writable — An Instance That Cannot Be Filled

## Purpose
`random_data_filler` raises it for an immutable or locked instance when `skip_immutable` is `False`: the
caller asked to fill the instance and the instance cannot take a value. It is a `ValueError`.
"""
