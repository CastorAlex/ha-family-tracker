"""Configure one household through Home Assistant's UI."""

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import DOMAIN


class FamilyTrackerConfigFlow(ConfigFlow, domain=DOMAIN):
    """Confirm the local, synthetic-data-only development integration."""

    VERSION = 1

    async def async_step_user(self, user_input=None) -> ConfigFlowResult:
        """Create a single entry, including when two flows race."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        if user_input is not None:
            return self.async_create_entry(title="Family Tracker", data={})
        return self.async_show_form(step_id="user")
