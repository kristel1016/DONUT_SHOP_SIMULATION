def get_float(form, key):
    try:
        value = float(form.get(key, 0))

        if value <= 0:
            raise ValueError

        return value

    except:
        raise ValueError(f"Invalid input for {key}")


def get_int(form, key):
    try:
        value = int(form.get(key, 0))

        if value <= 0:
            raise ValueError

        return value

    except:
        raise ValueError(f"Invalid input for {key}")