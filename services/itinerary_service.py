from typing import List, Dict, Any

# Predefined itineraries for major destinations
DESTINATION_ITINERARIES: Dict[str, List[Dict[str, str]]] = {
    "tokyo": [
        {
            "title": "Shibuya & Harajuku Culture",
            "morning": "Start with Meiji Jingu Shrine's tranquil forested walks, then walk through Takeshita Street for quirky street fashion and snacks.",
            "afternoon": "Stroll down Omotesando Avenue for shopping or architecture, then experience the famous Shibuya Crossing.",
            "evening": "Dine in a cozy izakaya in Nonbei Yokocho (Drunkard's Alley) or explore the neon-lit Shibuya stream area."
        },
        {
            "title": "Historic Asakusa & Modern Akihabara",
            "morning": "Visit Senso-ji, Tokyo's oldest temple, and explore Nakamise Shopping Street for traditional souvenirs.",
            "afternoon": "Take a water bus down Sumida River or head straight to Akihabara Electric Town for anime, gaming, and electronics.",
            "evening": "Head up Tokyo Skytree for a stunning panoramic sunset view of the sprawling metropolis, followed by ramen."
        },
        {
            "title": "Imperial Gardens & TeamLabs",
            "morning": "Walk the scenic east gardens of the Tokyo Imperial Palace and view the Nijubashi Bridge.",
            "afternoon": "Immerse yourself in digital art at teamLab Planets in Toyosu. Grab sushi at the nearby Toyosu Market.",
            "evening": "Stroll through Ginza's upscale shopping district and enjoy a world-class dining experience."
        },
        {
            "title": "Day Trip to Mount Fuji (Hakone)",
            "morning": "Take the Romancecar express train to Hakone. Ride the Hakone Tozan Railway through scenic valleys.",
            "afternoon": "Cruise on Lake Ashi on a pirate ship and take the Hakone Ropeway for views of Mt. Fuji (weather permitting).",
            "evening": "Relax in a traditional Japanese hot spring (onsen) and enjoy a multi-course Kaiseki dinner before returning."
        },
        {
            "title": "Futuristic Odaiba & Roppongi Views",
            "morning": "Visit Odaiba's futuristic entertainment hub, see the Giant Gundam statue, and walk across Rainbow Bridge.",
            "afternoon": "Explore the Mori Art Museum in Roppongi Hills and admire the city view from the Tokyo City View observation deck.",
            "evening": "Enjoy premium yakitori or sushi in Roppongi, followed by a walk through the illuminated Midtown gardens."
        }
    ],
    "paris": [
        {
            "title": "Iconic Landmarks & Eiffel Tower",
            "morning": "Visit the Eiffel Tower early to avoid crowds. Take photos from Trocadéro Gardens.",
            "afternoon": "Walk along the Seine River, cross Pont Alexandre III, and visit the historic Les Invalides.",
            "evening": "Enjoy a scenic sunset river cruise on the Bateaux Parisiens, dining on classic French bistro fare."
        },
        {
            "title": "Louvre Museum & Historic Heart",
            "morning": "Explore the Louvre Museum to see the Mona Lisa, Winged Victory, and Venus de Milo.",
            "afternoon": "Walk through the Jardin des Tuileries, grab coffee/pastries, and stroll down the Champs-Élysées to the Arc de Triomphe.",
            "evening": "Dine in the historic Saint-Germain-des-Prés neighborhood, home to legendary cafes like Café de Flore."
        },
        {
            "title": "Montmartre & Artistic Heritage",
            "morning": "Climb up to the Sacré-Cœur Basilica in Montmartre for sweeping views of Paris. Explore Place du Tertre.",
            "afternoon": "Visit the Musée d'Orsay to see masterpieces of Impressionism in a converted Beaux-Arts railway station.",
            "evening": "Explore the trendy Marais district, walk around Place des Vosges, and enjoy gourmet falafel or French cuisine."
        },
        {
            "title": "Day Trip to Palace of Versailles",
            "morning": "Take the RER C train to Versailles. Tour the magnificent Hall of Mirrors and royal apartments.",
            "afternoon": "Stroll through the expansive Palace Gardens, rent a rowboat on the Grand Canal, and visit the Queen's Hamlet.",
            "evening": "Return to Paris for a relaxed dinner in a traditional Latin Quarter brasserie."
        },
        {
            "title": "Latin Quarter & Notre Dame",
            "morning": "Stroll through the Latin Quarter, visit the Pantheon, and browse the Shakespeare and Company bookstore.",
            "afternoon": "See the exterior of Notre-Dame Cathedral on Île de la Cité, then walk over to Île Saint-Louis for famous Berthillon ice cream.",
            "evening": "Enjoy a farewell dinner at a cozy, family-run restaurant hidden away on a cobblestone alley."
        }
    ],
    "new york": [
        {
            "title": "Midtown Icons & Times Square",
            "morning": "Start early at Top of the Rock or the Empire State Building for skyline views.",
            "afternoon": "Walk down Fifth Avenue, visit St. Patrick's Cathedral, and explore the New York Public Library and Bryant Park.",
            "evening": "Walk through the neon lights of Times Square and catch a Broadway musical show."
        },
        {
            "title": "Central Park & Museum Mile",
            "morning": "Rent a bike or walk through Central Park, visiting Bethesda Fountain and the Bow Bridge.",
            "afternoon": "Explore the Metropolitan Museum of Art (The Met) or the Museum of Modern Art (MoMA).",
            "evening": "Have dinner in the Upper West Side, choosing from a variety of cozy taverns and chic eateries."
        },
        {
            "title": "Lower Manhattan & Statue of Liberty",
            "morning": "Take the ferry to Liberty Island and Ellis Island. Reserve pedestal access in advance.",
            "afternoon": "Walk through Wall Street, see the Charging Bull, and visit the moving 9/11 Memorial & Museum.",
            "evening": "Explore the cobblestone streets of the Seaport District or walk across the iconic Brooklyn Bridge at dusk."
        },
        {
            "title": "High Line & West Side Neighborhoods",
            "morning": "Walk the elevated High Line park from Hudson Yards (check out the Vessel) down to Chelsea.",
            "afternoon": "Grab lunch at Chelsea Market, then wander through the charming streets of Greenwich Village and Soho.",
            "evening": "Enjoy jazz at a historic Village club (like Village Vanguard) and eat authentic NYC pizza."
        },
        {
            "title": "Brooklyn Heights & DUMBO",
            "morning": "Take the subway to Brooklyn. Walk the Brooklyn Heights Promenade for stunning Manhattan views.",
            "afternoon": "Explore DUMBO, take the classic photo on Washington Street, and ride Jane's Carousel.",
            "evening": "Dine at a trendy Brooklyn restaurant and enjoy craft beer at a local rooftop bar overlooking the skyline."
        }
    ],
    "london": [
        {
            "title": "Royal Westminster & Big Ben",
            "morning": "Watch the Changing of the Guard at Buckingham Palace, then walk through St. James's Park.",
            "afternoon": "Visit Westminster Abbey, snap photos of Big Ben and the Houses of Parliament, and ride the London Eye.",
            "evening": "Relax with a traditional British pub dinner in Covent Garden, surrounded by street performers."
        },
        {
            "title": "Tower Bridge & The City",
            "morning": "Explore the historic Tower of London and view the glittering Crown Jewels.",
            "afternoon": "Walk across Tower Bridge, stroll along the South Bank, and grab lunch at the bustling Borough Market.",
            "evening": "Ascend to the top of The Shard or the Sky Garden for sunset views over London, followed by modern dining."
        },
        {
            "title": "Museums of South Kensington & Hyde Park",
            "morning": "Visit the Natural History Museum, Science Museum, or Victoria and Albert Museum (all free entry).",
            "afternoon": "Relax in Hyde Park, walk around the Serpentine, and visit the Albert Memorial.",
            "evening": "Stroll through Harrods department store in Knightsbridge and enjoy dinner in upscale Chelsea."
        },
        {
            "title": "Day Trip to Windsor Castle",
            "morning": "Take the train to Windsor. Tour the oldest and largest occupied castle in the world.",
            "afternoon": "Walk through the town of Windsor and cross the bridge to Eton. Have afternoon tea in a local tea room.",
            "evening": "Return to London and enjoy a West End theatre show, dining in Soho beforehand."
        },
        {
            "title": "Art & Trendy Markets in the East End",
            "morning": "Visit the British Museum to see the Rosetta Stone and Egyptian mummies.",
            "afternoon": "Explore Shoreditch, look at street art, and shop the vintage stalls in Spitalfields and Brick Lane.",
            "evening": "Have an authentic curry dinner on Brick Lane or sample international street food at a local market."
        }
    ],
    "bali": [
        {
            "title": "Ubud Culture & Rice Terraces",
            "morning": "Visit the Sacred Monkey Forest Sanctuary in Ubud. Keep an eye on your belongings!",
            "afternoon": "Stroll through the stunning Tegallalang Rice Terraces and take photos on the famous jungle swings.",
            "evening": "Enjoy a traditional Balinese dance performance at Ubud Palace, followed by crispy duck dinner."
        },
        {
            "title": "Waterfalls & Temple Gates",
            "morning": "Hike to the scenic Tegenungan Waterfall or Leke Leke Waterfall for a morning swim.",
            "afternoon": "Visit the water temple of Tirta Empul and participate in a traditional purification ritual.",
            "evening": "Dine at a healthy cafe in Ubud, enjoying organic farm-to-table cuisine."
        },
        {
            "title": "Chasing Sunsets in Uluwatu",
            "morning": "Travel south to the Bukit Peninsula. Relax at Padang Padang or Bingin Beach.",
            "afternoon": "Visit the Uluwatu Temple perched on a cliff edge 70 meters above the roaring Indian Ocean.",
            "evening": "Watch the dramatic Kecak fire dance at sunset, then head to Jimbaran Bay for a seafood dinner on the beach."
        },
        {
            "title": "Sunrise Volcano Hike or Leisure Day",
            "morning": "Optional: Wake up at 2 AM to hike Mount Batur for sunrise. Alternatively, sleep in and do yoga.",
            "afternoon": "Indulge in a 2-hour Balinese massage and spa treatment overlooking a lush river valley.",
            "evening": "Have a relaxed dinner in Ubud town, browsing the boutiques and local art galleries."
        },
        {
            "title": "Trendy Canggu Vibes",
            "morning": "Head to Canggu. Walk the black sand beaches and watch surfers ride the waves.",
            "afternoon": "Browse the trendy markets (Love Anchor) and cafes. Enjoy smoothie bowls and fresh coconut.",
            "evening": "Catch the sunset at a vibrant beach club (like Finns or Potato Head) with live DJ music."
        }
    ],
    "rome": [
        {
            "title": "Ancient Rome Exploration",
            "morning": "Beat the crowds at the Colosseum. Walk through the Roman Forum and Palatine Hill.",
            "afternoon": "Stroll to the Capitoline Hill and admire the Piazza del Campidoglio designed by Michelangelo.",
            "evening": "Eat authentic Pasta Carbonara in a cozy trattoria in the Monti neighborhood."
        },
        {
            "title": "Vatican City Masterpieces",
            "morning": "Visit the Vatican Museums, marvel at the Sistine Chapel, and enter St. Peter's Basilica.",
            "afternoon": "Walk past Castel Sant'Angelo and cross the Ponte Sant'Angelo bridge over the Tiber River.",
            "evening": "Explore the vibrant nightlife and restaurants in Trastevere. Enjoy Roman-style pizza."
        },
        {
            "title": "Piazza Hopping & Fountains",
            "morning": "Start at the Spanish Steps, walk to the Trevi Fountain (throw a coin!), and see the Pantheon.",
            "afternoon": "Explore the beautiful Piazza Navona and admire Bernini's Fountain of the Four Rivers.",
            "evening": "Dine near Campo de' Fiori and sample local street food like Suppli (fried rice balls)."
        },
        {
            "title": "Appian Way & Catacombs",
            "morning": "Rent a bike and explore the ancient Appian Way (Via Appia Antica), Rome's oldest highway.",
            "afternoon": "Descend into the spooky Catacombs of San Callisto or San Sebastiano with a guide.",
            "evening": "Return to central Rome and enjoy gelato near the Borghese Gardens."
        },
        {
            "title": "Borghese Gallery & Trastevere Leisure",
            "morning": "Tour the Borghese Gallery to see sculptures by Bernini and paintings by Caravaggio.",
            "afternoon": "Stroll through the Villa Borghese park and enjoy a panoramic view of Rome from Pincio Hill.",
            "evening": "Spend your last evening wandering the winding alleys of Trastevere for a slow-paced Italian dinner."
        }
    ],
    "sydney": [
        {
            "title": "Harbor Highlights & Opera House",
            "morning": "Walk around Circular Quay, view the Sydney Harbour Bridge, and tour the Sydney Opera House.",
            "afternoon": "Stroll through the Royal Botanic Garden to Mrs Macquarie's Chair for iconic harbor views.",
            "evening": "Enjoy dinner and drinks at the historic Rocks district, exploring the old pub lanes."
        },
        {
            "title": "Coastal Walk to Bondi Beach",
            "morning": "Take the bus to Coogee Beach. Begin the spectacular Coogee-to-Bondi coastal walk.",
            "afternoon": "Arrive at Bondi Beach, take a dip in the Bondi Icebergs pool, and grab lunch at a beachside cafe.",
            "evening": "Head to Darling Harbour for dining by the water and watch the evening light show."
        },
        {
            "title": "Day Trip to Blue Mountains",
            "morning": "Take the train or a tour to Katoomba. Admire the Three Sisters rock formation at Echo Point.",
            "afternoon": "Experience the rides at Scenic World, including the world's steepest passenger railway.",
            "evening": "Return to Sydney. Relax with a hearty meal in Newtown, Sydney's bohemian dining hub."
        },
        {
            "title": "Manly Ferry & Northern Beaches",
            "morning": "Take the iconic public ferry from Circular Quay to Manly, enjoying views of Sydney Heads.",
            "afternoon": "Walk down the Corso, swim at Manly Beach, and take the short walk to scenic Shelly Beach.",
            "evening": "Enjoy fresh fish and chips on the beach or dine at a seaside bar before taking the ferry back."
        },
        {
            "title": "Taronga Zoo & Balmoral Beach",
            "morning": "Take a ferry to Taronga Zoo, enjoying wildlife encounters alongside unparalleled harbor views.",
            "afternoon": "Visit the peaceful Balmoral Beach, swim in the calm harbor waters, and have lunch at the Boathouse.",
            "evening": "Head to Surrey Hills for dinner at a trendy award-winning restaurant or bistro."
        }
    ],
    "cairo": [
        {
            "title": "The Pyramids & Sphinx",
            "morning": "Visit the Giza Plateau early. Tour the Great Pyramids and stand before the Great Sphinx.",
            "afternoon": "Take a camel ride through the desert sands. Visit the nearby Solar Boat Museum.",
            "evening": "Enjoy a traditional Egyptian grilled Kebab and Kofta dinner with views of the illuminated Pyramids."
        },
        {
            "title": "Egyptian Antiquities & Tahrir",
            "morning": "Explore the Grand Egyptian Museum (GEM) or the historic Egyptian Museum in Tahrir Square.",
            "afternoon": "Walk around Tahrir Square and cross the Nile River on the Qasr El Nil Bridge to Cairo Tower.",
            "evening": "Embark on a dinner cruise on the Nile River, enjoying traditional music and belly dancing."
        },
        {
            "title": "Historic Islamic Cairo",
            "morning": "Visit the Citadel of Saladin and admire the beautiful Alabaster Mosque of Muhammad Ali.",
            "afternoon": "Wander through the sprawling 14th-century bazaar, Khan el-Khalili. Stop at El Fishawy cafe for mint tea.",
            "evening": "Dine in a historic restaurant in Al-Muizz Street, surrounded by stunning Mamluk architecture."
        },
        {
            "title": "Coptic Cairo & Old Churches",
            "morning": "Tour Coptic Cairo, visiting the Hanging Church, Church of St. Sergius, and Ben Ezra Synagogue.",
            "afternoon": "Visit the National Museum of Egyptian Civilization (NMEC) to see the royal mummies.",
            "evening": "Relax in Al-Azhar Park, enjoying sunset views over the Cairo skyline, followed by dinner in the park."
        },
        {
            "title": "Day Trip to Alexandria",
            "morning": "Take a morning train to the Mediterranean city of Alexandria. Visit the Citadel of Qaitbay.",
            "afternoon": "Explore the modern Library of Alexandria (Bibliotheca Alexandrina) and stroll along the Corniche.",
            "evening": "Savor fresh Mediterranean seafood before taking the train back to Cairo."
        }
    ]
}

