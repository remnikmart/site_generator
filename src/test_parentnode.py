import unittest

from htmlnode import HTMLNode
from leafnode import LeafNode
from parentnode import ParentNode


class TestLeafNode(unittest.TestCase):
    def test_create_with_no_tag_should_raise_value_error(self):
        with self.assertRaises(ValueError):
            ParentNode("", [HTMLNode()])

    def test_create_with_no_children_should_raise_value_error(self):
        with self.assertRaises(ValueError):
            ParentNode("t", [])

    def test_to_html_one_child_plain_text(self):
        expected_result = "<div>Hello, world!</div>"
        self.assertEqual(
            ParentNode("div", [LeafNode("", "Hello, world!")]).to_html(),
            expected_result,
        )

    def test_to_html_few_children_plain_text(self):
        expected_result = "<div>Hello, world!Let's make something.</div>"
        self.assertEqual(
            ParentNode(
                "div",
                [LeafNode("", "Hello, world!"), LeafNode("", "Let's make something.")],
            ).to_html(),
            expected_result,
        )

    def test_to_html_few_mixed_leaf_children(self):
        node = ParentNode(
            "p",
            [
                LeafNode("b", "Bold text"),
                LeafNode("", "Normal text"),
                LeafNode("i", "italic text"),
                LeafNode("", "Normal text"),
            ],
        )
        expected_result = (
            "<p><b>Bold text</b>Normal text<i>italic text</i>Normal text</p>"
        )
        self.assertEqual(node.to_html(), expected_result)

    def test_to_html_nested_parents(self):
        node = ParentNode(
            "p",
            [
                ParentNode("div", [LeafNode("", "Hello, world!")]),
                LeafNode("b", "Bold text"),
                LeafNode("", "Normal text"),
                LeafNode("i", "italic text"),
                LeafNode("", "Normal text"),
                ParentNode(
                    "p",
                    [
                        LeafNode("b", "Bold text"),
                        LeafNode("", "Normal text"),
                        LeafNode("i", "italic text"),
                        LeafNode("", "Normal text"),
                    ],
                ),
            ],
        )
        expected_result = (
            "<p><div>Hello, world!</div>"
            + "<b>Bold text</b>Normal text<i>italic text</i>Normal text"
            + "<p><b>Bold text</b>Normal text<i>italic text</i>Normal text</p></p>"
        )
        self.assertEqual(node.to_html(), expected_result)
