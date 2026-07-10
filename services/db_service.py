import sqlite3
import os
from typing import List, Dict, Any

# Path to SQLite database file
DB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DB_PATH = os.path.join(DB_DIR, "trips.db")

def init_db() -> None:
    """Initializes the database and creates the saved_trips table if it doesn't exist."""
    # Ensure data/ directory exists
    os.makedirs(DB_DIR, exist_ok=True)
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS saved_trips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                destination TEXT NOT NULL,
                budget REAL NOT NULL,
                num_days INTEGER NOT NULL,
                travel_style TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
    except Exception as e:
        print(f"Error initializing database: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

def save_trip(destination: str, budget: float, num_days: int, travel_style: str) -> bool:
    """
    Saves a trip configuration to SQLite.
    
    Args:
        destination: Destination city.
        budget: Total budget in USD.
        num_days: Duration of stay in days.
        travel_style: Travel style tag.
        
    Returns:
        True if successfully saved, False otherwise.
    """
    init_db()  # Ensure table is initialized
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO saved_trips (destination, budget, num_days, travel_style) VALUES (?, ?, ?, ?)",
            (destination.strip(), budget, num_days, travel_style.strip())
        )
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error saving trip: {e}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

def get_saved_trips() -> List[Dict[str, Any]]:
    """
    Fetches all saved trips from the database.
    
    Returns:
        A list of dictionaries representing the saved trips.
    """
    init_db()
    
    trips = []
    try:
        conn = sqlite3.connect(DB_PATH)
        # Configure row factory to return dict-like objects
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM saved_trips ORDER BY created_at DESC")
        rows = cursor.fetchall()
        
        for row in rows:
            trips.append({
                "id": row["id"],
                "destination": row["destination"],
                "budget": row["budget"],
                "num_days": row["num_days"],
                "travel_style": row["travel_style"],
                "created_at": row["created_at"]
            })
    except Exception as e:
        print(f"Error getting saved trips: {e}")
    finally:
        if 'conn' in locals():
            conn.close()
            
    return trips

def delete_saved_trip(trip_id: int) -> bool:
    """
    Deletes a saved trip by ID.
    
    Args:
        trip_id: The ID of the trip to delete.
        
    Returns:
        True if successfully deleted, False otherwise.
    """
    init_db()
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM saved_trips WHERE id = ?", (trip_id,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error deleting saved trip: {e}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()
