import os

from openai.types.chat import ChatCompletionToolUnionParam


def validate_path(working_directory: str, directory: str = ".") -> tuple[str, str]:
    try:
        absolute_path = os.path.abspath(working_directory)
        full_path = os.path.join(absolute_path, directory)
        target_dir = os.path.normpath(full_path)

        is_target_dir_valid = os.path.commonpath([absolute_path, target_dir]) == absolute_path

        if not is_target_dir_valid:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory', ""

        if not os.path.isdir(target_dir):
            return f'Error: "{dir}" is not a directory', ""

        return f'Success: "{directory}" is within the working directory', target_dir
    except Exception as e:
        return f'Error: "{e}f"', ""

def format_directory_items_response(directorty_items: list[str]) -> str:
    return "\n".join(directorty_items)

schema_get_files_info: ChatCompletionToolUnionParam = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "Lists files in a specified directory relative to the working directory, providing file size and directory status",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path to list files from, relative to the working directory (default is the working directory itself)",
                },
            },
        },
    },
}

def get_files_info(working_directory: str, directory: str = ".") -> str:
    path_validated_message, target_dir = validate_path(working_directory, directory)

    if not target_dir:
        return path_validated_message

    directory_items : list[str] = []
    try:
        for item in os.listdir(target_dir):
            item_path = os.path.join(target_dir, item)
            is_dir: bool = os.path.isdir(item_path)
            item_size: int = os.path.getsize(item_path)
            directory_items.append(f"   - {item}: file_size={item_size}, is_dir={is_dir}")

        return f"Result for {target_dir} directory\n" + format_directory_items_response(directory_items)
    except Exception as e:
        return f"Result for {target_dir} directory:\n" + f'Error: "{e}"'
