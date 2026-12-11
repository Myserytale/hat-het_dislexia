def get_api_error_code(error):

    error_code = getattr(error, "code", None)

    if error_code:
        return error_code

    error_body = getattr(error, "body", None)

    if isinstance(error_body, dict):

        error_code = error_body.get("code")

        if error_code:
            return error_code

        nested_error = error_body.get("error")

        if isinstance(nested_error, dict):
            return nested_error.get("code")

    return None