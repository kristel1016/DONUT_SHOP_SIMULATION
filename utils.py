def get_float(form, key):
    """
    Gets a positive decimal number from the form.

    Used for processing times such as:
    - Dough preparation time
    - Cutting and shaping time
    - Frying time
    - Glazing and topping time
    - Packaging time
    """

    try:
        value = float(form.get(key, 0))

        if value <= 0:
            raise ValueError

        return value

    except (TypeError, ValueError):
        raise ValueError(f"Invalid input for {key}") from None


def get_float_allow_zero(form, key):
    """
    Gets a decimal number from the form that allows zero.

    Used for employee arrival time because the employee can arrive at 0 minutes.
    """

    try:
        value = float(form.get(key, 0))

        if value < 0:
            raise ValueError

        return value

    except (TypeError, ValueError):
        raise ValueError(f"Invalid input for {key}") from None


def get_int(form, key):
    """
    Gets a positive whole number from the form.

    Used for:
    - Production orders
    - Ingredient storage
    - Donuts per batch
    - Donuts per box
    """

    try:
        value = int(form.get(key, 0))

        if value <= 0:
            raise ValueError

        return value

    except (TypeError, ValueError):
        raise ValueError(f"Invalid input for {key}") from None