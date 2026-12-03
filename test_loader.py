import unittest
from types import SimpleNamespace

from geopy.exc import GeocoderTimedOut
import pandas as pd

from loader import build_geo_dataframe, fetch_location_data


class StubGeolocator:
    def __init__(self, locations):
        self.locations = locations

    def geocode(self, query):
        result = self.locations.get(query)
        if isinstance(result, Exception):
            raise result
        return result


class TestLoader(unittest.TestCase):
    def test_valid_locations(self):
        locations = [
            "Museum of Modern Art",
            "USS Alabama Battleship Memorial Park",
        ]
        geolocator = StubGeolocator(
            {
                locations[0]: SimpleNamespace(
                    latitude=40.7618552,
                    longitude=-73.9782438,
                    raw={"type": "museum"},
                ),
                locations[1]: SimpleNamespace(
                    latitude=30.684373,
                    longitude=-88.015316,
                    raw={"type": "park"},
                ),
            }
        )

        result = build_geo_dataframe(geolocator, locations)

        self.assertEqual(result["location"].tolist(), locations)
        self.assertAlmostEqual(result.loc[0, "latitude"], 40.7618552)
        self.assertAlmostEqual(result.loc[0, "longitude"], -73.9782438)
        self.assertEqual(result.loc[0, "type"], "museum")
        self.assertAlmostEqual(result.loc[1, "latitude"], 30.684373)
        self.assertAlmostEqual(result.loc[1, "longitude"], -88.015316)
        self.assertEqual(result.loc[1, "type"], "park")

    def test_invalid_location(self):
        name = "asdfqwer1234"
        result = fetch_location_data(StubGeolocator({}), name)

        self.assertEqual(result["location"], name)
        self.assertTrue(pd.isna(result["latitude"]))
        self.assertTrue(pd.isna(result["longitude"]))
        self.assertTrue(pd.isna(result["type"]))

    def test_geocoder_error_returns_missing_location_data(self):
        name = "temporarily unavailable"
        geolocator = StubGeolocator({name: GeocoderTimedOut("request timed out")})
        result = fetch_location_data(geolocator, name)

        self.assertEqual(result["location"], name)
        self.assertTrue(pd.isna(result["latitude"]))
        self.assertTrue(pd.isna(result["longitude"]))
        self.assertTrue(pd.isna(result["type"]))


if __name__ == "__main__":
    unittest.main()
