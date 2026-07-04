from pageobjects.Dashboard import Dashboard

from Playwright_Project.Utils.LocatorHelper import find_element


class Login:

    def __init__(self, page):
        self.page = page
        # self.username = page.get_by_placeholder("email@example.com") # correct selector
        self.username_locator = [
            page.get_by_role("textbox", name="name"), # intentionally broken correct value = email
            # page.get_by_placeholder("email@example.com"),
            # page.locator("//input[@id='userEmail']")
            page.get_by_placeholder("Object"),                 # intentionally broken
            page.locator("//input[@class='alsoBroken']")       # intentionally broken
        ]
        self.password = page.get_by_placeholder("enter your passsword")
        self.login_button = page.get_by_role("button", name="login")


    def navigate(self):
        self.page.goto("https://rahulshettyacademy.com/client")

    def login(self, username, password):
        # self.username.fill(username)
        find_element(self.page, self.username_locator, hint={"type": "input", "attribute": "placeholder", "value": "email"}, element_name="username_field").fill(username)   # username_field is a name given by user so that AI is able to understand wht to look for
        # below is the broken selector so that the DOM scan also fails and it goes to the AI
        # find_element(self.page, self.username_locator, hint={"type": "inputs", "attribute": "placeholders", "value": "xyznonexistent"}, element_name="username_field").fill(username)
        self.password.fill(password)
        self.login_button.click()
        dashboardpage = Dashboard(self.page)
        return dashboardpage
