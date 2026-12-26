"""Test isolation for this integration, which has no hardware dependencies."""

import pytest


@pytest.fixture(autouse=True, scope="session")
def mock_bluetooth_adapters():
    """Do not initialize the upstream Bluetooth-only fixture.

    pytest-homeassistant-custom-component 0.13.375 patches a removed
    habluetooth.util.recover_adapter symbol in its autouse fixture. No test
    here loads Bluetooth; leave that unrelated hardware stack untouched.
    The HA tests assert Bluetooth was not loaded.
    """
