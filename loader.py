'''
Script to load geographical data into a pandas DataFrame, and save it as a CSV file.
'''

from geopy.exc import GeopyError
from geopy.geocoders import Nominatim
import pandas as pd


def get_geolocator(agent='h501-student'):
    """
    Initiate a Nominatim geolocator instance given an `agent`.

    Parameters
    ----------
    agent : str, optional
        Agent name for Nominatim, by default 'h501-student'
    """
    return Nominatim(user_agent=agent)


def fetch_location_data(geolocator, loc):
    """Fetch coordinates and feature type for one location."""
    try:
        location = geolocator.geocode(loc)
    except GeopyError:
        location = None

    if location is None:
        return {
            "location": loc,
            "latitude": pd.NA,
            "longitude": pd.NA,
            "type": pd.NA,
        }

    return {
        "location": loc,
        "latitude": location.latitude,
        "longitude": location.longitude,
        "type": location.raw.get("type", pd.NA),
    }


def build_geo_dataframe(geolocator, locations):
    """Build a DataFrame containing geocoding results for the locations."""
    return pd.DataFrame(
        [fetch_location_data(geolocator, loc) for loc in locations]
    )


if __name__ == "__main__":
    geo = get_geolocator()

    locations = ["Museum of Modern Art", "iuyt8765(*&)", "Alaska", "Franklin's Barbecue", "Burj Khalifa"]

    df = build_geo_dataframe(geo, locations)

    df.to_csv("./geo_data.csv", index=False)
