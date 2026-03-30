import json

import azure.functions as func

from api.services.listings import get_all_listings, get_listing_by_id
from api.services.mortgage import MortgageInputError, build_mortgage_estimate


app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


def json_response(body: dict, status_code: int = 200) -> func.HttpResponse:
    """Return a JSON HTTP response with the provided body and status code."""
    return func.HttpResponse(
        body=json.dumps(body),
        status_code=status_code,
        mimetype="application/json",
    )


@app.route(route="listings", methods=["GET"])
def listings(req: func.HttpRequest) -> func.HttpResponse:
    """Return the static property catalog used by the demo agent."""
    return json_response({"listings": get_all_listings()})


@app.route(route="mortgage", methods=["POST"])
def mortgage(req: func.HttpRequest) -> func.HttpResponse:
    """Return a mortgage estimate for a property id or explicit home price."""
    try:
        payload = req.get_json()
    except ValueError:
        return json_response({"error": "Request body must be valid JSON."}, status_code=400)

    property_id = payload.get("property_id")
    home_price = payload.get("home_price")

    if property_id:
        # When a property is selected from the listings, derive the price from
        # the catalog so the client does not need to resend it.
        listing = get_listing_by_id(property_id)
        if listing is None:
            return json_response(
                {"error": f"Unknown property_id '{property_id}'."},
                status_code=404,
            )
        home_price = listing["price"]

    if home_price is None:
        return json_response(
            {"error": "Provide either property_id or home_price."},
            status_code=400,
        )

    try:
        # The mortgage service owns validation and amortization math so the
        # HTTP route stays thin and focused on request/response handling.
        estimate = build_mortgage_estimate(
            property_id=property_id,
            home_price=home_price,
            down_payment=payload.get("down_payment", 0),
            annual_interest_rate=payload.get("annual_interest_rate", 6.2),
            term_years=payload.get("term_years", 30),
        )
    except MortgageInputError as exc:
        return json_response({"error": str(exc)}, status_code=400)

    return json_response(estimate)