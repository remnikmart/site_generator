from functools import partial
from itertools import zip_longest
from htmlnode import HTMLNode
from leafnode import LeafNode
from parentnode import ParentNode
from textnode import BlockType, TextNode, TextType
import re


IMG_PATTERN = r"!\[([^\]]*)\]\(([^)]+)\)"
LINK_PATTERN = r"\[([^\]]*)\]\(([^)]+)\)"
IMG_SPLIT_PATTERN = r"!\[[^\]]*\]\([^)]+\)"
LINK_SPLIT_PATTERN = r"\[[^\]]*\]\([^)]+\)"


def text_node_to_html_node(text_node: TextNode) -> HTMLNode:
    if text_node.text_type == TextType.PLAIN:
        return LeafNode("", text_node.text)
    elif text_node.text_type == TextType.BOLD:
        return LeafNode("b", text_node.text)
    elif text_node.text_type == TextType.ITALIC:
        return LeafNode("i", text_node.text)
    elif text_node.text_type == TextType.CODE:
        return LeafNode("code", text_node.text)
    elif text_node.text_type == TextType.IMAGE:
        return LeafNode("img", "", [], {"src": text_node.url, "alt": text_node.text})
    elif text_node.text_type == TextType.LINK:
        return LeafNode("a", text_node.text, [], {"href": text_node.url})
    else:
        raise ValueError("Unsupported TextType")


def split_nodes_delimiter(
    old_nodes: list[TextNode], delimiter: str, text_type: TextType
) -> list[TextNode]:
    res: list[TextNode] = []
    for node in old_nodes:
        if node.text_type != TextType.PLAIN:
            res.append(node)
            continue
        res.extend(
            (TextNode(sn, text_type) if i % 2 else TextNode(sn, TextType.PLAIN))
            for i, sn in enumerate(node.text.split(delimiter))
            if sn
        )
    return res


def extract_markdown_images(test: str) -> list[tuple[str, str]]:
    return re.findall(IMG_PATTERN, test)


def split_by_markdown_images(test: str) -> list[str]:
    return re.split(IMG_SPLIT_PATTERN, test)


def extract_markdown_links(test: str) -> list[tuple[str, str]]:
    return re.findall(LINK_PATTERN, test)


def split_by_markdown_links(test: str) -> list[str]:
    return re.split(LINK_SPLIT_PATTERN, test)


def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    res: list[TextNode] = []
    for node in old_nodes:
        if node.text_type != TextType.PLAIN:
            res.append(node)
            continue
        for txt, img in zip_longest(
            split_by_markdown_images(node.text), extract_markdown_images(node.text)
        ):
            if txt:
                res.append(TextNode(txt, TextType.PLAIN))
            if img:
                res.append(TextNode(img[0], TextType.IMAGE, img[1]))
    return res


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    res: list[TextNode] = []
    for node in old_nodes:
        if node.text_type != TextType.PLAIN:
            res.append(node)
            continue
        for txt, link in zip_longest(
            split_by_markdown_links(node.text), extract_markdown_links(node.text)
        ):
            if txt:
                res.append(TextNode(txt, TextType.PLAIN))
            if link:
                res.append(TextNode(link[0], TextType.LINK, link[1]))
    return res


def text_to_textnodes(test: str) -> list[TextNode]:
    res = [TextNode(test, TextType.PLAIN)]
    txt_fns = [
        partial(split_nodes_delimiter, delimiter=d, text_type=tt)
        for d, tt in (
            ("**", TextType.BOLD),
            ("_", TextType.ITALIC),
            ("`", TextType.CODE),
        )
    ]
    for f in (split_nodes_image, split_nodes_link, *txt_fns):
        res = f(res)
    return res


def markdown_to_blocks(markdown: str) -> list[str]:
    return [
        block for block in (block.strip() for block in markdown.split("\n\n")) if block
    ]


def block_to_block_type(block: str) -> BlockType:
    if re.match(r"^#{1,6} ", block):
        return BlockType.HEADING
    if block.startswith("```") and block.endswith("```"):
        return BlockType.CODE
    if all(map(lambda s: s.startswith("> "), block.split("\n"))):
        return BlockType.QUOTE
    if all(map(lambda s: s.startswith("- "), block.split("\n"))):
        return BlockType.UNORDERED_LIST
    if all(map(lambda s: re.match(r"^[0-9]+?\. ", s), block.split("\n"))):
        return BlockType.ORDERED_LIST
    return BlockType.PARAGRAPH


def get_header_tag_and_text(block: str) -> tuple[str, str]:
    substring_idx = block.index(" ")
    return f"h{substring_idx}", block[substring_idx + 1 :]


def markdown_to_html_node(markdown: str) -> ParentNode:
    res: list[HTMLNode] = []
    blocks = markdown_to_blocks(markdown)
    for block in blocks:
        block_type = block_to_block_type(block)
        if block_type == BlockType.PARAGRAPH:
            res.append(
                ParentNode(
                    "p",
                    [
                        text_node_to_html_node(tn)
                        for tn in text_to_textnodes(block.replace("\n", " "))
                    ],
                )
            )
        if block_type == BlockType.HEADING:
            tag, text = get_header_tag_and_text(block)
            res.append(
                ParentNode(
                    tag,
                    [
                        text_node_to_html_node(tn)
                        for tn in text_to_textnodes(text.replace("\n", " "))
                    ],
                )
            )
        if block_type == BlockType.CODE:
            res.append(
                ParentNode("pre", [LeafNode("code", re.sub(r"\n*```\n*", "", block))])
            )
        if block_type == BlockType.QUOTE:
            text = "\n".join(l[2:] for l in block.split("\n"))
            res.append(
                ParentNode(
                    "blockquote",
                    [
                        text_node_to_html_node(tn)
                        for tn in text_to_textnodes(text.replace("\n", " "))
                    ],
                )
            )
        if block_type == BlockType.UNORDERED_LIST:
            lines_of_text_nodes = [
                text_to_textnodes(text) for text in (l[2:] for l in block.split("\n"))
            ]
            lis = [
                ParentNode("li", li)
                for li in (
                    [text_node_to_html_node(n) for n in l] for l in lines_of_text_nodes
                )
            ]
            res.append(ParentNode("ul", lis))
        if block_type == BlockType.ORDERED_LIST:
            lines_of_text_nodes = [
                text_to_textnodes(text)
                for text in (re.sub(r"^[0-9]+?. ", "", l) for l in block.split("\n"))
            ]
            lis = [
                ParentNode("li", li)
                for li in (
                    [text_node_to_html_node(n) for n in l] for l in lines_of_text_nodes
                )
            ]
            res.append(ParentNode("ol", lis))
    return ParentNode("div", res)


def extract_title(markdown: str) -> str:
    res = re.search(r"^# (.+)$", markdown, re.MULTILINE)
    if not res: raise Exception("The first level header is expected")
    return res[1]