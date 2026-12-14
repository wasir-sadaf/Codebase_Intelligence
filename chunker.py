
import ast


def create_chunk(file_path, lines, node, chunk_type, name, class_name=None):
    start = node.lineno
    end = node.end_lineno

    source = "\n".join(lines[start - 1:end])

    chunk = {
        "file_path": file_path,
        "name": name,
        "type": chunk_type,
        "class_name": class_name,
        "start_line": start,
        "end_line": end,
        "content": source
    }

    if isinstance(node, ast.Import):
        chunk["module"] = None
        chunk["imported_names"] = [alias.name for alias in node.names]

    elif isinstance(node, ast.ImportFrom):
        chunk["module"] = node.module
        chunk["imported_names"] = [alias.name for alias in node.names]

    return chunk


def extract_chunks(file_path, content):
    try:
        tree = ast.parse(content)
    except SyntaxError as error:
        print(f"Syntax error in {file_path}: {error}")
        return []

    lines = content.splitlines()
    chunks = []

    def traverse(node, class_name=None, inside_function=False):

        if isinstance(node, (ast.Import, ast.ImportFrom)):
            chunks.append(
                create_chunk(
                    file_path,
                    lines,
                    node,
                    "import",
                    ast.unparse(node)
                )
            )

        elif isinstance(node, ast.ClassDef):
            chunk_type = "nested_class" if class_name else "class"

            chunks.append(
                create_chunk(
                    file_path, lines, node, chunk_type, node.name, class_name
                )
            )

            class_name = node.name
            inside_function = False

        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if inside_function:
                chunk_type = "nested_function"
            elif class_name:
                chunk_type = "method"
            else:
                chunk_type = "function"

            chunks.append(
                create_chunk(
                    file_path,
                    lines,
                    node,
                    chunk_type,
                    node.name,
                    class_name
                )
            )

            inside_function = True

        for child in ast.iter_child_nodes(node):
            traverse(child, class_name, inside_function)

    traverse(tree)

    return chunks
