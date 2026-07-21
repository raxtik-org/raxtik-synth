# cython: language_level=3
"""High-performance utility functions written in Cython."""

def fast_case_hash(str case_id, int seed) -> int:
    """A simple compiled hash helper to demonstrate Cython integration."""
    cdef int h = seed
    for char in case_id:
        h = (h * 31) + ord(char)
    return h
