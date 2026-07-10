import requests
import streamlit as st
from typing import Optional, List, Dict, Any
import json

# Common travel phrases with translations for popular languages
TRAVEL_PHRASES: List[Dict[str, str]] = [
    {"phrase": "Hello", "context": "Greeting"},
    {"phrase": "Thank you", "context": "Politeness"},
    {"phrase": "Where is the bathroom?", "context": "Essential"},
    {"phrase": "How much does this cost?", "context": "Shopping"},
    {"phrase": "I need help", "context": "Emergency"},
    {"phrase": "Do you speak English?", "context": "Communication"},
    {"phrase": "Can I have the menu please?", "context": "Dining"},
    {"phrase": "Where is the hotel?", "context": "Navigation"},
    {"phrase": "Call a doctor", "context": "Emergency"},
    {"phrase": "Excuse me", "context": "Politeness"},
]

# Language codes mapped to display names (using MyMemory compatible codes)
SUPPORTED_LANGUAGES: Dict[str, str] = {
    "Japanese": "ja",
    "French": "fr",
    "Spanish": "es",
    "Italian": "it",
    "German": "de",
    "Portuguese": "pt",
    "Arabic": "ar",
    "Chinese (Simplified)": "zh",
    "Hindi": "hi",
    "Thai": "th",
    "Indonesian": "id",
    "Korean": "ko",
    "Russian": "ru",
    "Dutch": "nl",
    "Turkish": "tr",
    "Greek": "el",
    "Vietnamese": "vi",
    "Swedish": "sv",
    "Polish": "pl",
}

# City → best language mapping for auto-detect (expanded to 35+ cities)
CITY_LANGUAGE_MAP: Dict[str, str] = {
    # Asia
    "tokyo": "Japanese",
    "osaka": "Japanese",
    "kyoto": "Japanese",
    "seoul": "Korean",
    "busan": "Korean",
    "beijing": "Chinese (Simplified)",
    "shanghai": "Chinese (Simplified)",
    "hong kong": "Chinese (Simplified)",
    "taipei": "Chinese (Simplified)",
    "bangkok": "Thai",
    "chiang mai": "Thai",
    "bali": "Indonesian",
    "jakarta": "Indonesian",
    "singapore": "English",
    "mumbai": "Hindi",
    "delhi": "Hindi",
    "jaipur": "Hindi",
    "dubai": "Arabic",
    "abu dhabi": "Arabic",
    "cairo": "Arabic",
    "istanbul": "Turkish",
    # Europe
    "paris": "French",
    "nice": "French",
    "lyon": "French",
    "rome": "Italian",
    "milan": "Italian",
    "venice": "Italian",
    "florence": "Italian",
    "barcelona": "Spanish",
    "madrid": "Spanish",
    "seville": "Spanish",
    "berlin": "German",
    "munich": "German",
    "vienna": "German",
    "zurich": "German",
    "amsterdam": "Dutch",
    "lisbon": "Portuguese",
    "moscow": "Russian",
    "st. petersburg": "Russian",
    "athens": "Greek",
    "stockholm": "Swedish",
    "warsaw": "Polish",
    "prague": "Polish",
    "ho chi minh city": "Vietnamese",
    "hanoi": "Vietnamese",
}

