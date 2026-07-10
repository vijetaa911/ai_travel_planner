import os
import requests
import streamlit as st
import pandas as pd
from typing import List, Dict, Any, Optional

# Path to the hotels CSV file
CSV_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "hotels.csv")

# Sky Scrapper RapidAPI configuration for hotel search
SKY_SCRAPPER_HOST = "sky-scrapper.p.rapidapi.com"
SKY_SCRAPPER_BASE = f"https://{SKY_SCRAPPER_HOST}/api/v1"


def _get_headers(api_key: str) -> Dict[str, str]:
    """Returns headers for Sky Scrapper API calls."""
    return {
        "x-rapidapi-key": api_key,
        "x-rapidapi-host": SKY_SCRAPPER_HOST,
    }


def load_hotels_data() -> pd.DataFrame:
    """Loads hotel data from the CSV file."""
    try:
        if os.path.exists(CSV_PATH):
            return pd.read_csv(CSV_PATH)
        else:
            print(f"Warning: Hotel database not found at {CSV_PATH}")
            return pd.DataFrame(columns=["city", "hotel_name", "price_per_night", "rating", "style_match", "description"])
    except Exception as e:
        print(f"Error loading hotels CSV: {e}")
        return pd.DataFrame(columns=["city", "hotel_name", "price_per_night", "rating", "style_match", "description"])


