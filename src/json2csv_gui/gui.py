import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from json2csv_gui.converter import column_names, load_rows, render_csv

PREVIEW_LIMIT = 20


def main() -> None:
    root = tk.Tk()
    root.title("JSON to CSV")
    root.minsize(600, 360)
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)
    panel = ttk.Frame(root, padding=16)
    panel.grid(sticky="nsew")
    panel.columnconfigure(1, weight=1)
    panel.rowconfigure(6, weight=1)
    source = tk.StringVar()
    records_key = tk.StringVar()
    delimiter = tk.StringVar(value=",")
    input_encoding = tk.StringVar(value="utf-8-sig")
    output_encoding = tk.StringVar(value="utf-8")
    status = tk.StringVar(value="Choose a JSON file to get started.")

    def browse() -> None:
        path = filedialog.askopenfilename(parent=root, filetypes=[("JSON files", "*.json")])
        if path:
            source.set(path)

    def convert(*, export: bool) -> None:
        try:
            if not source.get().strip():
                raise ValueError("Choose a JSON file first.")
            path = Path(source.get()).expanduser()
            rows = load_rows(path, encoding=input_encoding.get(), records_key=records_key.get())
            data = render_csv(
                rows, delimiter=delimiter.get(), limit=None if export else PREVIEW_LIMIT
            )
            if export:
                encoded = data.encode(output_encoding.get())
                destination = filedialog.asksaveasfilename(
                    parent=root, initialdir=path.parent, initialfile=path.with_suffix(".csv").name,
                    defaultextension=".csv", filetypes=[("CSV files", "*.csv")],
                )
                if not destination:
                    return
                target = Path(destination)
                if target.exists() and target.samefile(path):
                    raise ValueError("Choose a destination different from the source file.")
                target.write_bytes(encoded)
                status.set(f"Exported {len(rows)} rows to {target.name}.")
            else:
                preview.configure(state="normal")
                preview.delete("1.0", "end")
                preview.insert("1.0", data)
                preview.configure(state="disabled")
                columns = column_names(rows)
                table.delete(*table.get_children())
                table.configure(columns=[f"field{index}" for index in range(len(columns))])
                for index, name in enumerate(columns):
                    column = f"field{index}"
                    table.heading(column, text=name)
                    table.column(column, width=150, stretch=False)
                for row in rows[:PREVIEW_LIMIT]:
                    values = [row.get(name) for name in columns]
                    table.insert("", "end", values=["" if value is None else value for value in values])
                table.xview_moveto(0)
                table.yview_moveto(0)
                status.set(f"Showing {min(PREVIEW_LIMIT, len(rows))} of {len(rows)} rows.")
        except (ValueError, OSError, LookupError, RecursionError) as error:
            messagebox.showerror("Conversion failed", str(error), parent=root)

    for row, (label, variable) in enumerate([
        ("JSON file", source), ("Records key (optional)", records_key),
        ("Delimiter", delimiter), ("Input encoding", input_encoding),
        ("Output encoding", output_encoding),
    ]):
        ttk.Label(panel, text=label).grid(row=row, column=0, sticky="w", padx=(0, 10))
        ttk.Entry(panel, textvariable=variable).grid(row=row, column=1, sticky="ew", pady=3)
    ttk.Button(panel, text="Browse…", command=browse).grid(row=0, column=2, padx=(8, 0))
    actions = ttk.Frame(panel)
    actions.grid(row=5, column=0, columnspan=3, sticky="w", pady=8)
    ttk.Button(actions, text="Preview", command=lambda: convert(export=False)).pack(side="left")
    ttk.Button(actions, text="Export…", command=lambda: convert(export=True)).pack(side="left")
    tabs = ttk.Notebook(panel)
    tabs.grid(row=6, column=0, columnspan=3, sticky="nsew")
    table_tab = ttk.Frame(tabs)
    table_tab.columnconfigure(0, weight=1)
    table_tab.rowconfigure(0, weight=1)
    tabs.add(table_tab, text="Table")
    table = ttk.Treeview(table_tab, show="headings")
    horizontal = ttk.Scrollbar(table_tab, orient="horizontal", command=table.xview)
    vertical = ttk.Scrollbar(table_tab, orient="vertical", command=table.yview)
    table.configure(xscrollcommand=horizontal.set, yscrollcommand=vertical.set)
    table.grid(row=0, column=0, sticky="nsew")
    horizontal.grid(row=1, column=0, sticky="ew")
    vertical.grid(row=0, column=1, sticky="ns")
    preview = ScrolledText(tabs, height=10, width=60, wrap="none", state="disabled")
    tabs.add(preview, text="CSV")
    ttk.Label(panel, textvariable=status).grid(row=7, column=0, columnspan=3, sticky="w", pady=6)
    root.mainloop()