# ──────────────────────────────────────────────────────────────────
# UI Strings Catalog — all user-facing labels for multi-language UI
# ──────────────────────────────────────────────────────────────────
UI_STRINGS_EN: Dict[str, str] = {
    # Page & sidebar
    "page_title": "AI Travel Planner & Optimizer",
    "sidebar_title": "✈️ Planner Controls",
    "choose_destination": "Choose Destination",
    "custom_destination": "Custom Destination...",
    "enter_destination": "Enter Destination City:",
    "total_budget": "Total Budget (USD)",
    "budget_help": "Total budget for the entire duration of the trip.",
    "num_days": "Number of Days",
    "travel_style": "Travel Style",
    "style_help": "Select a style to customize activities and budget allocations.",
    "gemini_api_key": "🔑 Gemini API Key",
    "gemini_key_help": "Optional. Enter your Gemini API key to generate live itineraries. If left blank, the planner falls back to predefined local templates.",
    "rapidapi_key": "🔑 RapidAPI Key",
    "rapidapi_key_help": "Optional. Enter your RapidAPI key to search live hotel and flight data via Sky Scrapper API.",
    "update_generate": "🔄 Update / Generate Plan",
    "saved_trips": "❤️ Saved Trips Favorites",
    "no_saved": "No saved plans yet. Generate a trip and click 'Save Trip' to store it here.",
    "load": "📂 Load",
    "delete": "🗑️ Delete",
    "ui_language": "🌐 App Language",
    "departing_from": "🛫 Departing From",
    "departing_help": "City you are flying from (for flight search).",
    "checkin_date": "📅 Check-in Date",
    "checkout_date": "📅 Check-out Date",
    "travel_dates": "📅 Travel Dates",
    "api_keys_section": "🔑 API Keys",
    "currency_selector": "💱 Currency",
    "currency_help": "Select currency for price display.",
    "num_adults_sidebar": "👥 Passengers",
    "num_adults_help": "Number of adult passengers for flight and hotel search.",

    # Hero section
    "hero_title": "🌍 AI Travel Planner",
    "hero_subtitle": "Plan your perfect vacation in seconds.",
    "hero_desc": "Our intelligent planner analyzes your budget, coordinates local weather telemetries, pulls hotel rates, and custom-crafts day-wise itineraries matching your personal travel style.",
    "core_features": "✨ Core Features Included:",
    "feature_weather": "**⛅ Current Weather**: Live weather forecast and packing guidelines.",
    "feature_hotels": "**🏨 Hotel Recommendations**: Best accommodation picks sorted by rating and matching style.",
    "feature_budget": "**📊 Budget Breakdown**: Detailed cost breakdown and visual analytics.",
    "feature_itinerary": "**📅 Custom Itinerary**: Sleek day-by-day vertical timelines customized for you.",
    "feature_maps": "**🗺️ Interactive Maps**: Local maps powered by resolved coordinates.",
    "feature_storage": "**💾 Persistent Storage**: Save your favorite itineraries to SQLite database.",
    "feature_flights": "**✈️ Live Flights**: Real-time flight search via RapidAPI.",
    "feature_translate": "**🌐 Multi-Language**: Full UI translation powered by Gemini AI.",
    "generate_now": "🚀 Generate Travel Plan Now",

    # Results view
    "new_search": "⬅️ New Search / Back to Home",
    "save_trip": "❤️ Save Trip to Favorites",
    "download_itinerary": "⬇️ Download Itinerary (Markdown)",
    "explore": "🌍 Explore",
    "dynamic_mode": "🟢 Dynamic AI Generated Mode: Powered by Google Gemini",
    "offline_mode": "🟡 Offline Template Mode: Predefined/Templated Itinerary",
    "plan_generated": "Plan generated in real-time by AI Travel Planner",
    "total_budget_label": "💰 Total Budget Allocation",
    "trip_duration": "📅 Trip Duration",
    "days": "Days",
    "selected_style": "🏃 Selected Travel Style",
    "dest_map": "🗺️ Destination Map Location",
    "map_error": "Could not resolve GPS coordinates for this location map.",

    # Tab names
    "tab_itinerary": "📅 Itinerary",
    "tab_hotels": "🏨 Hotels",
    "tab_flights": "✈️ Flights",
    "tab_budget": "📊 Budget",
    "tab_translator": "🌐 Translator",

    # Itinerary tab
    "itinerary_title": "📅 Day-Wise Itinerary Plan",
    "itinerary_desc": "This itinerary is optimized for a {style} travel style. Review your detailed timeline below.",

    # Hotels tab
    "hotels_title": "🏨 Curated Hotel Recommendations",
    "hotels_budget_desc": "Based on your budget allocation, your targeted accommodation limit is {price} per night.",
    "no_hotels": "No hotels found in our local database for this destination.",
    "hotels_coverage": "Our curated hotel database currently covers: Tokyo, Paris, New York, London, Bali, Rome, Sydney, Cairo.",
    "hotels_found": "✅ Found {count} hotel(s) matching your criteria!",
    "per_night": "per night",
    "budget_advisory": "⚠️ BUDGET ADVISORY: Nightly rate exceeds your target accommodation price of {price}",
    "view_details": "🔍 View Details",
    "relevance_tags": "Relevance Tags",
    "search_live_hotels": "🔍 Search Live Hotels via RapidAPI",
    "live_badge": "🟢 Live via RapidAPI",
    "local_badge": "🟡 Local Database",
    "sort_by": "Sort by",
    "sort_price_asc": "Price ↑ (Cheapest first)",
    "sort_price_desc": "Price ↓ (Most expensive first)",
    "sort_rating": "Rating ↓ (Best rated first)",
    "filter_stars": "Minimum Stars",
    "filter_all_stars": "All",
    "num_rooms": "🛏️ Number of Rooms",
    "hotel_checkin": "Check-in",
    "hotel_checkout": "Check-out",
    "hotel_guests": "Guests",
    "rapidapi_needed": "💡 Enter a RapidAPI key in the sidebar to enable live hotel & flight search.",
    "signup_rapidapi": "🔗 Get a free RapidAPI key",

    # Flights tab
    "flights_title": "✈️ Live Flight Search",
    "flights_desc": "Search real-time flight prices and schedules powered by Sky Scrapper API.",
    "search_flights": "🔍 Search Flights",
    "no_flights": "No flights found. Try different dates or cities.",
    "flight_from": "From",
    "flight_to": "To",
    "flight_price": "Price",
    "flight_duration": "Duration",
    "flight_stops": "Stops",
    "flight_departure": "Departs",
    "flight_arrival": "Arrives",
    "set_origin": "Set your departure city in the sidebar (🛫 Departing From) to search flights.",
    "cabin_class": "Cabin Class",
    "cabin_economy": "Economy",
    "cabin_premium": "Premium Economy",
    "cabin_business": "Business",
    "cabin_first": "First Class",
    "num_passengers": "Passengers",
    "return_trip": "Round Trip",
    "return_date": "📅 Return Date",
    "sort_flights": "Sort flights by",
    "sort_flight_price": "Price (Lowest first)",
    "sort_flight_duration": "Duration (Shortest first)",
    "sort_flight_stops": "Stops (Fewest first)",
    "total_cost": "Total ({n} pax)",
    "one_way": "One Way",
    "outbound_leg": "Outbound",
    "return_leg": "Return",

    # Budget tab
    "budget_title": "📊 Budget Breakdown & Cost Analysis",
    "total_trip_budget": "💰 Total Trip Budget",
    "lodging_target": "🏨 Lodging Target (Per Night)",
    "daily_allowance": "🎟️ Daily Allowance (Food & Events)",
    "budget_share": "📈 Budget Share Allocation",
    "cost_categories": "Cost Categories Summary",
    "optimization_tip": "💡 Optimization Tip",

    # Translator tab
    "translator_title": "🌐 Language Translator & Travel Phrasebook",
    "translator_desc": "Communicate confidently at your destination. Translate custom text or browse essential travel phrases.",
    "target_language": "🗣️ Target Language",
    "custom_translator": "✍️ Custom Text Translator",
    "enter_text": "Enter English text to translate:",
    "translate_btn": "🔄 Translate",
    "translation_to": "Translation to {lang}:",
    "phrasebook": "📖 Essential Travel Phrasebook",
    "load_phrases": "📥 Load Travel Phrases",
    "translator_privacy": "🔒 No text is stored. Translations use Gemini AI (with your API key) or the free MyMemory API.",

    # Weather
    "fetching_weather": "Fetching live weather forecast...",
    "current_weather": "Current Weather in {city}",
    "temperature": "Temperature",
    "wind_speed": "Wind Speed",
    "conditions": "Conditions",
    "seasonal_guide": "Seasonal Weather Guide for {city}",

    # Misc
    "made_with": "Made with ❤️ by Antigravity AI | v3.1",
    "trip_deleted": "Trip deleted! 🗑️",
    "trip_saved": "Trip to {dest} saved to SQLite Favorites! ❤️",
    "error_saving": "Error saving trip to database.",
    "enter_destination_warning": "⚠️ Please enter a destination city to generate your travel plan.",
    "translation_partial": "🌐 Partial translation active (major labels only). Add a Gemini API key for full UI translation.",
    "translation_full": "🌐 Full UI translation active via Gemini AI.",
    "translation_english": "🌐 Displaying in English.",
}

