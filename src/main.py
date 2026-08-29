import os
import shutil
import sys

from blocks import extract_title, markdown_to_html_node


def copy_static(dest):
    delete_static_contents(dest)
    copy_directory_contents("static", dest)


def delete_static_contents(dest):
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.mkdir(dest)


def copy_directory_contents(source, dest):
    if not os.path.exists(dest):
        os.mkdir(dest)
    for item in os.listdir(source):
        source_path = os.path.join(source, item)
        dest_path = os.path.join(dest, item)
        if os.path.isfile(source_path):
            shutil.copy(source_path, dest_path)
            print(f"Copied file: {source_path} -> {dest_path}")
        else:
            copy_directory_contents(source_path, dest_path)


def generate_page(from_path, template_path, dest_path, basepath):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path) as f:
        markdown = f.read()
    with open(template_path) as f:
        template = f.read()

    html = markdown_to_html_node(markdown).to_html()
    title = extract_title(markdown)

    full_html = template.replace("{{ Title }}", title).replace("{{ Content }}", html)
    full_html = full_html.replace('href="/', f'href="{basepath}')
    full_html = full_html.replace('src="/', f'src="{basepath}')

    dest_dir = os.path.dirname(dest_path)
    if dest_dir:
        os.makedirs(dest_dir, exist_ok=True)
    with open(dest_path, "w") as f:
        f.write(full_html)


def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):
    for item in os.listdir(dir_path_content):
        source_path = os.path.join(dir_path_content, item)
        if os.path.isfile(source_path):
            if source_path.endswith(".md"):
                rel_path = os.path.relpath(source_path, dir_path_content)
                dest_file = rel_path[:-len(".md")] + ".html"
                dest_path = os.path.join(dest_dir_path, dest_file)
                generate_page(source_path, template_path, dest_path, basepath)
        else:
            dest_subdir = os.path.join(dest_dir_path, item)
            os.makedirs(dest_subdir, exist_ok=True)
            generate_pages_recursive(source_path, template_path, dest_subdir, basepath)


def main():
    basepath = sys.argv[1] if len(sys.argv) > 1 else "/"
    copy_static("docs")
    generate_pages_recursive("content", "template.html", "docs", basepath)


if __name__ == "__main__":
    main()
