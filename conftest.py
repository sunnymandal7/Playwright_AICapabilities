import pytest
from playwright.sync_api import Playwright


#all fixtures declared here have access to all the file in the project directory
# runs once before whole execution begins and returns the same thing
@pytest.fixture(scope="session")
def user_credentials(request):
    return request.param

def pytest_addoption(parser):
    parser.addoption(
        "--browser_name", action="store", default="chrome", help="Pass browser name for execution"
    )

@pytest.fixture
def browserInstance(playwright:Playwright, request):
    browser_name = request.config.getoption("browser_name")
    if browser_name == "chrome":
        browser = playwright.chromium.launch(headless=False)
    elif browser_name == "edge":
        browser = playwright.chromium.launch(channel="msedge", headless=False)
    context = browser.new_context()
    context.tracing.start(
        screenshots=True,
        snapshots=True,
        sources=True)
    page = context.new_page()
    yield page
    # to close the context to free up the memory
    context.tracing.stop(path="trace.zip")
    context.close()
    browser.close()