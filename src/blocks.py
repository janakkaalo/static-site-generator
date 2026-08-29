from enum import Enum

from htmlnode import LeafNode, ParentNode
from textnode import TextNode, TextType, text_node_to_html_node, text_to_textnodes


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


def markdown_to_blocks(markdown):
    blocks = []
    for block in markdown.split("\n\n"):
        stripped = block.strip()
        if stripped:
            blocks.append(stripped)
    return blocks


def block_to_block_type(block):
    if block.startswith("#"):
        for i in range(1, 7):
            if block.startswith("#" * i + " "):
                return BlockType.HEADING
        return BlockType.PARAGRAPH
    if block.startswith("```"):
        return BlockType.CODE
    lines = block.split("\n")
    if all(line.startswith(">") for line in lines):
        return BlockType.QUOTE
    if all(line.startswith("- ") for line in lines):
        return BlockType.UNORDERED_LIST
    if all(
        line.startswith(f"{i}. ") for i, line in enumerate(lines, start=1)
    ):
        return BlockType.ORDERED_LIST
    return BlockType.PARAGRAPH


def text_to_children(text):
    children = []
    for text_node in text_to_textnodes(text):
        children.append(text_node_to_html_node(text_node))
    return children


def markdown_to_html_node(markdown):
    blocks = markdown_to_blocks(markdown)
    children = []
    for block in blocks:
        block_type = block_to_block_type(block)
        block_node = None
        if block_type == BlockType.PARAGRAPH:
            text = " ".join(block.split("\n"))
            block_node = ParentNode("p", text_to_children(text))
        elif block_type == BlockType.HEADING:
            level = 0
            for i in range(1, 7):
                if block.startswith("#" * i + " "):
                    level = i
                    break
            text = block[level + 1 :]
            block_node = ParentNode(f"h{level}", text_to_children(text))
        elif block_type == BlockType.CODE:
            code_text = block[3:-3].strip("\n")
            code_node = LeafNode("code", code_text + "\n")
            block_node = ParentNode("pre", [code_node])
        elif block_type == BlockType.QUOTE:
            lines = [line[1:].strip() for line in block.split("\n")]
            text = " ".join(lines)
            block_node = ParentNode("blockquote", text_to_children(text))
        elif block_type == BlockType.UNORDERED_LIST:
            items = []
            for line in block.split("\n"):
                items.append(ParentNode("li", text_to_children(line[2:])))
            block_node = ParentNode("ul", items)
        elif block_type == BlockType.ORDERED_LIST:
            items = []
            for line in block.split("\n"):
                content = line.split(". ", 1)[1]
                items.append(ParentNode("li", text_to_children(content)))
            block_node = ParentNode("ol", items)
        children.append(block_node)
    return ParentNode("div", children, None)


def extract_title(markdown):
    for line in markdown.split("\n"):
        if line.startswith("# "):
            return line[2:].strip()
    raise Exception("No h1 header found")
