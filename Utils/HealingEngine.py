from Playwright_Project.Utils.AIHealer import ai_heal


def heal_element(page, hint: dict, element_name: str = "unknown", failed_locators: list = []):
    """
        Examples of hint:
        {"type": "input", "attribute": "placeholder", "value": "email"}
        {"type": "button", "attribute": "text", "value": "login"}
        {"type": "input", "attribute": "type", "value": "password"}
    """

    print(f"\n[HealingEngine] All locators failed. Starting DOM scan...")
    print(f"[HealingEngine] Looking for: {hint}")

    element_type = hint.get("type")  # e.g. "input", "button"
    attribute = hint.get("attribute")  # e.g. "placeholder"
    value = hint.get("value")  # e.g. "email"

    # ------------------------------------------------------------------
    # This is the JavaScript injected into the live browser
    # It runs inside the browser and scans all elements on the page
    # We pass element_type, attribute, value into it as arguments.
    # ------------------------------------------------------------------
    js_script = """
        (args) => {
            const type      = args[0];   // e.g. "input"
            const attribute = args[1];   // e.g. "placeholder"
            const value     = args[2];   // e.g. "email"

            // get all elements of the given type on the page
            const elements = document.querySelectorAll(type);

            for (let el of elements) {

                if (attribute === "text") {
                    // for buttons — check visible text content
                    if (el.innerText.toLowerCase().includes(value.toLowerCase())) {
                        // give the element a unique id so Playwright can find it
                        el.setAttribute("data-healed", "true");
                        return true;
                    }
                } else {
                    // for inputs — check placeholder, type, name, id etc
                    const attrValue = el.getAttribute(attribute) || "";
                    if (attrValue.toLowerCase().includes(value.toLowerCase())) {
                        el.setAttribute("data-healed", "true");
                        return true;
                    }
                }
            }
            return false;  // nothing found
        }
    """

    # run the javascript in the browser, passing our hint values as arguments
    found = page.evaluate(js_script, [element_type, attribute, value])

    if found:
        # JavaScript tagged the element with data-healed="true"
        # Now Playwright picks it up using that tag
        healed_locator = page.locator("[data-healed='true']")
        print(f"[HealingEngine] Element found via DOM scan!")
        print(f"[HealingEngine] Hint used: type='{element_type}' {attribute}='{value}'")
        print(f"[HealingEngine] Add a proper locator for this element to avoid healing next time\n")
        return healed_locator
    else:
        # ----------------------------------------------------------------
        # DOM scan also failed — hand over to Phase 4
        # ----------------------------------------------------------------
        print(f"[HealingEngine] DOM scan failed. Escalating to AI healing...")
        return ai_heal(page, element_name, failed_locators)