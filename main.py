from twilio.rest import Client
from datetime import datetime, timedelta


import requests

STOCK = "TSLA"
COMPANY_NAME = "Tesla Inc"
STOCK_DIFFERENCE_LIMIT = 0.05

STOCK_ENDPOINT = "https://www.alphavantage.co/query"
NEWS_ENDPOINT = "https://newsapi.org/v2/everything"

MY_STOCK_API_KEY = ""
MY_NEWS_API_KEY = ""

account_sid = ""
auth_token = ""

daily_stock = {}
stock_difference = 0


## STEP 2: Use https://newsapi.org/docs/endpoints/everything
# Instead of printing ("Get News"), actually fetch the first 3 articles for the COMPANY_NAME.
#HINT 1: Think about using the Python Slice Operator

def fetch_news():
    news_parameters = {
        "q": COMPANY_NAME,
        "apiKey": MY_NEWS_API_KEY
    }

    response = requests.get(NEWS_ENDPOINT, params=news_parameters)
    response.raise_for_status()

    news = response.json()["articles"][:3]

    ## STEP 3: Use twilio.com/docs/sms/quickstart/python
    # Send a separate message with each article's title and description to your phone number.
    # HINT 1: Consider using a List Comprehension.

    global stock_difference
    if stock_difference < 0:
        icon = "🔺"
    else:
        icon = "🔻"
    client = Client(account_sid, auth_token)
    for article in news:
        # print(article)
        message = client.messages.create(
            body=f"{STOCK}: {icon}{abs(stock_difference)}%\n{article["title"]}",
            from_="",
            to=""
        )

        # Optional: Format the SMS message like this:
        """
        TSLA: 🔺2%
        Headline: Were Hedge Funds Right About Piling Into Tesla Inc. (TSLA)?. 
        Brief: We at Insider Monkey have gone over 821 13F filings that hedge funds and prominent investors are required to file by the SEC The 13F filings show the funds' and investors' portfolio positions as of March 31st, near the height of the coronavirus market crash.
        or
        "TSLA: 🔻5%
        Headline: Were Hedge Funds Right About Piling Into Tesla Inc. (TSLA)?. 
        Brief: We at Insider Monkey have gone over 821 13F filings that hedge funds and prominent investors are required to file by the SEC The 13F filings show the funds' and investors' portfolio positions as of March 31st, near the height of the coronavirus market crash.
        """

        # Code below contains too many characters to send it on trial account on Twilio
        # message = client.messages.create(
        #     body=f"{STOCK}: {icon}{abs(stock_difference)}%\n{article["title"]}\n{article["description"]}",
        #     from_="",
        #     to=""
        # )
        print(message.status)

# Finding available day when data stock is missing
def check_day_before(date):
    day = datetime.strptime(date, '%Y-%m-%d').date()
    one_day_before = day - timedelta(days=1)
    try:
        global daily_stock
        day_before_closing = float(daily_stock[one_day_before.__str__()]["4. close"])
    except KeyError:
        return check_day_before(one_day_before.strftime('%Y-%m-%d'))
    else:
        return day_before_closing

## STEP 1: Use https://newsapi.org/docs/endpoints/everything
# When STOCK price increase/decreases by 5% between yesterday and the day before yesterday then print("Get News").
#HINT 1: Get the closing price for yesterday and the day before yesterday. Find the positive difference between the two prices. e.g. 40 - 20 = -20, but the positive difference is 20.
#HINT 2: Work out the value of 5% of yerstday's closing stock price.

def check_stock():
    stock_parameters = {
        "function": "TIME_SERIES_DAILY",
        "symbol": STOCK,
        "apikey": MY_STOCK_API_KEY
    }

    response = requests.get(STOCK_ENDPOINT, params=stock_parameters)
    response.raise_for_status()

    global daily_stock
    daily_stock = response.json()["Time Series (Daily)"]

    yesterday = datetime.today().date() - timedelta(days=1)
    day_before = yesterday - timedelta(days=1)

    try:
        yesterday_closing = float(daily_stock[yesterday.__str__()]["4. close"])
        day_before_closing = float(daily_stock[day_before.__str__()]["4. close"])
    except KeyError as msg:
        day_before_closing = float(check_day_before(msg.args[0]))
    finally:
        closing_difference = round(yesterday_closing - day_before_closing, 4)

    global stock_difference
    stock_difference = int(round(closing_difference/yesterday_closing*100,0))

    if abs(closing_difference) >= STOCK_DIFFERENCE_LIMIT * yesterday_closing:
        # print("Get News")
        fetch_news()


if datetime.today().date().weekday() in range(1,6):
    check_stock()
