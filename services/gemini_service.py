from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

# Define the Pydantic structured output schemas
class DayItinerary(BaseModel):
    title: str = Field(description="Title summarizing the main highlight of this day (e.g., 'Shibuya Shopping & Food Tour')")
    morning: str = Field(description="Detailed plan for morning activities, incorporating style-specific guidance.")
    afternoon: str = Field(description="Detailed plan for afternoon activities, incorporating style-specific guidance.")
    evening: str = Field(description="Detailed plan for evening activities, incorporating style-specific guidance.")
    style_tip: str = Field(description="A highly relevant tip tailored specifically to the user's travel style (e.g., Budget, Luxury, Adventure) and this day's locations.")

class TripItinerary(BaseModel):
    days: List[DayItinerary] = Field(description="A sequential list of day-wise travel plans.")

def generate_dynamic_itinerary(
    destination: str, 
    num_days: int, 
    travel_style: str, 
    api_key: str
) -> Optional[List[Dict[str, Any]]]:
    """
    Queries Google Gemini API to generate a structured travel itinerary.
    
    Args:
        destination: Target city/place name.
        num_days: Trip duration in days.
        travel_style: Travel style constraint.
        api_key: User-provided Gemini API key.
        
    Returns:
        A list of dictionaries matching the DayItinerary schema, or None if generation fails.
    """
    if not api_key.strip():
        return None
        
    try:
        # Initialize Google GenAI client with key
        client = genai.Client(api_key=api_key)
        
        # Build strict prompt
        prompt = (
            f"You are a professional travel assistant. Generate a detailed, highly customized "
            f"{num_days}-day travel itinerary for '{destination}'. The plan must be specifically "
            f"tailored to a '{travel_style}' travel style. Provide unique, specific locations, "
            f"landmarks, and suggestions. Make sure you generate exactly {num_days} days."
        )
        
        # Request content with Structured JSON Schema enforcement
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=TripItinerary,
                temperature=0.3
            )
        )
        
        # Parse the structured response
        # Using parsed field directly if supported, or loading JSON content
        import json
        if response.text:
            data = json.loads(response.text)
            if "days" in data:
                # Add day_number dynamically
                raw_days = data["days"]
                itinerary_list = []
                for idx, day in enumerate(raw_days):
                    itinerary_list.append({
                        "day_number": idx + 1,
                        "title": day.get("title", f"Day {idx+1} Exploration"),
                        "morning": day.get("morning", ""),
                        "afternoon": day.get("afternoon", ""),
                        "evening": day.get("evening", ""),
                        "style_tip": day.get("style_tip", ""),
                        "is_dynamic": True
                    })
                return itinerary_list
                
    except Exception as e:
        print(f"Error calling Gemini GenAI API: {e}")
        
    return None
