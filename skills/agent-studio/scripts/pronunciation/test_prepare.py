import unittest
from prepare import prepare

source = "header\n---\n|0|S|図|AI|AIとMAILを二人が点検。人が点検。|\n"


class TestReading(unittest.TestCase):
    def test_context(self):
        output, edits = prepare(source, [[0,"。人が点検","。ひとが点検"]], {"AI":"エーアイ"})
        self.assertIn("|AI|エーアイとMAILを二人が点検。ひとが点検。|", output)
        self.assertEqual(len(edits), 1)

    def test_invalid(self):
        for rule in [[0,"人が点検","ひとが点検"], [0,"人が確認","ひとが確認"],
                     [1,"。人が点検","。ひとが点検"], [0,"人","ひと"]]:
            with self.assertRaises(ValueError):
                prepare(source,[rule],{})
        with self.assertRaises(ValueError):
            prepare(source,[],{"人":"ひと"})

    def test_count(self):
        for count in ("3","３","三"):
            line = source.replace("二人が点検。", count)
            with self.assertRaises(ValueError):
                prepare(line,[[0,"人が点検","ひとが点検"]],{})

    def test_dictionary_delimiter(self):
        for mark in ("|","\n","\r"):
            with self.assertRaises(ValueError):
                prepare(source,[],{"AI":"エー"+mark+"アイ"})

    def test_priority(self):
        output, _ = prepare(source,[[0,"AIと","アイと"]],{"AI":"エーアイ"})
        self.assertIn("|AI|アイとMAIL",output)

    def test_preserve(self):
        self.assertEqual(prepare(source,[],{}),(source,[]))


if __name__ == "__main__":
    unittest.main()
