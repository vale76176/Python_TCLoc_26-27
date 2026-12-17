#this file checks the exported json file for errors in naming and text length. 
import json
import os
import requests

def find_text_layers(node, found):
    if node["type"] == "TEXT":
        found.append(node)
    for child in node.get("children", []):
        find_text_layers(child, found)
    return found

choice = input("Check the saved copy (1) or get a fresh one from Figma (2): ")
while choice not in ["1", "2"]:
    print("Please enter 1 or 2.")
    choice = input("Check the saved copy (1) or get a fresh one from Figma (2): ")
if choice == "2":
    token = os.environ.get("FIGMA_TOKEN")
    if not token:
        print("FIGMA_TOKEN environment variable not set.")
        exit()
    file_key = "LPWndbO8eHyADaqk0V5b8u"
    url = f"https://api.figma.com/v1/files/{file_key}"
    headers = {"X-Figma-Token": token}
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        data = response.json()
        with open("test_file.json", "w") as f:
            json.dump(data, f, indent=2)
    else:
        print(f"Failed to fetch data from Figma. Check token is valid. Status code: {response.status_code}")
        exit()
try:
    with open('test_file.json', 'r') as f:
        data = json.load(f)
except FileNotFoundError:
    print("Can't find test_file.json. Is it in this folder?")
    exit()
except json.JSONDecodeError:
    print("test_file.json isn't valid JSON. Try exporting it again.")
    exit()

document = data['document']
pages = document["children"]
problems_found = False
for page in pages:
    print(page["name"])
    #a good frame name should have a " / " in it, separating the page name from the frame name.
    for frame in page["children"]:
        if " / " not in frame["name"]:
            print("frame needs a name:", frame["name"])
            problems_found = True
        texts = find_text_layers(frame, [])

        for t in texts: 
            name = t["name"]
            if "[" in name:
                limit = int(name.split("[")[1].split("]")[0])
                if len(t["characters"]) > limit:
                    ratio = len(t["characters"]) / limit
                    print("too long:", frame["name"], "|", name, len(t["characters"]), "/", limit, round(ratio * 100), "% of the limit")
                    problems_found = True

if not problems_found:
    print("No problems found.")