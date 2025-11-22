from htmlnode import HTMLNode


class LeafNode(HTMLNode):
    def __init__(
        self,
        tag: str,
        value: str,
        children: list[HTMLNode] = [],
        props: dict[str, str] = {},
    ):
        if children:
            raise ValueError("No children expected")
        # if value == None:
        #     raise ValueError(f"value is mandatory for {type(self).__name__}")
        super().__init__(tag, value, children, props)

    def to_html(self) -> str:
        if not self.tag:
            return self.value
        else:
            return f"<{self.tag}{self.props_to_html()}>{self.value}</{self.tag}>"
