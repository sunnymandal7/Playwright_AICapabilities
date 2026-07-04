from playwright.sync_api import Locator

from Playwright_Project.Utils.AIHealer import get_healed_locator
from Playwright_Project.Utils.HealingEngine import heal_element


def find_element(page,locators: list, timeout=5000, hint: dict = None, element_name: str = "unknown"):

    """
       Added element_name parameter — give each element a clear label
       so AIHealer knows what it is looking for
       """

    # ----------------------------------------------------------
    # CHECK HEALED LOCATORS FIRST
    # Before even trying Phase 1, see if AI already fixed this
    # element in a previous run and saved the working locator
    # ----------------------------------------------------------
    healed = get_healed_locator(element_name)

    if healed:
        try:
            element = page.locator(healed)
            element.wait_for(state="visible", timeout=timeout)
            print(f"[LocatorHelper] Used previously healed locator for '{element_name}': {healed}")
            return element
        except:
            # healed locator no longer works either
            # app may have changed again — continue to Phase 1
            print(f"[LocatorHelper] Healed locator no longer works. Falling back to Phase 1...")

    # ----------------------------------------------------------
    # PHASE 1 — try manual locator list as normal
    # ----------------------------------------------------------
    last_error = None
    failed_list = []  # ← track failed locator strings for AIHealer

    for index, locator in enumerate(locators, start=1):
        try:
            element  = locator if isinstance(locator, Locator) else page.locator(locator)
            element.wait_for(state="visible", timeout=timeout)
            selector_only = str(locator).split('selector=')[-1].strip('>')
            print(f"Locator {index}/{len(locators)} PASSED: {selector_only}")
            return element

        except Exception as e:
            selector_only = str(locator).split('selector=')[-1].strip('>')
            print(f"Locator {index}/{len(locators)} FAILED: {selector_only}")
            failed_list.append(selector_only)
            last_error = e
            continue

    # raise Exception(
    #     f"All {len(locators)} locators failed.\n"
    #     f"Last error: {last_error}"
    # )

    # ------------------------------------------------------------------
    # All locators failed.
    # If a hint was provided, hand over to HealingEngine
    # If no hint was provided, raise exception as before.
    # ------------------------------------------------------------------
    if hint:
        print(f"[LocatorHelper] All locators failed. Handing over to HealingEngine...")
        return heal_element(page, hint, element_name=element_name, failed_locators=failed_list)
    else:
        raise Exception(
            f"[LocatorHelper] All {len(locators)} locators failed.\n"
            f"Last error: {last_error}"
        )