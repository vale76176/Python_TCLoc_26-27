import json
import os
import re
import sys


FIGMA_FILE_KEY = "LPWndbO8eHyADaqk0V5b8u"
EXPORT_PATH = "test_file.json"


def find_text_layers(node):
    if node.get("type") == "TEXT":
        yield node

    for child in node.get("children", []):
        yield from find_text_layers(child)


def fetch_figma_file():
    token = os.environ.get("FIGMA_TOKEN")
    if not token:
        print("FIGMA_TOKEN environment variable not set.")
        return False

    try:
        import requests
    except ImportError:
        print("The requests package is required to fetch a file from Figma.")
        return False

    url = f"https://api.figma.com/v1/files/{FIGMA_FILE_KEY}"
    response = requests.get(
        url,
        headers={"X-Figma-Token": token},
        timeout=30,
    )
    if response.status_code != 200:
        print(
            "Failed to fetch data from Figma. Check token is valid. "
            f"Status code: {response.status_code}"
        )
        return False

    with open(EXPORT_PATH, "w", encoding="utf-8") as export_file:
        json.dump(response.json(), export_file, indent=2)
    return True


def check_data(data):
    problems_found = False

    for page in data["document"]["children"]:
        print(page["name"])
        for frame in page.get("children", []):
            frame_name = frame["name"]
            if " / " not in frame_name:
                print("frame needs a name:", frame_name)
                problems_found = True

            for text in find_text_layers(frame):
                match = re.search(r"\[(\d+)\]", text["name"])
                if not match:
                    continue

                limit = int(match.group(1))
                character_count = len(text["characters"])
                if character_count > limit:
                    percentage_text = (
                        f"{round(character_count / limit * 100)}% of the limit"
                        if limit
                        else "exceeds a zero limit"
                    )
                    print(
                        "too long:",
                        frame_name,
                        "|",
                        text["name"],
                        character_count,
                        "/",
                        limit,
                        percentage_text,
                    )
                    problems_found = True

    if not problems_found:
        print("No problems found.")
    return problems_found


def main():
    choice = input(
        "Check the saved copy (1) or get a fresh one from Figma (2): "
    )
    while choice not in ("1", "2"):
        print("Please enter 1 or 2.")
        choice = input(
            "Check the saved copy (1) or get a fresh one from Figma (2): "
        )

    if choice == "2" and not fetch_figma_file():
        return 1

    try:
        with open(EXPORT_PATH, encoding="utf-8") as export_file:
            data = json.load(export_file)
    except FileNotFoundError:
        print(f"Can't find {EXPORT_PATH}. Is it in this folder?")
        return 1
    except json.JSONDecodeError:
        print(f"{EXPORT_PATH} isn't valid JSON. Try exporting it again.")
        return 1

    check_data(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
