# Python_TCLoc_26-27

## Figma text checker

`figma_text_checker.py` checks a saved `test_file.json` export for frame naming and text-length issues. Choose option 1 to use the saved file, or option 2 to fetch the Figma file using a `FIGMA_TOKEN` environment variable. The script requires the `requests` Python package.

The checker also writes `figma_text_issues.csv` in the current directory. It contains one row for each frame naming issue and each text layer that exceeds its character limit; the file is written with headers even when there are no issues.

