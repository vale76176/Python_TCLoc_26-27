import csv
import json
import os

import requests

CSV_REPORT = "figma_text_issues.csv"
CSV_FIELDS = [
    "Issue",
    "Page",
    "Frame",
    "Text layer",
    "Characters",
    "Limit",
    "Percent of limit",
]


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
        print(
            "Failed to fetch data from Figma. Check token is valid. "
            f"Status code: {response.status_code}"
        )
        exit()

try:
    with open("test_file.json", "r") as f:
        data = json.load(f)
except FileNotFoundError:
    print("Can't find test_file.json. Is it in this folder?")
    exit()
except json.JSONDecodeError:
    print("test_file.json isn't valid JSON. Try exporting it again.")
    exit()

document = data["document"]
pages = document["children"]
problems_found = False
issues = []

for page in pages:
    print(page["name"])

    # A good frame name includes " / " to separate the page and frame names.
    for frame in page["children"]:
        if " / " not in frame["name"]:
            print("frame needs a name:", frame["name"])
            problems_found = True
            issues.append(
                {
                    "Issue": "frame_name",
                    "Page": page["name"],
                    "Frame": frame["name"],
                }
            )

        texts = find_text_layers(frame, [])
        for text in texts:
            name = text["name"]
            if "[" in name:
                limit = int(name.split("[")[1].split("]")[0])
                if len(text["characters"]) > limit:
                    ratio = len(text["characters"]) / limit
                    print(
                        "too long:",
                        frame["name"],
                        "|",
                        name,
                        len(text["characters"]),
                        "/",
                        limit,
                        round(ratio * 100),
                        "% of the limit",
                    )
                    problems_found = True
                    issues.append(
                        {
                            "Issue": "text_too_long",
                            "Page": page["name"],
                            "Frame": frame["name"],
                            "Text layer": name,
                            "Characters": len(text["characters"]),
                            "Limit": limit,
                            "Percent of limit": round(ratio * 100),
                        }
                    )

with open(CSV_REPORT, "w", newline="", encoding="utf-8") as report_file:
    writer = csv.DictWriter(report_file, fieldnames=CSV_FIELDS)
    writer.writeheader()
    writer.writerows(issues)

if not problems_found:
    print("No problems found.")

print(f"CSV report written to {CSV_REPORT}")
