"""
Timing utilities for Session 1.

A decorator is a Python function that wraps another function.
Here, the wrapper measures how long the function takes.
"""

from functools import wraps
from contexttimer import Timer


def timed(func):
    """
    Decorator that prints the wall-clock running time of a function.

    Wall-clock time means real elapsed time on your clock, not theoretical CPU time.
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        with Timer() as timer:
            result = func(*args, **kwargs)
        print(f"{func.__name__}: {timer.elapsed:.6f} seconds")
        return result

    return wrapper
