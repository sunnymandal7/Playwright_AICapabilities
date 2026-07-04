from pageobjects.orderDetails import orderDetails


class orderhistory:

    def __init__(self, page):
        self.page = page


    def selectorder(self, orderID):
        row = self.page.locator("tr").filter(has_text=orderID)
        row.get_by_role("button", name="View").click()
        orderDetailsPage = orderDetails(self.page)
        return orderDetailsPage