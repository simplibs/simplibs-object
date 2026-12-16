def compute_names_unique(
    name_snake: str,
    inners: tuple,
) -> tuple[bool, set]:
    """Find out whether all node names in the tree of a composite are unique.

    Args:
        name_snake: The `name_snake` of the composite.
        inners: Its inner classes.

    Returns:
        `(unique, names)`: whether no name repeats, and the set of all names in the tree.
    """

    # 1. The names so far and the flag
    names = {name_snake}
    unique = True

    # 2. Add the names of each inner's tree
    for inner in inners:
        inner_meta = inner.meta

        # 2.1 An inner composite with repeated names
        if not (inner_meta.is_constant or inner_meta.names_unique):
            unique = False

        # 2.2 A name that is already taken
        if names & inner_meta.node_names_set:
            unique = False

        # 2.3 Take the names
        names |= inner_meta.node_names_set

    # 3. The result
    return unique, names


_DESIGN_NOTES = """
# compute_names_unique — Unique Names in the Tree

## Purpose
The result becomes `names_unique` in the metadata. Mixins that need unique names
(`_requires_unique_names`) can only be used when it is true.
"""
