from pathlib import Path


def build_module_lookup(file_paths):
    lookup = {}

    for file_path in file_paths:
        path = Path(file_path)

        module_name = path.with_suffix("").as_posix().replace("/", ".")

        lookup[module_name] = file_path
        lookup.setdefault(path.stem, file_path)

    return lookup


def build_dependencies(files_with_chunks):
    file_paths = [
        file["file_path"] for file in files_with_chunks
    ]

    module_lookup = build_module_lookup(file_paths)
    dependencies = []

    for file in files_with_chunks:
        source_file = file["file_path"]

        for chunk in file["chunks"]:
            if chunk["type"] != "import":
                continue

            if chunk["module"]:
                modules = [chunk["module"]]
            else:
                modules = chunk["imported_names"]

            for module in modules:
                target_file = module_lookup.get(module)

                if target_file and target_file != source_file:
                    dependency = {
                        "source": source_file,
                        "target": target_file
                    }

                    if dependency not in dependencies:
                        dependencies.append(dependency)

    return dependencies
