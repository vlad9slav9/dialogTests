import pytest

from config.settings import settings
from pages.login_page import LoginPage


def pytest_addoption(parser):
    parser.addoption(
        "--browser_name",
        action="store",
        help="Choose browser: gost, yandex, or default",
    )
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run browser in headless mode",
    )


@pytest.fixture(scope="session")
def base_url():
    return settings.base_url


@pytest.fixture(scope="session")
def browser(playwright, request):
    browser_name = request.config.getoption("browser_name")
    headless = request.config.getoption("headless")

    browser_path = settings.browser_path(browser_name)

    if browser_path:
        browser = playwright.chromium.launch(
            executable_path=browser_path, headless=headless
        )
    else:
        browser = playwright.chromium.launch(headless=headless)

    yield browser
    browser.close()


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "ignore_https_errors": True,
    }


@pytest.fixture(scope="function")
def login_page(page):
    login_page = LoginPage(page)
    login_page.navigate()
    yield login_page


@pytest.fixture(scope="function")
def responsible_user(login_page):
    responsible_user = login_page.login_with_responsible()
    yield responsible_user


@pytest.fixture(scope="function")
def doc_edit_page(responsible_user):
    """Страница создания/редактирования документа (после авторизации)."""
    from pages.document_edit_page import DocumentEditPage

    return DocumentEditPage(responsible_user.page)
