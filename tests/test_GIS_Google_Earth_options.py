"""Google Earth GUI: say which styling options are not used yet (#1603); geocode with Nominatim when there is no
Google geocoder API key (the GUI always asked Google, which fails without a key)."""

from unittest.mock import patch

import pytest

try:
    import GIS_Google_pin_util
    import GIS_pipeline_util
except (ImportError, SystemExit):  # pragma: no cover - defensive
    pytest.skip("GIS dependencies not available", allow_module_level=True)


def test_defaults_use_no_unimplemented_option():
    assert GIS_Google_pin_util.unused_styling(group=0, icon="Pushpins", specific_icon="red", name=0, color=0) == []


def test_each_changed_option_is_named():
    out = GIS_Google_pin_util.unused_styling(group=1, icon="Shapes", specific_icon="circle", name=1, color=1)
    assert out == ["Icon for group of values", "ICON (Shapes, circle)", "NAME", "Color"]


def test_geocoder_is_google_only_with_a_key():
    with patch.object(GIS_pipeline_util, "has_google_api_key", return_value=True):
        assert GIS_pipeline_util.default_geocoder() == "Google"
    with patch.object(GIS_pipeline_util, "has_google_api_key", return_value=False):
        assert GIS_pipeline_util.default_geocoder() == "Nominatim"
