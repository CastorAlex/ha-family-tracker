"""Configure one household through Home Assistant's UI."""

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import config_validation as cv
import probatio

from .const import DOMAIN


class FamilyTrackerConfigFlow(ConfigFlow, domain=DOMAIN):
    """Confirm the local, private integration."""

    VERSION = 1

    async def async_step_user(self, user_input=None) -> ConfigFlowResult:
        """Create a single entry, including when two flows race."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        if user_input is not None:
            return self.async_create_entry(title="Family Tracker", data={"initialized": False})
        return self.async_show_form(step_id="user")

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return AccessOptions()


class AccessOptions(OptionsFlow):
    async def async_step_init(self, user_input=None):
        choices = {
            u.id: f"{u.name} ({u.id[-8:]})"
            for u in await self.hass.auth.async_get_users()
            if u.is_active and not u.is_admin and not u.system_generated
        }
        if user_input is not None:
            members = user_input.get("members", [])
            if isinstance(members, list) and all(
                isinstance(i, str) and i in choices for i in members
            ):
                return self.async_create_entry(title="", data={"members": members})
        selected = [i for i in self.config_entry.options.get("members", []) if i in choices]
        return self.async_show_form(
            step_id="init",
            data_schema=probatio.Schema(
                {probatio.Optional("members", default=selected): cv.multi_select(choices)}
            ),
        )
