import unittest

from htmlnode import HTMLNode
from leafnode import LeafNode

class TestLeafNode(unittest.TestCase):
    def test_create_with_children_should_raise_value_error(self):
        with self.assertRaises(ValueError):
            LeafNode("a", "a", [HTMLNode()])

    # def test_create_with_no_value_should_raise_value_error(self):
    #     with self.assertRaises(ValueError):
    #         LeafNode("v", "")

    def test_create_with_no_tag_should_not_raise(self):
        LeafNode("", "v")

    def test_to_html_with_no_tag_returns_raw_string(self):
        raw_text = "Raw text"
        self.assertEqual(LeafNode("", raw_text).to_html(), raw_text)

    def test_to_html_with_tag_returns_wrapped_tag(self):
        expected_result = "<p>This is a paragraph of text.</p>"
        self.assertEqual(LeafNode("p", "This is a paragraph of text.").to_html(),
                         expected_result)

    def test_to_html_with_tag_and_porps_returns_wrapped_propped_tag(self):
        expected_result = '<a href="https://www.google.com">Click me!</a>'
        self.assertEqual(LeafNode("a", "Click me!", [],
                                  {"href": "https://www.google.com"}).to_html(),
                                  expected_result)