def search_hotel_destination(query: str, api_key: str) -> Optional[Dict[str, Any]]:
    """
    Searches for a hotel destination using Sky Scrapper auto-complete.
    
    Args:
        query: City name to search for.
        api_key: RapidAPI key.
        
    Returns:
        A dictionary with 'entityId' and 'destId' for the top result, or None.
    """
    if not api_key or not api_key.strip() or not query or not query.strip():
        return None

    cache_key = f"hotel_dest_cache_{query.strip().lower()}"
    if cache_key in st.session_state:
        return st.session_state[cache_key]

    try:
        url = f"{SKY_SCRAPPER_BASE}/hotels/searchDestination"
        params = {"query": query.strip()}
        response = requests.get(url, headers=_get_headers(api_key), params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("status") and data.get("data"):
            results = data["data"]
            if results:
                top = results[0]
                result = {
                    "entityId": top.get("entityId", ""),
                    "destId": top.get("destId", ""),
                    "name": top.get("name", query),
                }
                st.session_state[cache_key] = result
                return result
    except Exception as e:
        print(f"Hotel destination search error: {e}")

    return None


def search_hotels_live(
    destination: str,
    checkin: str,
    checkout: str,
    adults: int,
    api_key: str,
    rooms: int = 1,
    currency: str = "USD",
) -> Dict[str, Any]:
    """
    Searches for hotels using the Sky Scrapper RapidAPI.
    
    Args:
        destination: Destination city name.
        checkin: Check-in date (YYYY-MM-DD).
        checkout: Check-out date (YYYY-MM-DD).
        adults: Number of adults.
        api_key: RapidAPI key.
        rooms: Number of rooms.
        
    Returns:
        A dict with keys: 'hotels' (list of hotel dicts), 'success' (bool), 'error' (str).
    """
    empty_result = {"hotels": [], "success": False, "error": ""}

    if not api_key or not api_key.strip():
        empty_result["error"] = "No RapidAPI key provided. Enter your key in the sidebar to search live hotels."
        return empty_result

    # Check session cache
    cache_key = f"live_hotels_{destination}_{checkin}_{checkout}_{adults}_{rooms}_{currency}"
    if cache_key in st.session_state:
        return st.session_state[cache_key]

    # Step 1: Resolve destination ID
    dest_info = search_hotel_destination(destination, api_key)
    if not dest_info:
        empty_result["error"] = f"Could not resolve destination '{destination}'. Try a major city name."
        return empty_result

    # Step 2: Search hotels
    try:
        url = f"{SKY_SCRAPPER_BASE}/hotels/searchHotels"
        params = {
            "entityId": dest_info["entityId"],
            "checkin": checkin,
            "checkout": checkout,
            "adults": str(adults),
            "rooms": str(rooms),
            "currency": currency,
            "market": "en-US",
            "countryCode": "US",
        }

        response = requests.get(url, headers=_get_headers(api_key), params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

        hotels = _parse_hotel_results(data, destination)
        result = {
            "hotels": hotels,
            "success": len(hotels) > 0,
            "error": "" if hotels else "No hotels found for this destination and dates.",
        }

        st.session_state[cache_key] = result
        return result

    except requests.exceptions.HTTPError as e:
        if e.response is not None and e.response.status_code == 429:
            empty_result["error"] = "API rate limit exceeded. Free tier has limited requests. Try again later."
        elif e.response is not None and e.response.status_code == 403:
            empty_result["error"] = "Invalid RapidAPI key or you are not subscribed to the Sky Scrapper API."
        else:
            empty_result["error"] = f"Hotel search API error: {e}"
        return empty_result
    except Exception as e:
        empty_result["error"] = f"Hotel search failed: {str(e)}"
        return empty_result


def _parse_hotel_results(data: Dict[str, Any], city: str) -> List[Dict[str, Any]]:
    """
    Parses the raw Sky Scrapper hotel response into a clean list of hotel dicts.
    
    Returns a list matching the existing schema:
        hotel_name, price_per_night, rating, description, city, style_match, 
        is_live, stars, review_score, image_url
    """
    hotels = []

    try:
        hotel_list = data.get("data", {}).get("hotels", [])

        for hotel in hotel_list[:15]:  # Limit to top 15
            name = hotel.get("name", "Unknown Hotel")
            
            # Price extraction
            price = hotel.get("price", "")
            price_per_night = _extract_price(price)
            
            # Rating
            stars = hotel.get("stars", 0)
            review_score = hotel.get("reviewScore", 0)
            # Normalize rating to 0-5 scale (review scores are sometimes 0-10)
            rating = round(min(review_score / 2, 5.0), 1) if review_score > 5 else round(review_score, 1)
            if rating == 0 and stars > 0:
                rating = float(stars)

            # Review summary
            review_summary = hotel.get("reviewsSummary", "")
            
            # Image
            hero_image = hotel.get("heroImage", "")

            # Distance from center
            distance = hotel.get("distance", "")

            description = f"{review_summary}. {distance}" if review_summary else f"Located in {city.title()}. {distance}"

            hotels.append({
                "hotel_name": name,
                "price_per_night": price_per_night,
                "rating": rating if rating > 0 else 3.5,
                "description": description.strip(),
                "city": city.title(),
                "style_match": "All",
                "over_budget_warning": False,
                "is_live": True,
                "stars": stars,
                "review_score": review_score,
                "image_url": hero_image,
            })

    except Exception as e:
        print(f"Error parsing hotel results: {e}")

    # Sort by rating descending
    hotels.sort(key=lambda h: h["rating"], reverse=True)
    return hotels


def _extract_price(price_str: str) -> float:
    """Extracts a numeric price from a price string like '$123' or '€99'."""
    if not price_str:
        return 0.0
    try:
        # Remove currency symbols and commas
        cleaned = ""
        for char in str(price_str):
            if char.isdigit() or char == ".":
                cleaned += char
        return float(cleaned) if cleaned else 0.0
    except (ValueError, TypeError):
        return 0.0


def get_hotel_recommendations(
    city: str, 
    max_price_per_night: float, 
    travel_style: str,
    rapidapi_key: str = "",
    checkin: str = "",
    checkout: str = "",
    adults: int = 1,
    rooms: int = 1,
    trigger_live: bool = False,
    currency: str = "USD",
) -> List[Dict[str, Any]]:
    """
    Filters and prioritizes hotel recommendations.
    
    When a RapidAPI key, dates, and trigger_live=True are provided, fetches live results.
    Otherwise, falls back to the local CSV database.
    
    Args:
        city: Destination city name.
        max_price_per_night: Maximum allowed hotel price per night (based on budget).
        travel_style: Selected travel style (Budget, Luxury, Adventure, Relaxed, Family).
        rapidapi_key: Optional RapidAPI key for live search.
        checkin: Optional check-in date (YYYY-MM-DD).
        checkout: Optional check-out date (YYYY-MM-DD).
        adults: Number of adults.
        trigger_live: Whether to trigger the live API search.
        
    Returns:
        A list of dictionaries representing the recommended hotels, sorted by relevance and rating.
    """
    # Try live API if key, dates, and trigger_live are provided
    live_hotels = []
    if trigger_live and rapidapi_key and checkin and checkout:
        live_result = search_hotels_live(city, checkin, checkout, adults, rapidapi_key, rooms=rooms, currency=currency)
        if live_result["success"]:
            live_hotels = live_result["hotels"]
            # Apply budget filtering to live results
            for hotel in live_hotels:
                if hotel["price_per_night"] > max_price_per_night and hotel["price_per_night"] > 0:
                    hotel["over_budget_warning"] = True

    # Fallback: Load from CSV
    df = load_hotels_data()
    csv_hotels = []
    if not df.empty:
        city_filtered = df[df["city"].str.lower() == city.strip().lower()].copy()
        
        if not city_filtered.empty:
            budget_filtered = city_filtered[city_filtered["price_per_night"] <= max_price_per_night].copy()
            
            if budget_filtered.empty:
                budget_filtered = city_filtered.nsmallest(2, "price_per_night").copy()
                for idx in budget_filtered.index:
                    budget_filtered.at[idx, "over_budget_warning"] = True
            else:
                budget_filtered["over_budget_warning"] = False
                
            def calculate_relevance(row):
                score = 0.0
                styles = [s.strip().lower() for s in str(row["style_match"]).split(";")]
                target_style = travel_style.strip().lower()
                
                if target_style in styles:
                    score += 2.0
                    
                score += float(row["rating"]) / 5.0
                
                if "over_budget_warning" in row and row["over_budget_warning"]:
                    score -= 5.0
                    
                return score
                
            budget_filtered["relevance_score"] = budget_filtered.apply(calculate_relevance, axis=1)
            sorted_df = budget_filtered.sort_values(by="relevance_score", ascending=False)
            
            csv_hotels = sorted_df.to_dict(orient="records")
            # Mark CSV results as non-live
            for hotel in csv_hotels:
                hotel["is_live"] = False

    # Combine: live results first, then CSV results
    if live_hotels and csv_hotels:
        return live_hotels + csv_hotels
    elif live_hotels:
        return live_hotels
    else:
        return csv_hotels
