"""Travel Booking Agent tools — supplier API clients, GDS aggregators, itinerary renderers."""


def search_amadeus_flights(origin: str, destination: str, date: str, travelers: int) -> list:
    """Search Amadeus GDS for available flights."""
    # In production: httpx.get(f"{settings.AMADEUS_API_URL}/v2/shopping/flight-offers", ...)
    return []


def search_sabre_flights(origin: str, destination: str, date: str, travelers: int) -> list:
    """Search Sabre GDS for available flights."""
    return []


def search_expedia_hotels(destination: str, check_in: str, check_out: str) -> list:
    """Search Expedia Partner API for hotel availability."""
    return []


def search_booking_hotels(destination: str, check_in: str, check_out: str) -> list:
    """Search Booking.com Affiliate API for hotel availability."""
    return []


def book_supplier_flight(supplier: str, offer_id: str, traveler_info: dict) -> dict:
    """Book a flight via the chosen supplier's booking API."""
    # In production: POST to supplier booking endpoint
    return {"status": "pending", "confirmation_id": None}


def book_supplier_hotel(supplier: str, offer_id: str, guest_info: dict) -> dict:
    """Book a hotel via the chosen supplier's booking API."""
    return {"status": "pending", "confirmation_id": None}


def generate_pdf_itinerary(itinerary_text: str) -> str:
    """Generate a PDF itinerary document from markdown content."""
    # In production: weasyprint or reportlab
    return "/tmp/itinerary.pdf"


def cancel_supplier_booking(supplier: str, confirmation_id: str) -> dict:
    """Cancel a booking via supplier API."""
    return {"status": "cancelled", "refund_amount": 0.0}