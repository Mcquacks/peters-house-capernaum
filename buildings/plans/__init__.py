"""The approved plans, by key."""


def every():
    from . import group1, group2, group3, group4, group5, group6, group7, group8, group9, group10
    return [f() for g in (group1, group2, group3, group4, group5, group6, group7, group8, group9, group10) for f in g.ALL]


def find(key):
    return next(p for p in every() if p.key == key)


def first():
    """The keys of the 15 buildings that were made, and published, first."""
    from . import group1, group2, group3, group4
    return {f().key for g in (group1, group2, group3, group4) for f in g.ALL}
