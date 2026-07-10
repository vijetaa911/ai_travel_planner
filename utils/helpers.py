from typing import Dict, Any

# Budget allocation percentages by travel style
# Keys: Accommodation, Food, Activities, Transport, Miscellaneous
BUDGET_ALLOCATIONS: Dict[str, Dict[str, float]] = {
    "budget": {
        "Accommodation": 0.30,
        "Food": 0.20,
        "Activities": 0.15,
        "Transport": 0.25,
        "Miscellaneous": 0.10
    },
    "luxury": {
        "Accommodation": 0.50,
        "Food": 0.20,
        "Activities": 0.15,
        "Transport": 0.10,
        "Miscellaneous": 0.05
    },
    "adventure": {
        "Accommodation": 0.30,
        "Food": 0.15,
        "Activities": 0.35,  # More budget allocated to tours, excursions, park entries
        "Transport": 0.15,
        "Miscellaneous": 0.05
    },
    "relaxed": {
        "Accommodation": 0.45,
        "Food": 0.25,  # Splurge slightly on cafes, fine dining, and leisure
        "Activities": 0.15,
        "Transport": 0.10,
        "Miscellaneous": 0.05
    },
    "family": {
        "Accommodation": 0.40,
        "Food": 0.20,
        "Activities": 0.20,  # Group tickets, theme parks, family events
        "Transport": 0.12,
        "Miscellaneous": 0.08
    }
}

def format_currency(amount: float) -> str:
    """Formats a float as a USD currency string."""
    return f"${amount:,.2f}"

def calculate_budget_breakdown(
    total_budget: float, 
    travel_style: str, 
    num_days: int
) -> Dict[str, Any]:
    """
    Calculates a detailed budget breakdown based on total budget and travel style.
    
    Args:
        total_budget: Total budget in USD.
        travel_style: Selected travel style (Budget, Luxury, Adventure, Relaxed, Family).
        num_days: Number of days of the trip.
        
    Returns:
        A dictionary containing:
        - "breakdown": Dict of categories and allocated amounts.
        - "daily_allowance": Average daily spending allowance (excluding accommodation).
        - "max_hotel_price_per_night": The maximum suggested hotel price per night.
    """
    style_key = travel_style.strip().lower()
    
    # Fallback to general/budget allocation if style is unknown
    allocation_ratios = BUDGET_ALLOCATIONS.get(style_key, BUDGET_ALLOCATIONS["budget"])
    
    breakdown = {}
    for category, ratio in allocation_ratios.items():
        breakdown[category] = total_budget * ratio
        
    accommodation_total = breakdown["Accommodation"]
    max_hotel_price = accommodation_total / max(1, num_days)
    
    # Daily spending allowance for remaining items
    remaining_total = total_budget - accommodation_total
    daily_allowance = remaining_total / max(1, num_days)
    
    return {
        "breakdown": breakdown,
        "daily_allowance": daily_allowance,
        "max_hotel_price_per_night": max_hotel_price
    }
