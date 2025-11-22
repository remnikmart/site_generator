import unittest
from funcs import (
    block_to_block_type,
    extract_markdown_images,
    extract_markdown_links,
    extract_title,
    markdown_to_blocks,
    markdown_to_html_node,
    split_nodes_delimiter,
    split_nodes_image,
    split_nodes_link,
    text_node_to_html_node,
    text_to_textnodes,
)
from leafnode import LeafNode
from textnode import BlockType, TextNode, TextType


class TestFuncs(unittest.TestCase):
    def test_text_node_to_html_node_plain_node(self):
        tn = TextNode("hello", TextType.PLAIN)
        node = text_node_to_html_node(tn)
        self.assertIsInstance(node, LeafNode)
        self.assertEqual(getattr(node, "value", None), "hello")
        self.assertEqual(getattr(node, "tag", None), "")

    def test_text_node_to_html_node_bold_italic_code_nodes(self):
        cases = [
            (TextType.BOLD, "b"),
            (TextType.ITALIC, "i"),
            (TextType.CODE, "code"),
        ]
        for ttype, expected_tag in cases:
            with self.subTest(ttype=ttype):
                tn = TextNode("X", ttype)
                node = text_node_to_html_node(tn)
                self.assertIsInstance(node, LeafNode)
                self.assertEqual(getattr(node, "tag", None), expected_tag)
                self.assertEqual(getattr(node, "value", None), "X")

    def test_text_node_to_html_node_image_node_has_src_and_alt(self):
        tn = TextNode("alt text", TextType.IMAGE, "img.jpg")
        node = text_node_to_html_node(tn)
        self.assertIsInstance(node, LeafNode)
        self.assertEqual(getattr(node, "tag", None), "img")
        props = getattr(node, "props", {})
        self.assertEqual(props.get("src"), "img.jpg")
        self.assertEqual(props.get("alt"), "alt text")

    def test_text_node_to_html_node_link_node_has_href_and_text(self):
        tn = TextNode("click here", TextType.LINK, "http://example/")
        node = text_node_to_html_node(tn)
        self.assertIsInstance(node, LeafNode)
        self.assertEqual(getattr(node, "tag", None), "a")
        self.assertEqual(getattr(node, "value", None), "click here")
        self.assertEqual(getattr(node, "props", {}).get("href"), "http://example/")

    def test_text_node_to_html_node_unsupported_text_type_raises(self):
        with self.assertRaises(ValueError):
            tn = TextNode("x", TextType(999))
            text_node_to_html_node(tn)

    def test_split_nodes_delimiter_stock(self):
        node = TextNode(
            "This is text with a **bolded phrase** in the middle", TextType.PLAIN
        )
        expected_result = [
            TextNode("This is text with a ", TextType.PLAIN),
            TextNode("bolded phrase", TextType.BOLD),
            TextNode(" in the middle", TextType.PLAIN),
        ]
        self.assertEqual(
            split_nodes_delimiter([node], "**", TextType.BOLD), expected_result
        )

    def test_split_nodes_delimiter_bold_italic_code_nodes(self):
        cases = [
            (TextType.BOLD, "b"),
            (TextType.ITALIC, "i"),
            (TextType.CODE, "code"),
        ]
        for ttype, expected_tag in cases:
            with self.subTest(ttype=ttype):
                tn = TextNode("X", ttype)
                node = text_node_to_html_node(tn)
                self.assertIsInstance(node, LeafNode)
                self.assertEqual(getattr(node, "tag", None), expected_tag)
                self.assertEqual(getattr(node, "value", None), "X")

    def test_split_nodes_delimiter_image_node_has_src_alt_and_children(self):
        tn = TextNode("alt text", TextType.IMAGE, "img.jpg")
        node = text_node_to_html_node(tn)
        self.assertIsInstance(node, LeafNode)
        self.assertEqual(getattr(node, "tag", None), "img")
        self.assertEqual(getattr(node, "value", None), "")
        self.assertEqual(getattr(node, "children", None), [])
        props = getattr(node, "props", {})
        self.assertEqual(props.get("src"), "img.jpg")
        self.assertEqual(props.get("alt"), "alt text")

    def test_split_nodes_delimiter_link_node_has_href_and_text_and_children(self):
        tn = TextNode("click here", TextType.LINK, "http://example/")
        node = text_node_to_html_node(tn)
        self.assertIsInstance(node, LeafNode)
        self.assertEqual(getattr(node, "tag", None), "a")
        self.assertEqual(getattr(node, "value", None), "click here")
        self.assertEqual(getattr(node, "children", None), [])
        self.assertEqual(getattr(node, "props", {}).get("href"), "http://example/")

    def test_split_nodes_delimiter_unsupported_text_type_raises(self):
        with self.assertRaises(ValueError):
            tn = TextNode(text_type=TextType(999), text="x", url="")
            text_node_to_html_node(tn)

    def test_extract_markdown_images_stock(self):
        text = (
            "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif)"
            + " and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        )
        imgs = extract_markdown_images(text)
        self.assertEqual(
            imgs,
            [
                ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
                ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg"),
            ],
        )

    def test_extract_markdown_images_stock1(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_extract_markdown_links_stock(self):
        text = (
            "This is text with a link [to boot dev](https://www.boot.dev)"
            + " and [to youtube](https://www.youtube.com/@bootdotdev)"
        )
        txt = extract_markdown_links(text)
        self.assertEqual(
            txt,
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
        )

    def test_split_nodes_image_stock(self):
        node = TextNode(
            (
                "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
                + " and another ![second image](https://i.imgur.com/3elNhQu.png)"
            ),
            TextType.PLAIN,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.PLAIN),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.PLAIN),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_nodes_image_stock1(self):
        node = TextNode(
            (
                "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
                + " and another ![second image](https://i.imgur.com/3elNhQu.png)"
                + " and others..."
            ),
            TextType.PLAIN,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.PLAIN),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.PLAIN),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
                TextNode(" and others...", TextType.PLAIN),
            ],
            new_nodes,
        )

    def test_split_nodes_link_stock(self):
        node = TextNode(
            (
                "This is text with a link [to boot dev](https://www.boot.dev)"
                + " and [to youtube](https://www.youtube.com/@bootdotdev)"
            ),
            TextType.PLAIN,
        )
        new_nodes = split_nodes_link([node])
        self.assertEqual(
            [
                TextNode("This is text with a link ", TextType.PLAIN),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.PLAIN),
                TextNode(
                    "to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"
                ),
            ],
            new_nodes,
        )

    def test_split_nodes_link_stock1(self):
        node = TextNode(
            (
                "This is text with a link [to boot dev](https://www.boot.dev)"
                + " and [to youtube](https://www.youtube.com/@bootdotdev)"
                + " and others..."
            ),
            TextType.PLAIN,
        )
        new_nodes = split_nodes_link([node])
        self.assertEqual(
            [
                TextNode("This is text with a link ", TextType.PLAIN),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.PLAIN),
                TextNode(
                    "to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"
                ),
                TextNode(" and others...", TextType.PLAIN),
            ],
            new_nodes,
        )

    def test_text_to_textnodes_stock(self):
        text = (
            "This is **text** with an _italic_ word and a `code block` and"
            + " an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg)"
            + " and a [link](https://boot.dev)"
        )
        nodes = text_to_textnodes(text)
        self.assertEqual(
            [
                TextNode("This is ", TextType.PLAIN),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.PLAIN),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.PLAIN),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.PLAIN),
                TextNode(
                    "obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"
                ),
                TextNode(" and a ", TextType.PLAIN),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
            nodes,
        )

    def test_text_to_textnodes_stock1(self):
        text = (
            "This is **text** with an _italic_ word and a `code block` and"
            + " an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg)"
            + " and a [link](https://boot.dev) and others..."
        )
        nodes = text_to_textnodes(text)
        self.assertEqual(
            [
                TextNode("This is ", TextType.PLAIN),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.PLAIN),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.PLAIN),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.PLAIN),
                TextNode(
                    "obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"
                ),
                TextNode(" and a ", TextType.PLAIN),
                TextNode("link", TextType.LINK, "https://boot.dev"),
                TextNode(" and others...", TextType.PLAIN),
            ],
            nodes,
        )

    def test_markdown_to_blocks_stock(self):
        text = """
# This is a heading

This is a paragraph of text. It has some **bold** and _italic_ words inside of it.

- This is the first list item in a list block
- This is a list item
- This is another list item
"""
        blocks = markdown_to_blocks(text)
        self.assertEqual(
            [
                "# This is a heading",
                "This is a paragraph of text. It has some **bold** and _italic_ words inside of it.",
                """- This is the first list item in a list block
- This is a list item
- This is another list item""",
            ],
            blocks,
        )

    def test_markdown_to_blocks_stock1(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_block_to_block_type_one_line_paragraph(self):
        text = "This is **bolded** paragraph"
        tp = block_to_block_type(text)
        self.assertEqual(tp, BlockType.PARAGRAPH)

    def test_block_to_block_type_multi_line_paragraph(self):
        text = """This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line"""
        tp = block_to_block_type(text)
        self.assertEqual(tp, BlockType.PARAGRAPH)

    def test_block_to_block_type_one_line_list(self):
        text = "- This is a list"
        tp = block_to_block_type(text)
        self.assertEqual(tp, BlockType.UNORDERED_LIST)

    def test_block_to_block_type_multi_line_list(self):
        text = """- This is a list
- with items"""
        tp = block_to_block_type(text)
        self.assertEqual(tp, BlockType.UNORDERED_LIST)

    def test_block_to_block_type_one_line_ordered_list(self):
        text = "1. This is a list"
        tp = block_to_block_type(text)
        self.assertEqual(tp, BlockType.ORDERED_LIST)

    def test_block_to_block_type_multi_line_ordered_list(self):
        text = """11. This is a list
1111. with items"""
        tp = block_to_block_type(text)
        self.assertEqual(tp, BlockType.ORDERED_LIST)

    def test_block_to_block_type_first_level_header(self):
        for i in range(1, 7):
            text = f"{'#'*i} This is header of level {i}"
            tp = block_to_block_type(text)
            self.assertEqual(tp, BlockType.HEADING)

    def test_block_to_block_type_wrong_level_header(self):
        text = f"{'#'*7} This is not a header"
        tp = block_to_block_type(text)
        self.assertEqual(tp, BlockType.PARAGRAPH)

    def test_block_to_block_type_one_line_code_block(self):
        text = "```some code here```"
        tp = block_to_block_type(text)
        self.assertEqual(tp, BlockType.CODE)

    def test_block_to_block_type_multi_line_code_block(self):
        text = "```\nsome code here\n and more\nand more\n```"
        tp = block_to_block_type(text)
        self.assertEqual(tp, BlockType.CODE)

    def test_block_to_block_type_one_line_quote_block(self):
        text = "> let's make some quotes"
        tp = block_to_block_type(text)
        self.assertEqual(tp, BlockType.QUOTE)

    def test_block_to_block_type_multi_line_quote_block(self):
        text = "> let's make some quotes\n> as if we were a smart person"
        tp = block_to_block_type(text)
        self.assertEqual(tp, BlockType.QUOTE)

    def test_markdown_to_html_node_stock(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_markdown_to_html_node_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff</code></pre></div>",
        )

    def test_extract_title_start_block(self):
        text = """
# Header 1

some bla lba
"""
        self.assertEqual(extract_title(text), "Header 1")

    def test_extract_title_one_line(self):
        text = "# Header 1"
        self.assertEqual(extract_title(text), "Header 1")

    def test_extract_title_start_block_multi_headers(self):
        text = """
# Header 1

# Another

some bla lba
"""
        self.assertEqual(extract_title(text), "Header 1")

    def test_extract_title_no_headers(self):
        text = """
## Header 1

## Another

some bla lba
"""
        with self.assertRaises(Exception):
            extract_title(text)
