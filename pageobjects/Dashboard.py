from pageobjects.orderhistory import orderhistory


class Dashboard:

    def __init__(self, page):
        self.page = page

    def selectorder(self):
        self.page.get_by_role("button", name="ORDERS").click()
        orderhistoryPage = orderhistory(self.page)
        return orderhistoryPage
