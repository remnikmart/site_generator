from typing import Sequence
from htmlnode import HTMLNode


class ParentNode(HTMLNode):
    def __init__(self, tag: str, children: Sequence[HTMLNode], props: dict[str, str] = {}):
        if not tag:
            raise ValueError(f"tag is mandatory for {type(self).__name__}")
        if not children:
            raise ValueError(f"children is mandatory for {type(self).__name__}")
        super().__init__(tag, "", children, props)

    def to_html(self) -> str:
        children_content = "".join(c.to_html() for c in self.children)
        return f"<{self.tag}{self.props_to_html()}>{children_content}</{self.tag}>"
