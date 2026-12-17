# Python_TCLoc_26-27

## Figma text checker

Run `python3 figma_text_checker.py` and choose option 1 to check a `test_file.json`
Figma export in this folder, or option 2 to fetch the configured Figma file.
Fetching requires the `requests` package and a `FIGMA_TOKEN` environment
variable. The checker reports frame names missing ` / ` and text layers that
exceed the numeric character limit in their name, such as `Button [20]`.