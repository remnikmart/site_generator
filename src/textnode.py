from enum import Enum


class TextType(Enum):
    PLAIN = "Plain text"
    BOLD = "Bold text"
    ITALIC = "Italic text"
    CODE = "Code text"
    LINK = "Link"
    IMAGE = "Image"


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


class TextNode:
    def __init__(self, text: str, text_type: TextType, url: str = ""):
        if text_type in {TextType.IMAGE, TextType.LINK}:
            if not url:
                raise ValueError("Images and links must have URL")
        self.text = text
        self.text_type = text_type
        self.url = url

    def __eq__(self, value: object) -> bool:
        match value:
            case TextNode() as n:
                return (
                    self.text == n.text
                    and self.text_type == n.text_type
                    and self.url == n.url
                )
            case _:
                return NotImplemented

    def __repr__(self):
        return f"TextNode({self.text}, {self.text_type.value}, {self.url})"
