import requests
import os
from dotenv import load_dotenv

load_dotenv()


class Quote:
    def __init__(self):
        self.api_key = os.getenv('QUOTES_API_KEY')
        self.url=os.getenv('QUOTES_ENDPOINT')


        self.response = requests.get(
            self.url,
            headers={'X-Api-Key': self.api_key},
            timeout=10,
        )

        self.quot_dic= self.response.json()[0]


    def quotation(self):
        return self.quot_dic['quote']

    def author(self):
        return self.quot_dic['author']



#
# quote = Quote()
#
# print(quote.quot_dic)
# print(quote.quotation())
# print(quote.author())