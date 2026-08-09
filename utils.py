from rich.console import Console

def show(text):
    try:
        Console().print(text)
    except Exception:
        print(text)
