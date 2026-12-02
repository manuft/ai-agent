import os

from openai.types.chat import ChatCompletionToolUnionParam

MAX_CHARS = 10000


def validate_file_path(working_directory: str, file_path: str) -> tuple[str, str]:
    try:
        absolute_path = os.path.abspath(working_directory)
        full_path = os.path.join(absolute_path, file_path)
        target_file = os.path.normpath(full_path)

        is_target_dir_valid = os.path.commonpath([absolute_path, target_file]) == absolute_path

        if not is_target_dir_valid:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory', ""

        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"', ""

        return f'Success: "{file_path}" is within the working directory', target_file
    except Exception as e:
        return f'Error: "{e}"', ""


schema_get_file_content: ChatCompletionToolUnionParam = {
    "type": "function",
    "function": {
        "name": "get_file_content",
        "description": "Lists the contents of the file for the provided path",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path to retrieve contents from, relative to the working directory (default is the working directory itself)",
                },
            },
        },
    },
}
def get_file_content(working_directory: str, file_path: str) -> str:
    validated_path_message, abs_file_path = validate_file_path(working_directory, file_path)

    if "Error:" == validated_path_message[:6]:
        return validated_path_message

    try:
        with open(abs_file_path, "r") as f:
            content = f.read(MAX_CHARS)

            # After reading the first MAX_CHARS...
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'

            return content
    except Exception as e:
        return f'Error: "{e}"'
