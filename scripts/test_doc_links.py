import unittest
from pathlib import PurePosixPath

from check_doc_links import broken_links


class MarkdownLinksTest(unittest.TestCase):
    def test_local_image_fragment_and_external_link(self):
        source = PurePosixPath("docs/guide.md")
        text = "[Read](../README.md#setup) ![Demo](demo%20image.png) [Web](https://example.invalid)"
        targets = {"README.md", "docs/demo image.png"}
        self.assertEqual(list(broken_links(source, text, targets)), [])
        targets.remove("docs/demo image.png")
        self.assertEqual(
            list(broken_links(source, text, targets)),
            ["docs/guide.md:1: missing docs/demo image.png"],
        )


if __name__ == "__main__":
    unittest.main()
