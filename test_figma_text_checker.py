import contextlib
import io
import unittest

from figma_text_checker import check_data


class CheckDataTests(unittest.TestCase):
    def test_reports_bad_frame_name_and_nested_text_over_limit(self):
        data = {
            "document": {
                "children": [
                    {
                        "name": "Page 1",
                        "children": [
                            {
                                "name": "Unnamed frame",
                                "children": [
                                    {
                                        "type": "GROUP",
                                        "children": [
                                            {
                                                "type": "TEXT",
                                                "name": "Button [3]",
                                                "characters": "four",
                                            }
                                        ],
                                    }
                                ],
                            }
                        ],
                    }
                ]
            }
        }
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            problems_found = check_data(data)

        self.assertTrue(problems_found)
        self.assertIn("frame needs a name: Unnamed frame", output.getvalue())
        self.assertIn("Button [3] 4 / 3", output.getvalue())

    def test_reports_when_no_problems_are_found(self):
        data = {
            "document": {
                "children": [
                    {
                        "name": "Page 1",
                        "children": [
                            {
                                "name": "Page 1 / Header",
                                "children": [
                                    {
                                        "type": "TEXT",
                                        "name": "Button [10]",
                                        "characters": "OK",
                                    }
                                ],
                            }
                        ],
                    }
                ]
            }
        }
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            problems_found = check_data(data)

        self.assertFalse(problems_found)
        self.assertIn("No problems found.", output.getvalue())


if __name__ == "__main__":
    unittest.main()
