import os

from openai.types.chat import ChatCompletionToolUnionParam


def validate_file_path(working_directory: str, file_path: str) -> tuple[str, str]:
    try:
        absolute_path = os.path.abspath(working_directory)
        full_path = os.path.join(absolute_path, file_path)
        target_file = os.path.normpath(full_path)

        is_target_dir_valid = os.path.commonpath([absolute_path, target_file]) == absolute_path

        if not is_target_dir_valid:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory', ""

        if os.path.isdir(target_file):
            return f'Error: Cannot write to "{file_path}" as it is a directory', ""

        return f'Success: "{file_path}" is within the working directory', target_file
    except Exception as e:
        return f'Error: "{e}"', ""


schema_write_file: ChatCompletionToolUnionParam = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": "Writes some content to an existing file or creates a new one if there isn't one.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path to write contents to, relative to the working directory (default is the working directory itself)",
                },
                "content": {
                    "type": "string",
                    "description": "Content to be written to the file"
                }
            },
        },
    },
}
def write_file(working_directory: str, file_path: str, content: str) -> str:
    validated_path_message, abs_file_path = validate_file_path(working_directory, file_path)

    if "Error:" == validated_path_message[:6]:
        return validated_path_message

    try:
        os.makedirs(os.path.dirname(abs_file_path), exist_ok=True)
        with open(abs_file_path, "w") as f:
            f.write(content)

            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f'Error: "{e}"'
