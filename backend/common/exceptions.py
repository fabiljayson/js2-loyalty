from rest_framework.response import Response
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return Response(
            {
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "An unexpected error occurred.",
                    "details": {},
                }
            },
            status=500,
        )

    detail = response.data
    code = getattr(exc, "default_code", "ERROR")
    if isinstance(detail, dict) and "detail" in detail:
        message = str(detail["detail"])
        details = {k: v for k, v in detail.items() if k != "detail"}
    else:
        message = str(detail)
        details = detail if isinstance(detail, dict) else {}

    response.data = {"error": {"code": code.upper(), "message": message, "details": details}}
    return response
