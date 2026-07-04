# pytest --tracing on --html=Reports/evicence.html -v

import json

import pytest
from playwright.sync_api import Playwright, expect, Page

from Utils.APIBase import APIBase
from pageobjects.Dashboard import Dashboard
from pageobjects.Login import Login

with open("Data/credentials.json") as f:
    test_data = json.load(f)
    testData_List = test_data["user_credentials"]


@pytest.mark.parametrize('user_credentials', testData_List)
def test_APIE2E(playwright:Playwright,browserInstance, user_credentials):
    username = user_credentials["username"]
    password = user_credentials["password"]
    #Create order with API
    API_Utils = APIBase()
    orderID = API_Utils.createOrder(playwright, user_credentials)
    print(orderID)
    loginpage = Login(browserInstance)
    loginpage.navigate()
    dashboardpage = loginpage.login(username, password)
    orderHistoryPage = dashboardpage.selectorder()
    orderDetailsPage = orderHistoryPage.selectorder(orderID)
    orderDetailsPage.verifyOrderMessage()
