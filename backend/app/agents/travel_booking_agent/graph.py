"""Travel Booking Agent — LangGraph workflow for flight search, hotel booking, itinerary management.

Implements multi-step travel booking with supplier aggregation,
price comparison, policy compliance checks, and itinerary generation.
"""

from typing import Optional

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, StateGraph
from typing_extensions import TypedDict

from app.config import settings


class TravelBookingAgentState(TypedDict):
    """State schema for the Travel Booking Agent workflow."""
    trip_id: Optional[str]
    booking_id: Optional[str]
    origin: Optional[str]
    destination: Optional[str]
    departure_date: Optional[str]
    return_date: Optional[str]
    travelers: int
    budget_amount: Optional[float]
    currency: str

    # Flight search results
    flight_results: list
    selected_flight: Optional[dict]
    flight_booked: bool
    flight_confirmation: Optional[str]

    # Hotel search results
    hotel_results: list
    selected_hotel: Optional[dict]
    hotel_booked: bool
    hotel_confirmation: Optional[str]

    # Policy & approval
    policy_compliant: bool
    policy_violations: list
    requires_approval: bool
    approved: bool

    # Itinerary
    itinerary_generated: bool
    itinerary_document: Optional[str]

    errors: list[str]


def search_flights(state: TravelBookingAgentState) -> dict:
    """Node: Aggregate flight search across multiple suppliers (Amadeus, Sabre, etc.)."""
    # In production: query supplier APIs and normalise results
    return {
        "flight_results": [
            {
                "supplier": "amadeus",
                "flight_number": "AA1234",
                "airline": "American Airlines",
                "origin": state.get("origin", "JFK"),
                "destination": state.get("destination", "LHR"),
                "departure": state.get("departure_date"),
                "arrival": "2026-07-10T07:30:00",
                "price": 850.00,
                "currency": "USD",
                "cabin": "economy",
                "stops": 0,
            },
            {
                "supplier": "sabre",
                "flight_number": "BA5678",
                "airline": "British Airways",
                "origin": state.get("origin", "JFK"),
                "destination": state.get("destination", "LHR"),
                "departure": state.get("departure_date"),
                "arrival": "2026-07-10T08:00:00",
                "price": 920.00,
                "currency": "USD",
                "cabin": "economy",
                "stops": 1,
            },
        ],
        "errors": state.get("errors", []),
    }


def search_hotels(state: TravelBookingAgentState) -> dict:
    """Node: Aggregate hotel availability across suppliers (Expedia, Booking.com, etc.)."""
    return {
        "hotel_results": [
            {
                "supplier": "expedia",
                "hotel_name": "Grand Hyatt London",
                "check_in": state.get("departure_date"),
                "check_out": state.get("return_date"),
                "price_per_night": 320.00,
                "currency": "USD",
                "total_cost": 960.00,
                "rating": 4.5,
                "amenities": ["wifi", "breakfast", "gym"],
            },
            {
                "supplier": "booking",
                "hotel_name": "Hilton London Metropole",
                "check_in": state.get("departure_date"),
                "check_out": state.get("return_date"),
                "price_per_night": 280.00,
                "currency": "USD",
                "total_cost": 840.00,
                "rating": 4.2,
                "amenities": ["wifi", "restaurant", "pool"],
            },
        ],
    }


def select_best_option(state: TravelBookingAgentState) -> dict:
    """Node: Score and select the best flight + hotel combination based on price, policy, preference."""
    flights = state.get("flight_results", [])
    hotels = state.get("hotel_results", [])

    selected_flight = flights[0] if flights else None
    selected_hotel = hotels[0] if hotels else None

    total_estimated = 0.0
    if selected_flight:
        total_estimated += selected_flight["price"]
    if selected_hotel:
        total_estimated += selected_hotel.get("total_cost", 0)

    return {
        "selected_flight": selected_flight,
        "selected_hotel": selected_hotel,
    }


def check_policy_compliance(state: TravelBookingAgentState) -> dict:
    """Node: Validate selected booking against travel policy rules."""
    flight = state.get("selected_flight")
    hotel = state.get("selected_hotel")
    budget = state.get("budget_amount")
    violations = []

    total = 0.0
    if flight:
        total += flight.get("price", 0)
        if flight.get("cabin") == "business" and flight.get("stops", 0) == 0:
            violations.append("Business class on direct flight requires VP approval")
    if hotel:
        total += hotel.get("total_cost", 0)

    if budget and total > budget:
        violations.append(f"Total cost ${total:.2f} exceeds budget ${budget:.2f}")

    return {
        "policy_compliant": len(violations) == 0,
        "policy_violations": violations,
        "requires_approval": len(violations) > 0,
    }