def generate_generic_itinerary(city: str, num_days: int) -> List[Dict[str, str]]:
    """Generates a structured template itinerary for a destination not in our database."""
    base_itinerary = [
        {
            "title": f"Discovering {city.title()}'s Core",
            "morning": f"Start your first day in {city.title()} by visiting the central square, historical monument, or local museum.",
            "afternoon": "Take a walking tour of the main downtown area, exploring local shops and sampling street food.",
            "evening": "Dine at a highly-rated local restaurant serving authentic regional cuisine."
        },
        {
            "title": "Art, Culture & Local Neighborhoods",
            "morning": "Visit a famous local museum, gallery, or botanical garden to learn about the region's heritage.",
            "afternoon": "Explore a trendy or historic neighborhood nearby, visiting local markets and artisan shops.",
            "evening": "Enjoy a scenic view of the city (rooftop bar, tower, or hill) and enjoy a quiet dinner."
        },
        {
            "title": "Outdoors & Adventure",
            "morning": "Embark on a morning excursion to a nearby national park, beach, or nature trail.",
            "afternoon": "Enjoy outdoor activities like hiking, boating, or cycling through scenic routes.",
            "evening": "Relax at a local cafe and have a casual dinner near your accommodation."
        },
        {
            "title": "Hidden Gems & Local Secrets",
            "morning": "Visit a lesser-known local attraction recommended by residents to avoid crowds.",
            "afternoon": "Participate in a local class (e.g., cooking class, craft workshop, or guided neighborhood tour).",
            "evening": "Join a food crawl or visit a night market to sample diverse local delicacies."
        },
        {
            "title": "Leisure & Shopping",
            "morning": "Have a slow morning, grab a late breakfast/brunch at a popular cafe.",
            "afternoon": "Shop for souvenirs, local art, or fashion items in the primary market street.",
            "evening": "Celebrate your final night with a premium dining experience at a waterfront or scenic restaurant."
        }
    ]
    
    itinerary = []
    for i in range(num_days):
        # Loop over the 5 templates using modulo to prevent IndexErrors
        base_day = base_itinerary[i % len(base_itinerary)]
        
        # If we are repeating the loop, adjust the day index and title slightly
        multiplier = (i // len(base_itinerary)) + 1
        day_title = base_day["title"]
        if multiplier > 1:
            day_title = f"{day_title} (Part {multiplier})"
            
        itinerary.append({
            "title": day_title,
            "morning": base_day["morning"],
            "afternoon": base_day["afternoon"],
            "evening": base_day["evening"]
        })
        
    return itinerary

def get_itinerary(
    city: str, 
    num_days: int, 
    travel_style: str, 
    api_key: str = "",
    **kwargs: Any
) -> List[Dict[str, Any]]:
    """
    Retrieves and filters a day-wise itinerary based on destination, length of stay, and travel style.
    Attempts live generation using Gemini if an API key is provided, falling back to local mock data.
    
    Args:
        city: Destination city name.
        num_days: Duration of the trip in days (1 to 14).
        travel_style: Travel style (e.g., Budget, Luxury, Adventure, Relaxed, Family).
        api_key: Optional Gemini API key.
        
    Returns:
        A list of dictionaries representing the itinerary for each day.
    """
    api_key = api_key or ""

    # 1. Try Live Gemini Generation if API Key is provided
    if api_key.strip():
        try:
            from services.gemini_service import generate_dynamic_itinerary  # noqa: PLC0415
            dynamic_plan = generate_dynamic_itinerary(city, num_days, travel_style, api_key)
            if dynamic_plan:
                return dynamic_plan
        except Exception as e:
            print(f"Failed to fetch dynamic itinerary, falling back: {e}")

    # 2. Fallback to Local Predefined / Template Itinerary
    normalized_city = city.strip().lower()
    
    if normalized_city in DESTINATION_ITINERARIES:
        base_list = DESTINATION_ITINERARIES[normalized_city]
        itinerary = []
        for i in range(num_days):
            if i < len(base_list):
                # Copy the dictionary to avoid mutating the master list
                itinerary.append(dict(base_list[i]))
            else:
                # Dynamically generate extra days by extending with local excursions/leisure
                extra_day_index = i - len(base_list) + 1
                itinerary.append({
                    "title": f"Deep Dive Excursion & Leisure (Day {i+1})",
                    "morning": f"Take a morning trip to a nearby town or scenic spot just outside {city.title()}.",
                    "afternoon": f"Enjoy a leisurely lunch at a countryside cafe, followed by souvenir shopping.",
                    "evening": f"Return to {city.title()} for a relaxed final evening at a local bistro."
                })
    else:
        itinerary = generate_generic_itinerary(city, num_days)
        
    # 3. Inject travel style tips/modifications to each day for fallback templates
    style_tips = {
        "budget": {
            "tip": "💡 Budget Tip: Walk or use public transit for this trip. Check for free museum hours and eat local street food or bakery specials.",
            "suffix_morning": " (Look for free entry/tours)",
            "suffix_evening": " (Eat at a budget-friendly local eatery)"
        },
        "luxury": {
            "tip": "💎 Luxury Tip: Consider booking a private driver or VIP fast-track tickets for these attractions. Book a table at a top-rated fine dining spot.",
            "suffix_morning": " (Private VIP entry recommended)",
            "suffix_evening": " (Fine dining reservation recommended)"
        },
        "adventure": {
            "tip": "🏃 Adventure Tip: Keep active! Walk between sights or rent a bicycle. Pack water, comfortable trail shoes, and a camera.",
            "suffix_morning": " (Active exploration on foot/bike)",
            "suffix_evening": " (Relax your muscles at a lively local hub)"
        },
        "relaxed": {
            "tip": "🧘 Relaxed Tip: Maintain a slow pace. Don't rush these activities; schedule a 1-2 hour cafe break to read or people-watch.",
            "suffix_morning": " (Take it slow, start late)",
            "suffix_evening": " (Unwind with a quiet, scenic dinner)"
        },
        "family": {
            "tip": "👨‍👩‍👧 Family Tip: Bring snacks, sunscreen, and take frequent rest stops. Many spots have child discounts or interactive exhibits.",
            "suffix_morning": " (Kid-friendly pace and paths)",
            "suffix_evening": " (Family-friendly dining options)"
        }
    }
    
    selected_style = travel_style.strip().lower()
    style_config = style_tips.get(selected_style, {"tip": "", "suffix_morning": "", "suffix_evening": ""})
    
    for idx, day in enumerate(itinerary):
        day["day_number"] = idx + 1
        
        # Append style-specific suffix to activities
        if style_config["suffix_morning"]:
            day["morning"] += style_config["suffix_morning"]
        if style_config["suffix_evening"]:
            day["evening"] += style_config["suffix_evening"]
            
        # Add style custom tip
        day["style_tip"] = style_config["tip"]
        
    return itinerary
