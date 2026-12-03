"""GIS distance from a specific location, with a csv that is not geocoded yet: the geocoder is called with its
real signature. It used to pass the encoding as the 'area' argument, leave out 'restrict' and 'encodingValue'
(TypeError), and unpack two of its four results."""

from unittest.mock import patch

import pytest

try:
    import GIS_distance_util
except (ImportError, SystemExit):  # pragma: no cover - defensive
    pytest.skip("GIS_distance_util dependencies not available", allow_module_level=True)


def test_geocode_locations_matches_the_geocoder_signature():
    with patch.object(GIS_distance_util.GIS_geocode_util, "geocode", autospec=True) as geocode:
        geocode.return_value = ("geo.csv", "not_found.csv", "not_found_all.csv", "geo.kml")
        out = GIS_distance_util.geocode_locations(
            None,
            [["Atlanta"]],
            inputFilename="in.csv",
            outputDir="/out",
            locationColumnName="Location",
            geocoder="Nominatim",
            encodingValue="utf-8",
        )
    assert out == ("geo.csv", "not_found.csv")
    kwargs = geocode.call_args.kwargs
    assert kwargs["encodingValue"] == "utf-8"
    assert kwargs["country_bias"] == "" and kwargs["area"] == "" and kwargs["restrict"] is False


def test_geocode_locations_without_internet_gives_empty_names():
    with patch.object(GIS_distance_util.GIS_geocode_util, "geocode", autospec=True) as geocode:
        geocode.return_value = ("", "", "", "")
        assert GIS_distance_util.geocode_locations(
            None,
            [["x"]],
            inputFilename="in.csv",
            outputDir="/o",
            locationColumnName="Location",
            geocoder="Nominatim",
            encodingValue="utf-8",
        ) == (
            "",
            "",
        )
