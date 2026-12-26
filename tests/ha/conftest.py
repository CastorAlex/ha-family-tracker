"""Enable the integration in an isolated HA instance."""

import pytest


@pytest.fixture(autouse=True)
def isolated_hass(hass, tmp_path, enable_custom_integrations):
    hass.config.config_dir = str(tmp_path)
