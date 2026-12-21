import pytest
from playwright.sync_api import Page

from openbeheer.utils.gherkin_e2e import GherkinRunner


@pytest.mark.e2e
def test_scenario_navigates_ptc_module(page: Page, runner: GherkinRunner):
    _ = runner

    _.given.api_config_exists()
    _.given.user_exists()
    _.given.ztc_service_exists()  # ZTC modules is the default so should always be configured.
    _.given.catalogus_exists()  # ZTC modules is the default so should always be configured.

    _.when.user_logs_in(page)
    _.when.user_clicks_on_button(page, "PTC (producttypen)")

    _.then.page_should_contain_text(page, "Producttypen")
    _.then.page_should_contain_text(page, "Naam")
    _.then.page_should_contain_text(page, "Aanmaak Datum")
    _.then.page_should_contain_text(page, "Gepubliceerd")
    _.then.page_should_contain_text(page, "Parkeervergunning")

    page.screenshot(
        path="../docs/manual/_assets/test_scenario_navigate_producttype_list.png"
    )
