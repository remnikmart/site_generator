import unittest

from htmlnode import HTMLNode

class TestHTMLNode(unittest.TestCase):
    def test_props_to_html_empty(self):
        node = HTMLNode(props={})
        self.assertEqual(node.props_to_html(), "")

    def test_props_to_html_one_value(self):
        node = HTMLNode(props={"a": "b"})
        self.assertEqual(node.props_to_html(), ' a="b"')

    def test_props_to_html_many_values(self):
        node = HTMLNode(props={"a": "b", "c": "d"})
        self.assertEqual(node.props_to_html(), ' a="b" c="d"')
