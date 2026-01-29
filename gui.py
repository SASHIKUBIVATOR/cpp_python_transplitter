import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog
from tkinter.scrolledtext import ScrolledText

try:
    from backend.src.transpiler import Transpiler
except ImportError:
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from backend.src.transpiler import Transpiler


def main():
    root = tk.Tk()
    root.title("Python -> C++ Transpiler")
    root.geometry("1000x700")

    root.columnconfigure(0, weight=1)
    root.rowconfigure(1, weight=1)

    header = ttk.Frame(root, padding=10)
    header.grid(row=0, column=0, sticky="ew")
    header.columnconfigure(0, weight=1)

    title = ttk.Label(header, text="Python -> C++ Transpiler", font=("Segoe UI", 16, "bold"))
    title.grid(row=0, column=0, sticky="w")

    content = ttk.Frame(root, padding=10)
    content.grid(row=1, column=0, sticky="nsew")
    content.columnconfigure(0, weight=1)
    content.columnconfigure(1, weight=1)
    content.rowconfigure(1, weight=1)

    ttk.Label(content, text="Python code").grid(row=0, column=0, sticky="w")
    ttk.Label(content, text="C++ output").grid(row=0, column=1, sticky="w")

    input_box = ScrolledText(content, wrap="word", height=20)
    input_box.grid(row=1, column=0, sticky="nsew", padx=(0, 8))

    output_box = ScrolledText(content, wrap="word", height=20)
    output_box.grid(row=1, column=1, sticky="nsew", padx=(8, 0))

    output_box.configure(state="disabled")

    controls = ttk.Frame(root, padding=(10, 0, 10, 10))
    controls.grid(row=2, column=0, sticky="ew")
    controls.columnconfigure(2, weight=1)

    status = ttk.Label(controls, text="Ready")
    status.grid(row=0, column=0, sticky="w")

    transpiler = Transpiler()

    def set_output(text):
        output_box.configure(state="normal")
        output_box.delete("1.0", tk.END)
        output_box.insert(tk.END, text)
        output_box.configure(state="disabled")

    def on_transpile():
        source = input_box.get("1.0", tk.END).strip("\n")
        if not source.strip():
            set_output("")
            status.config(text="No input")
            return
        try:
            cpp_code = transpiler.transpile(source)
            set_output(cpp_code)
            status.config(text="Done")
        except Exception as exc:
            set_output("")
            status.config(text=f"Error: {exc}")

    def on_clear():
        input_box.delete("1.0", tk.END)
        set_output("")
        status.config(text="Ready")

    def on_open_file():
        file_path = filedialog.askopenfilename(
            title="Open Python file",
            filetypes=[("Python files", "*.py"), ("All files", "*.*")],
        )
        if not file_path:
            return
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            input_box.delete("1.0", tk.END)
            input_box.insert(tk.END, content)
            status.config(text=f"Loaded: {os.path.basename(file_path)}")
        except Exception as exc:
            status.config(text=f"Error: {exc}")

    open_btn = ttk.Button(controls, text="Open .py", command=on_open_file)
    open_btn.grid(row=0, column=1, padx=(8, 4))

    transpile_btn = ttk.Button(controls, text="Transpile", command=on_transpile)
    transpile_btn.grid(row=0, column=2, padx=(4, 4))

    clear_btn = ttk.Button(controls, text="Clear", command=on_clear)
    clear_btn.grid(row=0, column=3, sticky="w")

    sample = """def main():\n    print(\"Hello, World!\")\n\nif __name__ == \"__main__\":\n    main()\n"""
    input_box.insert(tk.END, sample)

    root.mainloop()


if __name__ == "__main__":
    main()
