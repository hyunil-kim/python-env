def greatest(*args, ignore_none=False):
    """
    Return the greatest value among `args` using a for-loop.

    Behavior:
    - If `ignore_none` is False (default) and any argument is None, returns None (Oracle-like behavior).
    - If `ignore_none` is True, None values are skipped; returns None only if all values are None or no non-None values exist.
    - Raises `ValueError` if no arguments provided.
    - Comparisons follow Python semantics; mixing incomparable types may raise `TypeError`.

    Examples:
      greatest(1, 5, 3) -> 5
      greatest('a', 'z') -> 'z'
      greatest(1, None, 3) -> None
      greatest(1, None, 3, ignore_none=True) -> 3
    """
    if not args:
        raise ValueError("greatest() requires at least one argument")

    if not ignore_none and any(a is None for a in args):
        return None

    it = iter(args)
    if ignore_none:
        # find first non-None to initialize max_val
        max_val = None
        found = False
        for a in it:
            if a is None:
                continue
            max_val = a
            found = True
            break
        if not found:
            return None
    else:
        max_val = next(it)

    for a in it:
        if ignore_none and a is None:
            continue
        if a > max_val:
            max_val = a

    return max_val


if __name__ == "__main__":
    print('greatest(1, 5, 3) ->', greatest(1, 5, 3))
    print("greatest('a', 'z') ->", greatest('a', 'z'))
    print('greatest(1, None, 3) ->', greatest(1, None, 3))
    print('greatest(1, None, 3, ignore_none=True) ->', greatest(1, None, 3, ignore_none=True))



