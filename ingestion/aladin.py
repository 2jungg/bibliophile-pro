import os
import requests
import json

class AladinClient:
    def __init__(self, ttb_key=None):
        self.ttb_key = ttb_key or os.environ.get("ALADIN_TTB_KEY")
        self.base_url = "http://www.aladin.co.kr/ttb/api"

    def search_books(self, query, query_type="Keyword", max_results=10):
        if not self.ttb_key:
            print("Warning: ALADIN_TTB_KEY not set. Returning empty list.")
            return []
            
        endpoint = f"{self.base_url}/ItemSearch.aspx"
        params = {
            "ttbkey": self.ttb_key,
            "Query": query,
            "QueryType": query_type,
            "MaxResults": max_results,
            "start": 1,
            "SearchTarget": "Book",
            "output": "js",
            "Version": "20131101"
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            # Aladin returns JSON-like but sometimes with semicolon or extra chars
            data = response.json()
            return data.get("item", [])
        except Exception as e:
            print(f"Error fetching from Aladin: {e}")
            return []

    def get_item_list(self, query_type="ItemNewAll", max_results=50):
        if not self.ttb_key:
            return []
            
        endpoint = f"{self.base_url}/ItemList.aspx"
        params = {
            "ttbkey": self.ttb_key,
            "QueryType": query_type,
            "MaxResults": max_results,
            "start": 1,
            "SearchTarget": "Book",
            "output": "js",
            "Version": "20131101"
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("item", [])
        except Exception as e:
            print(f"Error fetching list from Aladin: {e}")
            return []