def request_approval(state: TravelBookingAgentState) -> dict:
    """Node: Send approval request for policy-violating bookings."""
    # In production: send email + notification to manager
    return {
        "approved": state.get("policy_compliant", False),
    }


def book_flight(state: TravelBookingAgentState) -> dict:
    """Node: Book the selected flight via the supplier API."""
    flight = state.get("selected_flight")
    if not flight:
        return {"errors": state.get("errors", []) + ["No flight selected"]}

    # In production: call supplier booking API
    return {
        "flight_booked": True,
        "flight_confirmation": f"CONF-{flight.get('flight_number', 'FLT')}-{hash(str(flight)) % 100000:05d}",
    }


def book_hotel(state: TravelBookingAgentState) -> dict:
    """Node: Book the selected hotel via the supplier API."""
    hotel = state.get("selected_hotel")
    if not hotel:
        return {"errors": state.get("errors", []) + ["No hotel selected"]}

    return {
        "hotel_booked": True,
        "hotel_confirmation": f"HTL-{hash(str(hotel)) % 100000:05d}",
    }


def generate_itinerary(state: TravelBookingAgentState) -> dict:
    """Node: Generate a consolidated itinerary document."""
    flight = state.get("selected_flight")
    hotel = state.get("selected_hotel")

    itinerary_lines = ["# Travel Itinerary", "", "## Flight"]
    if flight:
        itinerary_lines.append(f"- {flight['airline']} {flight['flight_number']}")
        itinerary_lines.append(f"- {flight['origin']} → {flight['destination']}")
        itinerary_lines.append(f"- Departure: {flight.get('departure', 'TBD')}")
        itinerary_lines.append(f"- Confirmation: {state.get('flight_confirmation', 'Pending')}")
        itinerary_lines.append(f"- Price: ${flight['price']:.2f}")

    itinerary_lines.extend(["", "## Hotel"])
    if hotel:
        itinerary_lines.append(f"- {hotel['hotel_name']}")
        itinerary_lines.append(f"- Check-in: {hotel.get('check_in', 'TBD')}")
        itinerary_lines.append(f"- Check-out: {hotel.get('check_out', 'TBD')}")
        itinerary_lines.append(f"- Confirmation: {state.get('hotel_confirmation', 'Pending')}")
        itinerary_lines.append(f"- Total: ${hotel.get('total_cost', 0):.2f}")

    itinerary_lines.append("")
    total_cost = (flight.get("price", 0) if flight else 0) + (hotel.get("total_cost", 0) if hotel else 0)
    itinerary_lines.append(f"**Total Trip Cost: ${total_cost:.2f}**")

    return {
        "itinerary_generated": True,
        "itinerary_document": "\n".join(itinerary_lines),
    }


def build_travel_booking_agent_graph():
    """Build and compile the Travel Booking Agent LangGraph workflow."""
    workflow = StateGraph(TravelBookingAgentState)

    # Nodes
    workflow.add_node("search_flights", search_flights)
    workflow.add_node("search_hotels", search_hotels)
    workflow.add_node("select_best", select_best_option)
    workflow.add_node("check_policy", check_policy_compliance)
    workflow.add_node("request_approval", request_approval)
    workflow.add_node("book_flight", book_flight)
    workflow.add_node("book_hotel", book_hotel)
    workflow.add_node("generate_itinerary", generate_itinerary)

    # Edges
    workflow.set_entry_point("search_flights")
    workflow.add_edge("search_flights", "search_hotels")
    workflow.add_edge("search_hotels", "select_best")
    workflow.add_edge("select_best", "check_policy")

    # Conditional: auto-book if policy compliant, else request approval
    workflow.add_conditional_edges(
        "check_policy",
        lambda state: (
            "book" if state.get("policy_compliant") and not state.get("requires_approval")
            else "approve" if state.get("requires_approval")
            else "book"
        ),
        {
            "book": "book_flight",
            "approve": "request_approval",
        },
    )

    workflow.add_conditional_edges(
        "request_approval",
        lambda state: "book" if state.get("approved") else END,
        {
            "book": "book_flight",
        },
    )

    workflow.add_edge("book_flight", "book_hotel")
    workflow.add_edge("book_hotel", "generate_itinerary")
    workflow.add_edge("generate_itinerary", END)

    # Compile with Postgres persistence
    travel_graph = workflow.compile(
        checkpointer=PostgresSaver.from_conn_string(
            settings.DATABASE_URL.replace("+asyncpg", "")
        )
    )
    return travel_graph


travel_booking_agent_graph = build_travel_booking_agent_graph()