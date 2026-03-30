from math import pow


class MortgageInputError(ValueError):
    pass


def _to_float(value: int | float, field_name: str) -> float:
    try:
        numeric_value = float(value)
    except (TypeError, ValueError) as exc:
        raise MortgageInputError(f"{field_name} must be a number.") from exc

    return numeric_value


def _to_int(value: int | float, field_name: str) -> int:
    try:
        numeric_value = int(value)
    except (TypeError, ValueError) as exc:
        raise MortgageInputError(f"{field_name} must be an integer.") from exc

    return numeric_value


def build_mortgage_estimate(
    *,
    property_id: str | None,
    home_price: int | float,
    down_payment: int | float,
    annual_interest_rate: int | float,
    term_years: int | float,
) -> dict:
    validated_price = _to_float(home_price, "home_price")
    validated_down_payment = _to_float(down_payment, "down_payment")
    validated_rate = _to_float(annual_interest_rate, "annual_interest_rate")
    validated_term_years = _to_int(term_years, "term_years")

    if validated_price <= 0:
        raise MortgageInputError("home_price must be greater than 0.")
    if validated_down_payment < 0:
        raise MortgageInputError("down_payment cannot be negative.")
    if validated_down_payment >= validated_price:
        raise MortgageInputError("down_payment must be less than home_price.")
    if validated_rate < 0:
        raise MortgageInputError("annual_interest_rate cannot be negative.")
    if validated_term_years <= 0:
        raise MortgageInputError("term_years must be greater than 0.")

    loan_amount = validated_price - validated_down_payment
    total_payments = validated_term_years * 12
    monthly_interest_rate = validated_rate / 100 / 12

    if monthly_interest_rate == 0:
        monthly_payment = loan_amount / total_payments
    else:
        factor = pow(1 + monthly_interest_rate, total_payments)
        monthly_payment = loan_amount * (monthly_interest_rate * factor) / (factor - 1)

    total_paid = monthly_payment * total_payments
    total_interest = total_paid - loan_amount

    return {
        "property_id": property_id,
        "home_price": round(validated_price, 2),
        "down_payment": round(validated_down_payment, 2),
        "loan_amount": round(loan_amount, 2),
        "annual_interest_rate": round(validated_rate, 2),
        "term_years": validated_term_years,
        "monthly_payment": round(monthly_payment, 2),
        "total_paid": round(total_paid, 2),
        "total_interest": round(total_interest, 2),
        "assumptions": "Estimate based on a fixed-rate mortgage. Taxes, insurance, fees, and borrowing eligibility are not included.",
    }