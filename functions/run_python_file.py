import os
import subprocess

from openai.types.chat import ChatCompletionToolUnionParam


def validate_file_path(working_directory: str, file_path: str) -> tuple[str, str]:
    try:
        absolute_path = os.path.abspath(working_directory)
        full_path = os.path.join(absolute_path, file_path)
        target_file = os.path.normpath(full_path)

        is_target_dir_valid = os.path.commonpath([absolute_path, target_file]) == absolute_path

        if not is_target_dir_valid:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory', ""

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file', ""

        if target_file[-3:] != ".py":
            return f'Error: "{file_path}" is not a Python file', ""

        return f'Success: "{file_path}" is within the working directory', target_file
    except Exception as e:
        return f'Error: "{e}"', ""


schema_run_python_file: ChatCompletionToolUnionParam = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Executes/runs the python file for the given path for the given list of arguments",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path to execute/run, relative to the working directory (default is the working directory itself)",
                },
                "args": {
                    "type": "string",
                    "description": "Optional list of arguments for executing the python file"
                }
            },
        },
    },
}
def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    validated_path_message, abs_file_path = validate_file_path(working_directory, file_path)
    output_string: str = ""

    if "Error:" == validated_path_message[:6]:
        return validated_path_message

    try:
        command = ["python", abs_file_path]
        if args:
            command.extend(args)

        subp_result : subprocess.CompletedProcess = subprocess.run(command, text=True, timeout=30, check=False, capture_output=True)

        if subp_result.returncode != 0:
            output_string += f"\nProcess exited with code {subp_result.returncode}"
        else:
            if not subp_result.stderr and not subp_result.stdout:
                output_string += "\nNo output produced"
            if subp_result.stdout:
                output_string += f"\nSTDOUT: {subp_result.stdout}"
            if subp_result.stderr:
                output_string += f"\nSTDERR: {subp_result.stderr}"

        return output_string

    except Exception as e:
        return f'Error: "{e}"'