# Keys for partial MyMemory translation (most visible UI labels, no format strings)
_MYMEMORY_PARTIAL_KEYS = [
    "tab_itinerary", "tab_hotels", "tab_flights", "tab_budget", "tab_translator",
    "hero_title", "hero_subtitle", "generate_now", "new_search", "save_trip",
    "download_itinerary", "update_generate", "search_flights", "search_live_hotels",
    "hotels_title", "flights_title", "budget_title", "translator_title",
    "translate_btn", "load_phrases", "phrasebook", "per_night", "view_details",
    "sort_by", "return_trip", "one_way", "cabin_class", "num_passengers",
]


def get_suggested_language(city: str) -> str:
    """Returns suggested language for a city, defaults to French."""
    return CITY_LANGUAGE_MAP.get(city.strip().lower(), "French")


def translate_with_mymemory(text: str, target_lang_code: str) -> Optional[str]:
    """
    Translates text using the free MyMemory API (no key needed for basic use).
    Falls back gracefully on error.
    """
    try:
        url = "https://api.mymemory.translated.net/get"
        params = {
            "q": text,
            "langpair": f"en|{target_lang_code}",
        }
        response = requests.get(url, params=params, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get("responseStatus") == 200:
                translated = data["responseData"]["translatedText"]
                # MyMemory sometimes returns the source text if translation fails
                if translated and translated.lower() != text.lower():
                    return translated
    except Exception as e:
        print(f"MyMemory translation error: {e}")
    return None


def translate_with_gemini(text: str, target_language: str, api_key: str) -> Optional[str]:
    """
    Translates text using Gemini API when an API key is available.
    """
    if not api_key or not api_key.strip():
        return None
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        prompt = (
            f"Translate the following English text to {target_language}. "
            f"Return ONLY the translation, no explanations or extra text.\n\n"
            f"Text: {text}"
        )
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        if response.text:
            return response.text.strip()
    except Exception as e:
        print(f"Gemini translation error: {e}")
    return None


def translate_text(text: str, target_language: str, api_key: str = "") -> Dict[str, Any]:
    """
    Main translation function. Uses Gemini if API key available, else MyMemory.
    
    Returns:
        dict with keys: translated_text, source, success, error
    """
    if not text or not text.strip():
        return {"success": False, "error": "No text provided", "translated_text": "", "source": ""}

    lang_code = SUPPORTED_LANGUAGES.get(target_language, "fr")

    # Try Gemini first (higher quality)
    if api_key and api_key.strip():
        result = translate_with_gemini(text, target_language, api_key)
        if result:
            return {"success": True, "translated_text": result, "source": "Gemini AI", "error": ""}

    # Fallback to MyMemory (free, no key)
    result = translate_with_mymemory(text, lang_code)
    if result:
        return {"success": True, "translated_text": result, "source": "MyMemory API", "error": ""}

    return {
        "success": False,
        "error": "Translation service unavailable. Please try again or provide a Gemini API key.",
        "translated_text": "",
        "source": ""
    }


def get_common_phrases_translated(target_language: str, api_key: str = "") -> List[Dict[str, str]]:
    """
    Returns common travel phrases translated into the target language.
    Uses MyMemory for bulk (no key needed).
    """
    lang_code = SUPPORTED_LANGUAGES.get(target_language, "fr")
    results = []
    for item in TRAVEL_PHRASES:
        phrase = item["phrase"]
        # Try MyMemory first for batch (to save API quota)
        translated = translate_with_mymemory(phrase, lang_code)
        if not translated and api_key:
            translated = translate_with_gemini(phrase, target_language, api_key)
        results.append({
            "phrase": phrase,
            "translation": translated or "Translation unavailable",
            "context": item["context"]
        })
    return results


def translate_ui_elements(
    elements: Dict[str, str],
    target_language: str,
    api_key: str
) -> Dict[str, str]:
    """
    Batch-translates a dictionary of UI strings using a single Gemini API call.
    
    Uses structured output to ensure we get a clean JSON mapping back.
    Preserves emoji prefixes in translations.
    
    Args:
        elements: Dictionary of key -> English text to translate.
        target_language: Target language name (e.g., "Japanese").
        api_key: Gemini API key.
        
    Returns:
        Dictionary of key -> translated text. Returns original English on failure.
    """
    if not api_key or not api_key.strip():
        return elements

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)

        # Build the prompt with the full string catalog
        elements_json = json.dumps(elements, ensure_ascii=False, indent=2)
        prompt = (
            f"Translate ALL of the following UI text strings from English to {target_language}.\n"
            f"Return a valid JSON object with the EXACT SAME KEYS, but with translated values.\n"
            f"IMPORTANT RULES:\n"
            f"- Keep all emoji characters exactly as they are (do not translate emojis)\n"
            f"- Keep placeholder tokens like {{style}}, {{price}}, {{count}}, {{city}}, {{dest}}, {{lang}}, {{n}} exactly as they are\n"
            f"- Keep markdown formatting like ** and ` exactly as they are\n"
            f"- Translate ONLY the human-readable text portions\n"
            f"- Return ONLY valid JSON, no markdown code fences or explanations\n\n"
            f"Strings to translate:\n{elements_json}"
        )

        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1,
            )
        )

        if response.text:
            translated = json.loads(response.text)
            if isinstance(translated, dict) and len(translated) > 0:
                return translated

    except Exception as e:
        print(f"Batch UI translation error: {e}")

    return elements


