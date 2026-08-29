from langchain_core.tools import tool
import subprocess
import sys
import tempfile
import os


@tool
def execute_python(code: str) -> str:
    """
    Execute Python code in a temporary file
    and return the output or error.
    """

    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".py",
        delete=False
    ) as file:
        file.write(code)
        file_path = file.name

    try:
        result = subprocess.run(
            [sys.executable, file_path],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode == 0:
            return result.stdout

        return result.stderr

    except subprocess.TimeoutExpired:
        return "Error: Code execution timed out."

    except Exception as e:
        return f"Error: {str(e)}"

    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
            
# TEMPORARY TEST - file ke end mein add karo
if __name__ == "__main__":
    test_code = """
def divide_ten_by_zero():
    return 10 / 0

divide_ten_by_zero()
"""
    result = execute_python.invoke(str(test_code))
    print("RESULT:", repr(result))