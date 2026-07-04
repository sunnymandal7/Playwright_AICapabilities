from playwright.sync_api import Playwright


ordersPayLoad = {"orders":[{"country": "India", "productOrderedId": "6960eac0c941646b7a8b3e68"}]}
token = ""

class APIBase:

    def getToken(self, playwright:Playwright, user_credentials):
        username = user_credentials["username"]
        password = user_credentials["password"]
        api_request_context = playwright.request.new_context(base_url="https://rahulshettyacademy.com")
        #payload, header data
        response = api_request_context.post("api/ecom/auth/login",
                                 data={"userEmail": username, "userPassword": password})
        assert response.ok
        responseBody = response.json()
        # print(responseBody)
        return responseBody["token"]

    def createOrder(self, playwright:Playwright, user_credentials):
        token = self.getToken(playwright, user_credentials)
        api_request_context = playwright.request.new_context(base_url="https://rahulshettyacademy.com")
        response = api_request_context.post("api/ecom/order/create-order",
                                 data = ordersPayLoad,
                                 headers = {"Authorization":token,
                                 "Content-Type":"application/json"
                                            })

        # print(response.json())
        response_json = response.json()
        orderid = response_json["orders"][0]
        # print(orderid)
        return orderid