def translate_ui_partial_mymemory(target_language: str) -> Dict[str, str]:
    """
    Translates a curated subset of high-visibility UI keys using MyMemory API
    (no Gemini key required). Used as a fallback when no Gemini key is provided.
    
    Args:
        target_language: Target language name (e.g., "Japanese").
        
    Returns:
        Dictionary of key -> translated text for the partial set.
    """
    lang_code = SUPPORTED_LANGUAGES.get(target_language, "fr")
    partial = {}

    # Check partial session cache
    cache_key = f"ui_partial_mymemory_{target_language}"
    if cache_key in st.session_state:
        return st.session_state[cache_key]

    for key in _MYMEMORY_PARTIAL_KEYS:
        source_text = UI_STRINGS_EN.get(key, "")
        if not source_text:
            continue
        # Strip emojis for MyMemory (it doesn't handle them well)
        clean_text = source_text
        for emoji_char in ["✈️", "🏨", "📊", "🌐", "📅", "❤️", "⬇️", "🌍", "🔍", "📥", "📖", "🔄", "🚀", "⬅️"]:
            clean_text = clean_text.replace(emoji_char, "").strip()
        translated = translate_with_mymemory(clean_text, lang_code)
        if translated:
            # Re-attach emoji prefix
            emoji_prefix = ""
            for emoji_char in ["✈️", "🏨", "📊", "🌐", "📅", "❤️", "⬇️", "🌍", "🔍", "📥", "📖", "🔄", "🚀", "⬅️"]:
                if emoji_char in source_text:
                    emoji_prefix = emoji_char + " "
                    break
            partial[key] = (emoji_prefix + translated).strip()
        else:
            partial[key] = source_text  # fallback to English

    st.session_state[cache_key] = partial
    return partial


def get_ui_strings(language: str, api_key: str = "") -> Dict[str, str]:
    """
    Returns the full UI strings dictionary for the given language.
    
    Priority:
    1. English → return catalog directly.
    2. Non-English + Gemini key → Gemini batch translation (cached).
    3. Non-English, no Gemini key → English base + partial MyMemory translation for key labels.
    
    Args:
        language: Target language name (e.g., "English", "Japanese", "French").
        api_key: Gemini API key for full translation.
        
    Returns:
        Dictionary of UI string key -> translated text.
    """
    # English: return directly
    if language == "English":
        return UI_STRINGS_EN.copy()

    # Check full-translation session cache (Gemini)
    cache_key = f"ui_strings_{language}"
    if cache_key in st.session_state:
        return st.session_state[cache_key]

    # Attempt Gemini batch translation (full)
    if api_key and api_key.strip():
        translated = translate_ui_elements(UI_STRINGS_EN, language, api_key)
        if translated and translated != UI_STRINGS_EN:
            st.session_state[cache_key] = translated
            return translated

    # Fallback: English base + partial MyMemory translation for most-visible keys
    base = UI_STRINGS_EN.copy()
    partial = translate_ui_partial_mymemory(language)
    base.update(partial)
    return base
