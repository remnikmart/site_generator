import unittest

from textnode import TextNode, TextType


class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)

    def test_neq_by_type(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.ITALIC)
        self.assertNotEqual(node, node2)

    def test_neq_by_text(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text nodule", TextType.BOLD)
        self.assertNotEqual(node, node2)
    
    def test_mandatory_url_for_images(self):
        with self.assertRaises(ValueError):
            TextNode("Test text", TextType.IMAGE)

    def test_mandatory_url_for_links(self):
        with self.assertRaises(ValueError):
            TextNode("Test text", TextType.LINK)


if __name__ == "__main__":
    unittest.main()
