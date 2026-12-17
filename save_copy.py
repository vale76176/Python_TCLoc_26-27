import os
import json
import requests
token = os.environ["FIGMA_TOKEN"]
print(len(token))
file_key = "LPWndbO8eHyADaqk0V5b8u"
url = "https://api.figma.com/v1/files/" + file_key
print(url)
headers = {"X-Figma-Token": token}
response = requests.get(url, headers=headers)
print(response.status_code)
data = response.json()
with open("test_file.json", "w") as f:
    json.dump(data, f, indent=2)
    

