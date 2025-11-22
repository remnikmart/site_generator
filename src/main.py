from pathlib import Path
import shutil
import os
from sys import argv

from funcs import extract_title, markdown_to_html_node


def delete_contents(path: str):
    for entry in os.listdir(path):
        full = os.path.join(path, entry)
        if os.path.isdir(full):
            shutil.rmtree(full)
        else:
            os.remove(full)


def generate_page(from_path: str, template_path: str, dest_path: str, basepath: str):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path) as fm, open(template_path) as ft:
        markdown = fm.read()
        template = ft.read()
    html = markdown_to_html_node(markdown).to_html()
    title = extract_title(markdown)
    template = template.replace("{{ Title }}", title).replace("{{ Content }}", html)
    template = template.replace('href="/', f'href="{basepath}').replace(
        'src="/', f'src="{basepath}'
    )
    p = Path(f"{dest_path}/index.html")
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w") as f:
        f.write(template)


def get_root_path() -> str:
    return "/" if len(argv) <= 1 else argv[1]


def main():
    basepath = get_root_path()
    src = "./static"
    dest = "./docs"
    delete_contents(dest)
    shutil.copytree(src, dest, dirs_exist_ok=True)
    # Generating content
    generate_page("./content/index.md", "./template.html", dest, basepath)
    sources = [
        "content/blog/glorfindel/index.md",
        "content/blog/tom/index.md",
        "content/blog/majesty/index.md",
        "content/contact/index.md",
    ]
    destinations = [
        f"{dest}/blog/glorfindel",
        f"{dest}/blog/tom",
        f"{dest}/blog/majesty",
        f"{dest}/contact",
    ]
    for source, destination in zip(sources, destinations):
        generate_page(source, "./template.html", destination, basepath)


if __name__ == "__main__":
    main()
