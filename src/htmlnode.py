from typing import Sequence


class HTMLNode:
    def __init__(self, tag: str = "", value: str = "",
                 children: Sequence["HTMLNode"] = [], props: dict[str, str] = {}):
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props
    
    def to_html(self) -> str:
        raise NotImplementedError
    
    def props_to_html(self) -> str:
        content = " ".join(f'{k}="{v}"' for k, v in self.props.items())
        return f" {content}" if content else ""
    
    def __repr__(self) -> str:
        return (f"HTMLNode(tag: '{self.tag}', value: '{self.value}', " +
                f"children: {self.children}, props: {self.props})")