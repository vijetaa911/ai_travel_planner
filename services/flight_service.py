import requests
import streamlit as st
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime

# Sky Scrapper RapidAPI configuration
SKY_SCRAPPER_HOST = "sky-scrapper.p.rapidapi.com"
SKY_SCRAPPER_BASE = f"https://{SKY_SCRAPPER_HOST}/api/v2"

# Supported currencies (code -> symbol)
CURRENCIES: Dict[str, str] = {
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
    "INR": "₹",
    "JPY": "¥",
    "AUD": "A$",
    "CAD": "C$",
    "SGD": "S$",
    "AED": "AED",
}


def _get_headers(api_key: str) -> Dict[str, str]:
    """Returns headers for Sky Scrapper API calls."""
    return {
        "x-rapidapi-key": api_key,
        "x-rapidapi-host": SKY_SCRAPPER_HOST,
    }


def search_airport(query: str, api_key: str) -> Optional[Dict[str, Any]]:
    """
    Searches for an airport/city using the Sky Scrapper auto-complete endpoint.
    
    Args:
        query: City or airport name to search for.
        api_key: RapidAPI key.
        
    Returns:
        A dictionary with 'skyId' and 'entityId' for the top result, or None.
    """
    if not api_key or not api_key.strip() or not query or not query.strip():
        return None

    # Check session cache first
    cache_key = f"airport_cache_{query.strip().lower()}"
    if cache_key in st.session_state:
        return st.session_state[cache_key]

    try:
        url = f"{SKY_SCRAPPER_BASE}/flights/searchAirport"
        params = {
            "query": query.strip(),
            "locale": "en-US",
        }
        response = requests.get(url, headers=_get_headers(api_key), params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("status") and data.get("data"):
            results = data["data"]
            if results:
                top = results[0]
                result = {
                    "skyId": top.get("skyId", ""),
                    "entityId": top.get("entityId", ""),
                    "name": top.get("presentation", {}).get("title", query),
                    "subtitle": top.get("presentation", {}).get("subtitle", ""),
                }
                st.session_state[cache_key] = result
                return result
    except Exception as e:
        print(f"Airport search error: {e}")

    return None


def search_flights(
    origin_city: str,
    destination_city: str,
    departure_date: str,
    adults: int,
    cabin_class: str,
    api_key: str,
    return_date: str = "",
    currency: str = "USD",
) -> Dict[str, Any]:
    """
    Searches for flights between two cities using Sky Scrapper API.
    
    Args:
        origin_city: Departure city name.
        destination_city: Arrival city name.
        departure_date: Departure date in YYYY-MM-DD format.
        adults: Number of adult passengers.
        cabin_class: Cabin class (economy, premium_economy, business, first).
        api_key: RapidAPI key.
        return_date: Optional return date for round-trip search.
        currency: Currency code for price display (e.g., "USD", "EUR").
        
    Returns:
        A dictionary with keys: 'flights' (list of flight dicts), 'success' (bool), 'error' (str).
    """
    empty_result = {"flights": [], "success": False, "error": ""}

    if not api_key or not api_key.strip():
        empty_result["error"] = "No RapidAPI key provided. Enter your key in the sidebar to search live flights."
        return empty_result

    # Check session cache
    cache_key = f"flights_{origin_city}_{destination_city}_{departure_date}_{adults}_{cabin_class}_{return_date}_{currency}"
    if cache_key in st.session_state:
        return st.session_state[cache_key]

    # Step 1: Resolve origin & destination IDs
    origin = search_airport(origin_city, api_key)
    if not origin:
        empty_result["error"] = f"Could not resolve airport for '{origin_city}'. Try a major city name."
        return empty_result

    destination = search_airport(destination_city, api_key)
    if not destination:
        empty_result["error"] = f"Could not resolve airport for '{destination_city}'. Try a major city name."
        return empty_result

    # Step 2: Search flights
    try:
        url = f"{SKY_SCRAPPER_BASE}/flights/searchFlights"
        params = {
            "originSkyId": origin["skyId"],
            "destinationSkyId": destination["skyId"],
            "originEntityId": origin["entityId"],
            "destinationEntityId": destination["entityId"],
            "date": departure_date,
            "adults": str(adults),
            "cabinClass": cabin_class,
            "currency": currency,
            "market": "en-US",
            "countryCode": "US",
        }
        if return_date:
            params["returnDate"] = return_date

        response = requests.get(url, headers=_get_headers(api_key), params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

        flights = _parse_flight_results(data, currency, return_date != "")
        result = {
            "flights": flights,
            "success": len(flights) > 0,
            "error": "" if flights else "No flights found for this route and date.",
            "origin_name": origin.get("name", origin_city),
            "destination_name": destination.get("name", destination_city),
            "currency": currency,
            "is_round_trip": bool(return_date),
        }

        # Cache the result
        st.session_state[cache_key] = result
        return result

    except requests.exceptions.HTTPError as e:
        if e.response is not None and e.response.status_code == 429:
            empty_result["error"] = "API rate limit exceeded. The free tier has limited requests. Please try again later."
        elif e.response is not None and e.response.status_code == 403:
            empty_result["error"] = "Invalid RapidAPI key or you are not subscribed to the Sky Scrapper API."
        else:
            empty_result["error"] = f"Flight search API error: {e}"
        return empty_result
    except Exception as e:
        empty_result["error"] = f"Flight search failed: {str(e)}"
        return empty_result


def _parse_flight_results(data: Dict[str, Any], currency: str = "USD", is_round_trip: bool = False) -> List[Dict[str, Any]]:
    """
    Parses the raw Sky Scrapper flight response into a clean list of flight dicts.
    
    Returns a list of dicts with keys:
        airline, price, currency, duration_minutes, duration_text, stops, 
        departure_time, arrival_time, origin_airport, destination_airport, logo_url,
        return_departure_time, return_arrival_time, return_origin, return_destination,
        return_duration_text (for round trips)
    """
    flights = []
    currency_symbol = CURRENCIES.get(currency, "$")

    try:
        itineraries = data.get("data", {}).get("itineraries", [])

        for itin in itineraries[:10]:  # Limit to top 10 results
            price_raw = itin.get("price", {}).get("raw", 0)
            price_formatted = itin.get("price", {}).get("formatted", f"{currency_symbol}{price_raw}")

            legs = itin.get("legs", [])
            if not legs:
                continue

            # ── Outbound leg ──
            leg = legs[0]
            origin_airport = leg.get("origin", {}).get("displayCode", "")
            dest_airport = leg.get("destination", {}).get("displayCode", "")
            departure = leg.get("departure", "")
            arrival = leg.get("arrival", "")
            duration_minutes = leg.get("durationInMinutes", 0)
            stop_count = leg.get("stopCount", 0)

            # Get carrier info
            carriers = leg.get("carriers", {}).get("marketing", [])
            airline_name = carriers[0].get("name", "Unknown Airline") if carriers else "Unknown Airline"
            logo_url = carriers[0].get("logoUrl", "") if carriers else ""

            # Format duration
            duration_text = _format_duration(duration_minutes)

            # Format departure/arrival times
            dep_time = _format_datetime(departure)
            arr_time = _format_datetime(arrival)
            dep_date = _format_date(departure)
            arr_date = _format_date(arrival)

            # Stops text
            stops_text = "Direct" if stop_count == 0 else f"{stop_count} stop{'s' if stop_count > 1 else ''}"

            flight_dict = {
                "airline": airline_name,
                "price": price_raw,
                "price_formatted": price_formatted,
                "currency": currency,
                "currency_symbol": currency_symbol,
                "duration_minutes": duration_minutes,
                "duration_text": duration_text,
                "stops": stop_count,
                "stops_text": stops_text,
                "departure_time": dep_time,
                "arrival_time": arr_time,
                "departure_date": dep_date,
                "arrival_date": arr_date,
                "origin_airport": origin_airport,
                "destination_airport": dest_airport,
                "logo_url": logo_url,
                # Round-trip fields (empty for one-way)
                "return_departure_time": "",
                "return_arrival_time": "",
                "return_departure_date": "",
                "return_arrival_date": "",
                "return_origin": "",
                "return_destination": "",
                "return_duration_text": "",
                "return_stops_text": "",
            }

            # ── Return leg (round trip) ──
            if is_round_trip and len(legs) > 1:
                ret_leg = legs[1]
                flight_dict["return_origin"] = ret_leg.get("origin", {}).get("displayCode", "")
                flight_dict["return_destination"] = ret_leg.get("destination", {}).get("displayCode", "")
                ret_dep = ret_leg.get("departure", "")
                ret_arr = ret_leg.get("arrival", "")
                flight_dict["return_departure_time"] = _format_datetime(ret_dep)
                flight_dict["return_arrival_time"] = _format_datetime(ret_arr)
                flight_dict["return_departure_date"] = _format_date(ret_dep)
                flight_dict["return_arrival_date"] = _format_date(ret_arr)
                ret_dur = ret_leg.get("durationInMinutes", 0)
                flight_dict["return_duration_text"] = _format_duration(ret_dur)
                ret_stops = ret_leg.get("stopCount", 0)
                flight_dict["return_stops_text"] = "Direct" if ret_stops == 0 else f"{ret_stops} stop{'s' if ret_stops > 1 else ''}"

            flights.append(flight_dict)

    except Exception as e:
        print(f"Error parsing flight results: {e}")

    return flights


def _format_duration(duration_minutes: int) -> str:
    """Formats duration in minutes to a human-readable string."""
    hours = duration_minutes // 60
    mins = duration_minutes % 60
    if hours > 0 and mins > 0:
        return f"{hours}h {mins}m"
    elif hours > 0:
        return f"{hours}h"
    else:
        return f"{mins}m"


def _format_datetime(dt_string: str) -> str:
    """Formats an ISO datetime string into a time-only format (e.g. 09:45 AM)."""
    try:
        dt = datetime.fromisoformat(dt_string.replace("Z", "+00:00"))
        return dt.strftime("%I:%M %p")
    except Exception:
        return dt_string[:16] if len(dt_string) >= 16 else dt_string


def _format_date(dt_string: str) -> str:
    """Formats an ISO datetime string into a date-only format (e.g. Jul 15)."""
    try:
        dt = datetime.fromisoformat(dt_string.replace("Z", "+00:00"))
        return dt.strftime("%b %d")
    except Exception:
        return ""
