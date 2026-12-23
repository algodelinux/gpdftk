from __future__ import annotations

import tempfile
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox
from typing import Callable, Sequence

from . import __version__
from . import headers
from . import manual
from . import numbering
from . import palette
from . import pdf
from .pdf import PdfTk, PdfTkError


BASE_DIR = Path(__file__).resolve().parent.parent
IMAGE_DIR = BASE_DIR / "imagenes"
PDF_FILETYPES = [("Archivos PDF", "*.pdf"), ("Todos los ficheros", "*")]


def center_window(
    window: tk.Tk | tk.Toplevel,
    width: int | None = None,
    height: int | None = None,
) -> None:
    window.update_idletasks()
    width = window.winfo_reqwidth() if width is None else width
    height = window.winfo_reqheight() if height is None else height
    x = max((window.winfo_screenwidth() - width) // 2, 0)
    y = max((window.winfo_screenheight() - height) // 2, 0)
    window.geometry(f"{width}x{height}+{x}+{y}")


def hide_hidden_files(window: tk.Tk) -> None:
    if window.tk.call("tk", "windowingsystem") != "x11":
        return
    tk_library = Path(str(window.tk.call("set", "tk_library")))
    window.tk.call("source", str(tk_library / "tkfbox.tcl"))
    window.tk.call("set", "::tk::dialog::file::showHiddenVar", "0")
    window.tk.call("set", "::tk::dialog::file::showHiddenBtn", "0")


class Images:
    def __init__(self) -> None:
        self._images: dict[str, tk.PhotoImage] = {}

    def load(self, name: str) -> tk.PhotoImage:
        if name not in self._images:
            path = IMAGE_DIR / name
            if not path.is_file():
                raise FileNotFoundError(f"No se encuentra el recurso gráfico: {path}")
            self._images[name] = tk.PhotoImage(file=str(path))
        return self._images[name]

    def application_icon(self) -> tk.PhotoImage:
        if "application" not in self._images:
            self._images["application"] = tk.PhotoImage(file=str(BASE_DIR / "gpdftk.png"))
        return self._images["application"]


def style_button(button: tk.Button, primary_button: tk.Button | None) -> None:
    text = str(button.cget("text"))
    icon_only = not text.strip()
    is_primary = button is primary_button or text == "Cerrar"
    if is_primary:
        background = palette.PRIMARY
        hover = palette.PRIMARY_HOVER
        foreground = palette.WHITE
        active_foreground = foreground
        font = ("Sans", 10, "bold")
    elif text == "Salir":
        background = palette.DANGER_LIGHT
        hover = palette.DANGER_LIGHT_HOVER
        foreground = palette.DANGER
        active_foreground = palette.DANGER_HOVER
        font = ("Sans", 10, "bold")
    else:
        background = palette.SURFACE
        hover = palette.PRIMARY_LIGHT
        foreground = palette.TEXT
        active_foreground = foreground
        font = ("Sans", 10)
    button.configure(
        bg=background,
        fg=foreground,
        activebackground=hover,
        activeforeground=active_foreground,
        disabledforeground=palette.MUTED,
        relief="flat",
        borderwidth=0,
        highlightthickness=1,
        highlightbackground=palette.BORDER if background != palette.PRIMARY else background,
        highlightcolor=palette.PRIMARY,
        font=font,
        underline=-1,
        cursor="hand2",
        padx=6 if icon_only else 12,
        pady=4 if icon_only else 8,
    )
    button.bind(
        "<Enter>",
        lambda event, target=button, color=hover: target.configure(bg=color),
    )
    button.bind(
        "<Leave>",
        lambda event, target=button, color=background: target.configure(bg=color),
    )


def apply_theme(
    widget: tk.Widget,
    background: str = palette.BACKGROUND,
    primary_button: tk.Button | None = None,
) -> None:
    if isinstance(widget, (tk.Tk, tk.Toplevel)):
        widget.configure(bg=palette.BACKGROUND)
    if isinstance(widget, tk.LabelFrame):
        background = palette.SURFACE
        widget.configure(
            bg=background,
            fg=palette.PRIMARY,
            relief="solid",
            borderwidth=1,
            highlightthickness=0,
            font=("Sans", 10, "bold"),
        )
    elif isinstance(widget, tk.Frame):
        relief = str(widget.cget("relief"))
        is_card = relief in {"raised", "sunken", "ridge", "solid"}
        is_card = is_card or int(widget.cget("highlightthickness")) > 0
        if is_card:
            background = palette.SURFACE
            widget.configure(
                bg=background,
                relief="flat",
                borderwidth=0,
                highlightthickness=1,
                highlightbackground=palette.BORDER,
            )
        else:
            widget.configure(bg=background)
    elif isinstance(widget, tk.Label):
        widget.configure(bg=background, fg=palette.TEXT, font=("Sans", 10))
    elif isinstance(widget, tk.Button):
        style_button(widget, primary_button)
    elif isinstance(widget, tk.Entry):
        widget.configure(
            bg=palette.SURFACE,
            fg=palette.TEXT,
            relief="flat",
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=palette.BORDER,
            highlightcolor=palette.PRIMARY,
            insertbackground=palette.TEXT,
            selectbackground=palette.PRIMARY_LIGHT,
            selectforeground=palette.TEXT,
            font=("Sans", 10),
        )
        widget.bind(
            "<FocusIn>",
            lambda event, target=widget: target.configure(highlightbackground=palette.PRIMARY),
        )
        widget.bind(
            "<FocusOut>",
            lambda event, target=widget: target.configure(highlightbackground=palette.BORDER),
        )
    elif isinstance(widget, (tk.Radiobutton, tk.Checkbutton)):
        widget.configure(
            bg=background,
            fg=palette.TEXT,
            activebackground=background,
            activeforeground=palette.TEXT,
            selectcolor=palette.PRIMARY_LIGHT,
            relief="flat",
            borderwidth=0,
            highlightthickness=0,
            font=("Sans", 10),
        )
    elif isinstance(widget, tk.Text):
        widget.configure(
            bg=palette.SURFACE,
            fg=palette.TEXT,
            relief="flat",
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=palette.BORDER,
            insertbackground=palette.TEXT,
            selectbackground=palette.PRIMARY_LIGHT,
            selectforeground=palette.TEXT,
            font=("Sans", 10),
        )
        widget.tag_configure("title", foreground=palette.PRIMARY, font=("Sans", 12, "bold"))
        widget.tag_configure("heading", foreground=palette.PRIMARY, font=("Sans", 10, "bold"))
        widget.tag_configure("center", foreground=palette.TEXT)
    elif isinstance(widget, tk.Scrollbar):
        widget.configure(
            bg=palette.BORDER,
            troughcolor=palette.BACKGROUND,
            activebackground=palette.PRIMARY,
            relief="flat",
            borderwidth=0,
            highlightthickness=0,
            width=12,
        )
    for child in widget.winfo_children():
        apply_theme(child, background, primary_button)


class ModalDialog(tk.Toplevel):
    def __init__(self, master: tk.Tk, app: MainWindow, title: str) -> None:
        super().__init__(master)
        self.app = app
        self.images = app.images
        self.title(title)
        self.iconphoto(False, self.images.application_icon())
        self.resizable(False, False)
        self.transient(master)
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.build()
        apply_theme(self, primary_button=getattr(self, "action_button", None))
        self.update_idletasks()
        center_window(self, max(self.winfo_reqwidth(), 720), self.winfo_reqheight())
        self.wait_visibility()
        self.grab_set()

    def build(self) -> None:
        raise NotImplementedError


class PdfDialog(ModalDialog):
    dialog_title = "Operación PDF"
    source_title = "Seleccione el archivo PDF de origen"
    source_label = "Archivo PDF"
    destination_label = "Destino PDF"
    destination_suffix = "_modificado.pdf"
    empty_source_message = "Debe seleccionar un archivo PDF."
    action_text = "Aplicar"
    action_icon = "edit_add.png"

    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        self.source = tk.StringVar(master)
        self.destination = tk.StringVar(master)
        super().__init__(master, app, self.dialog_title)

    def build(self) -> None:
        container = tk.Frame(self, padx=10, pady=10)
        container.pack(fill="both", expand=True)
        self.build_file_panel(container)
        options = tk.Frame(container)
        options.pack(fill="both", expand=True, pady=10)
        self.build_options(options)
        buttons = tk.Frame(container)
        buttons.pack(fill="x")
        buttons.columnconfigure(0, weight=1)
        self.action_button = tk.Button(
            buttons,
            text=self.action_text,
            image=self.images.load(self.action_icon),
            compound="left",
            command=self.apply,
            underline=0,
            padx=12,
            pady=6,
        )
        self.action_button.grid(row=0, column=1, padx=5)
        tk.Button(
            buttons,
            text="Cancelar",
            image=self.images.load("Exit.png"),
            compound="left",
            command=self.destroy,
            underline=0,
            padx=12,
            pady=6,
        ).grid(row=0, column=2, padx=5)

    def build_file_panel(self, parent: tk.Frame) -> None:
        panel = tk.Frame(parent, relief="raised", borderwidth=2, padx=8, pady=8)
        panel.pack(fill="x")
        panel.columnconfigure(1, weight=1)
        self.source_entry = self.add_path_row(
            panel,
            0,
            self.source_label,
            self.source,
            self.choose_source,
        )
        self.destination_entry = self.add_path_row(
            panel,
            1,
            self.destination_label,
            self.destination,
            self.choose_destination,
        )

    def add_path_row(
        self,
        panel: tk.Frame,
        row: int,
        label: str,
        variable: tk.StringVar,
        callback: Callable[[], None],
    ) -> tk.Entry:
        tk.Label(panel, text=label, width=16, anchor="w").grid(
            row=row,
            column=0,
            padx=5,
            pady=5,
            sticky="w",
        )
        entry = tk.Entry(panel, textvariable=variable)
        entry.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        tk.Button(
            panel,
            image=self.images.load("folder_green_open.png"),
            command=callback,
            padx=4,
            pady=2,
        ).grid(row=row, column=2, padx=5, pady=5)
        return entry

    def build_options(self, parent: tk.Frame) -> None:
        pass

    def default_destination(self, source: str) -> str:
        return pdf.default_destination(source, self.destination_suffix)

    def choose_source(self) -> None:
        source = filedialog.askopenfilename(
            parent=self,
            title=self.source_title,
            filetypes=PDF_FILETYPES,
        )
        if source:
            self.source.set(source)
            self.destination.set(self.default_destination(source))

    def choose_destination(self) -> None:
        current = self.destination.get().strip()
        options = {
            "parent": self,
            "title": "Seleccione el archivo PDF de destino",
            "defaultextension": ".pdf",
            "filetypes": PDF_FILETYPES,
        }
        if current:
            path = Path(current)
            options["initialdir"] = str(path.parent)
            options["initialfile"] = path.name
        destination = filedialog.asksaveasfilename(**options)
        if destination:
            self.destination.set(destination)

    def validate(self) -> tuple[str, str] | None:
        source = self.source.get().strip()
        destination = self.destination.get().strip()
        if not source:
            messagebox.showinfo("gpdftk", self.empty_source_message, parent=self)
            return None
        if not destination:
            messagebox.showinfo(
                "gpdftk",
                "Debe seleccionar el archivo PDF de destino.",
                parent=self,
            )
            return None
        if not Path(source).is_file():
            messagebox.showerror("gpdftk", "El archivo PDF de origen no existe.", parent=self)
            return None
        if Path(source).resolve() == Path(destination).resolve():
            messagebox.showerror(
                "gpdftk",
                "El archivo de destino debe ser diferente del archivo de origen.",
                parent=self,
            )
            return None
        return source, destination

    def prepare(self, source: str, destination: str) -> None:
        pass

    def command(self, source: str, destination: str) -> Sequence[str]:
        raise NotImplementedError

    def working_directory(self, source: str, destination: str) -> str | None:
        return None

    def cleanup(self) -> None:
        pass

    def run_command(self, command: Sequence[str], cwd: str | None = None) -> None:
        self.action_button.configure(state="disabled")
        self.configure(cursor="watch")
        self.update_idletasks()
        try:
            self.app.pdf.run(command, cwd=cwd)
        finally:
            self.configure(cursor="")
            self.action_button.configure(state="normal")

    def apply(self) -> None:
        paths = self.validate()
        if paths is None:
            return
        source, destination = paths
        try:
            self.prepare(source, destination)
            command = self.command(source, destination)
            cwd = self.working_directory(source, destination)
            self.run_command(command, cwd=cwd)
        except (OSError, ValueError, PdfTkError) as error:
            messagebox.showerror("gpdftk", str(error), parent=self)
            return
        finally:
            self.cleanup()
        messagebox.showinfo("gpdftk", "Proceso concluido.", parent=self)
        self.destroy()


class CompressDialog(PdfDialog):
    dialog_title = "Comprimir archivo PDF"
    source_title = "Seleccione el archivo PDF que desea comprimir"
    destination_suffix = "_comprimido.pdf"
    empty_source_message = "Debe seleccionar el archivo PDF que desea comprimir."
    action_text = "Comprimir"
    action_icon = "ark.png"

    def command(self, source: str, destination: str) -> Sequence[str]:
        return pdf.compress_command(source, destination)


class DecompressDialog(PdfDialog):
    dialog_title = "Descomprimir archivo PDF"
    source_title = "Seleccione el archivo PDF que desea descomprimir"
    destination_suffix = "_descomprimido.pdf"
    empty_source_message = "Debe seleccionar el archivo PDF que desea descomprimir."
    action_text = "Descomprimir"
    action_icon = "ark_extract.png"

    def command(self, source: str, destination: str) -> Sequence[str]:
        return pdf.decompress_command(source, destination)


class RepairDialog(PdfDialog):
    dialog_title = "Reparar un archivo PDF corrupto"
    source_title = "Seleccione el archivo PDF que desea reparar"
    destination_suffix = "_reparado.pdf"
    empty_source_message = "Debe seleccionar el archivo PDF que desea reparar."
    action_text = "Reparar"
    action_icon = "edit_add.png"

    def command(self, source: str, destination: str) -> Sequence[str]:
        return pdf.repair_command(source, destination)


class MergeDialog(PdfDialog):
    dialog_title = "Unir varios archivos PDF en uno"
    source_title = "Seleccione los archivos PDF que desea unir"
    source_label = "Archivos PDF"
    destination_suffix = "_union.pdf"
    empty_source_message = "Debe seleccionar los archivos PDF que desea unir."
    action_text = "Unir"
    action_icon = "kwikdisk.png"

    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        self.files: list[str] = []
        super().__init__(master, app)

    def build_file_panel(self, parent: tk.Frame) -> None:
        super().build_file_panel(parent)
        self.source_entry.configure(state="readonly")

    def choose_source(self) -> None:
        files = filedialog.askopenfilenames(
            parent=self,
            title=self.source_title,
            filetypes=PDF_FILETYPES,
        )
        if files:
            self.files = list(files)
            self.source.set("; ".join(self.files))
            self.destination.set(self.default_destination(self.files[0]))

    def validate(self) -> tuple[str, str] | None:
        destination = self.destination.get().strip()
        if not self.files:
            messagebox.showinfo("gpdftk", self.empty_source_message, parent=self)
            return None
        if not destination:
            messagebox.showinfo(
                "gpdftk",
                "Debe seleccionar el archivo PDF de destino.",
                parent=self,
            )
            return None
        missing = [source for source in self.files if not Path(source).is_file()]
        if missing:
            messagebox.showerror("gpdftk", "Uno o más archivos PDF de origen no existen.", parent=self)
            return None
        destination_path = Path(destination).resolve()
        if any(Path(source).resolve() == destination_path for source in self.files):
            messagebox.showerror(
                "gpdftk",
                "El archivo de destino debe ser diferente de los archivos de origen.",
                parent=self,
            )
            return None
        return self.files[0], destination

    def command(self, source: str, destination: str) -> Sequence[str]:
        return pdf.merge_command(self.files, destination)


class ShuffleDialog(MergeDialog):
    dialog_title = "Intercalar páginas de dos archivos PDF"
    source_title = "Seleccione los dos archivos PDF que desea intercalar"
    source_label = "Archivos PDF (2)"
    destination_suffix = "_intercalado.pdf"
    empty_source_message = "Debe seleccionar exactamente dos archivos PDF para intercalar."
    action_text = "Intercalar"
    action_icon = "shuffle.png"

    def validate(self) -> tuple[str, str] | None:
        if len(self.files) != 2:
            messagebox.showinfo("gpdftk", self.empty_source_message, parent=self)
            return None
        return super().validate()

    def command(self, source: str, destination: str) -> Sequence[str]:
        return pdf.shuffle_command(self.files, destination)


class SplitDialog(PdfDialog):
    dialog_title = "Separar las páginas de un PDF en archivos independientes"
    source_title = "Seleccione el archivo PDF que desea separar en páginas independientes"
    destination_label = "Directorio"
    empty_source_message = "Debe seleccionar el archivo PDF que desea separar."
    action_text = "Dividir"
    action_icon = "editcut.png"

    def default_destination(self, source: str) -> str:
        return str(Path(source).with_suffix(""))

    def choose_destination(self) -> None:
        current = Path(self.destination.get().strip() or Path.home())
        if current.is_dir():
            initialdir = current
        elif current.parent.is_dir():
            initialdir = current.parent
        else:
            initialdir = Path.home()
        directory = filedialog.askdirectory(
            parent=self,
            title="Seleccione el directorio de destino",
            initialdir=str(initialdir),
            mustexist=False,
        )
        if directory:
            self.destination.set(directory)

    def validate(self) -> tuple[str, str] | None:
        source = self.source.get().strip()
        destination = self.destination.get().strip()
        if not source:
            messagebox.showinfo("gpdftk", self.empty_source_message, parent=self)
            return None
        if not destination:
            messagebox.showinfo("gpdftk", "Debe seleccionar el directorio de destino.", parent=self)
            return None
        if not Path(source).is_file():
            messagebox.showerror("gpdftk", "El archivo PDF de origen no existe.", parent=self)
            return None
        if Path(destination).exists() and not Path(destination).is_dir():
            messagebox.showerror("gpdftk", "El destino debe ser un directorio.", parent=self)
            return None
        return source, destination

    def prepare(self, source: str, destination: str) -> None:
        Path(destination).mkdir(parents=True, exist_ok=True)

    def command(self, source: str, destination: str) -> Sequence[str]:
        return pdf.split_command(source, destination)

    def working_directory(self, source: str, destination: str) -> str | None:
        return destination


class WatermarkDialog(PdfDialog):
    dialog_title = "Añadir una marca de agua a un archivo PDF"
    source_title = "Seleccione el archivo PDF al que desea aplicar una marca de agua"
    empty_source_message = "Debe seleccionar el archivo PDF al que desea aplicar una marca de agua."
    action_icon = "mail.png"

    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        self.watermark = tk.StringVar(master)
        super().__init__(master, app)

    def build_file_panel(self, parent: tk.Frame) -> None:
        panel = tk.Frame(parent, relief="raised", borderwidth=2, padx=8, pady=8)
        panel.pack(fill="x")
        panel.columnconfigure(1, weight=1)
        self.source_entry = self.add_path_row(
            panel, 0, self.source_label, self.source, self.choose_source
        )
        self.add_path_row(panel, 1, "Marca (PDF) de agua", self.watermark, self.choose_watermark)
        self.destination_entry = self.add_path_row(
            panel, 2, self.destination_label, self.destination, self.choose_destination
        )

    def choose_watermark(self) -> None:
        watermark = filedialog.askopenfilename(
            parent=self,
            title="Seleccione el archivo PDF que contiene la marca de agua",
            filetypes=PDF_FILETYPES,
        )
        if watermark:
            self.watermark.set(watermark)

    def validate(self) -> tuple[str, str] | None:
        paths = super().validate()
        if paths is None:
            return None
        watermark = self.watermark.get().strip()
        if not watermark:
            messagebox.showinfo(
                "gpdftk",
                "Debe seleccionar el PDF que contiene la marca de agua.",
                parent=self,
            )
            return None
        if not Path(watermark).is_file():
            messagebox.showerror("gpdftk", "El PDF de la marca de agua no existe.", parent=self)
            return None
        if Path(watermark).resolve() == Path(paths[1]).resolve():
            messagebox.showerror(
                "gpdftk",
                "El archivo de destino debe ser diferente del PDF de la marca de agua.",
                parent=self,
            )
            return None
        return paths

    def command(self, source: str, destination: str) -> Sequence[str]:
        return pdf.watermark_command(source, self.watermark.get(), destination)


class DeleteDialog(PdfDialog):
    dialog_title = "Eliminar un intervalo de páginas de un archivo PDF"
    source_title = "Seleccione el archivo PDF en el que desea eliminar páginas"
    empty_source_message = "Debe seleccionar el archivo PDF en el que desea eliminar páginas."
    action_text = "Eliminar"
    action_icon = "eraser.png"

    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        self.start = tk.StringVar(master, value="1")
        self.end = tk.StringVar(master)
        super().__init__(master, app)

    def build_options(self, parent: tk.Frame) -> None:
        frame = tk.LabelFrame(parent, text="Seleccionar páginas", padx=8, pady=8)
        frame.pack(fill="x")
        tk.Label(frame, text="Desde:").grid(row=0, column=0, padx=5, pady=5)
        tk.Entry(frame, textvariable=self.start, width=10).grid(row=0, column=1, padx=5, pady=5)
        tk.Label(frame, text="Hasta:").grid(row=0, column=2, padx=5, pady=5)
        tk.Entry(frame, textvariable=self.end, width=10).grid(row=0, column=3, padx=5, pady=5)
        tk.Label(frame, text="Deje 'Hasta' vacío para llegar a la última página").grid(
            row=0, column=4, padx=12, sticky="w"
        )

    def command(self, source: str, destination: str) -> Sequence[str]:
        return pdf.delete_command(
            source,
            destination,
            self.start.get(),
            self.end.get(),
            self.app.pdf.page_count(source),
        )


class RotateDialog(PdfDialog):
    dialog_title = "Ajustar la orientación de un intervalo de páginas de un archivo PDF"
    source_title = "Seleccione el archivo PDF al que desea ajustar la orientación"
    empty_source_message = "Debe seleccionar el archivo PDF al que desea ajustar la orientación."
    action_icon = "view_orientation.png"

    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        self.start = tk.StringVar(master, value="1")
        self.end = tk.StringVar(master)
        self.orientation = tk.StringVar(master, value="N")
        super().__init__(master, app)

    def build_options(self, parent: tk.Frame) -> None:
        pages = tk.LabelFrame(parent, text="Seleccionar páginas", padx=8, pady=8)
        pages.pack(side="left", fill="both", expand=True, padx=5)
        tk.Label(pages, text="Desde:").grid(row=0, column=0, padx=5, pady=5)
        tk.Entry(pages, textvariable=self.start, width=10).grid(row=0, column=1, padx=5, pady=5)
        tk.Label(pages, text="Hasta:").grid(row=1, column=0, padx=5, pady=5)
        tk.Entry(pages, textvariable=self.end, width=10).grid(row=1, column=1, padx=5, pady=5)
        orientation = tk.LabelFrame(parent, text="Orientación", padx=8, pady=8)
        orientation.pack(side="left", fill="both", padx=5)
        for text, value in (("0°", "N"), ("90°", "E"), ("180°", "S"), ("270°", "W")):
            tk.Radiobutton(
                orientation,
                text=text,
                value=value,
                variable=self.orientation,
                anchor="w",
            ).pack(fill="x")

    def command(self, source: str, destination: str) -> Sequence[str]:
        return pdf.rotate_command(
            source,
            destination,
            self.start.get(),
            self.end.get(),
            self.orientation.get(),
            self.app.pdf.page_count(source),
        )


class ExtractDialog(PdfDialog):
    dialog_title = "Extraer páginas de un archivo PDF"
    source_title = "Seleccione el archivo PDF del que desea extraer páginas"
    destination_suffix = "_seleccion.pdf"
    empty_source_message = "Debe seleccionar el archivo PDF del que desea extraer páginas."
    action_text = "Extraer"
    action_icon = "editpaste.png"

    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        self.start = tk.StringVar(master, value="1")
        self.end = tk.StringVar(master)
        self.parity = tk.StringVar(master, value="all")
        self.reverse = tk.BooleanVar(master, value=False)
        super().__init__(master, app)

    def build_options(self, parent: tk.Frame) -> None:
        pages = tk.LabelFrame(parent, text="Extraer páginas", padx=8, pady=8)
        pages.pack(side="left", fill="both", expand=True, padx=4)
        tk.Label(pages, text="Desde:").grid(row=0, column=0, sticky="w", padx=4, pady=5)
        tk.Entry(pages, textvariable=self.start, width=10).grid(row=0, column=1, padx=4, pady=5)
        tk.Label(pages, text="Hasta:").grid(row=1, column=0, sticky="w", padx=4, pady=5)
        tk.Entry(pages, textvariable=self.end, width=10).grid(row=1, column=1, padx=4, pady=5)
        selection = tk.LabelFrame(parent, text="Seleccionar", padx=8, pady=8)
        selection.pack(side="left", fill="both", expand=True, padx=4)
        for text, value in (("Todas", "all"), ("Pares", "even"), ("Impares", "odd")):
            tk.Radiobutton(
                selection,
                text=text,
                value=value,
                variable=self.parity,
                anchor="w",
            ).pack(fill="x")
        order = tk.LabelFrame(parent, text="Orden", padx=8, pady=8)
        order.pack(side="left", fill="both", expand=True, padx=4)
        tk.Radiobutton(
            order,
            text="Normal",
            variable=self.reverse,
            value=False,
            anchor="w",
        ).pack(fill="x")
        tk.Radiobutton(
            order,
            text="Inverso",
            variable=self.reverse,
            value=True,
            anchor="w",
        ).pack(fill="x")

    def command(self, source: str, destination: str) -> Sequence[str]:
        return pdf.extract_command(
            source,
            destination,
            self.start.get(),
            self.end.get(),
            self.parity.get(),
            self.reverse.get(),
        )


class EncryptDialog(PdfDialog):
    dialog_title = "Encriptar un archivo PDF"
    source_title = "Seleccione el archivo PDF que desea encriptar"
    destination_suffix = "_encriptado.pdf"
    empty_source_message = "Debe seleccionar el archivo PDF que desea encriptar."
    action_text = "Encriptar"
    action_icon = "file_locked.png"

    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        self.bits = tk.StringVar(master, value="40")
        self.user_password = tk.StringVar(master)
        self.owner_password = tk.StringVar(master)
        super().__init__(master, app)

    def build_options(self, parent: tk.Frame) -> None:
        passwords = tk.LabelFrame(parent, text="Establecer contraseña", padx=8, pady=8)
        passwords.pack(side="left", fill="both", expand=True, padx=5)
        tk.Label(passwords, text="Usuario:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        tk.Entry(passwords, textvariable=self.user_password, show="•", width=24).grid(
            row=0, column=1, padx=5, pady=5
        )
        tk.Label(passwords, text="Propietario:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        tk.Entry(passwords, textvariable=self.owner_password, show="•", width=24).grid(
            row=1, column=1, padx=5, pady=5
        )
        encryption = tk.LabelFrame(parent, text="Encriptación", padx=8, pady=8)
        encryption.pack(side="left", fill="both", padx=5)
        tk.Radiobutton(encryption, text="40 bits", value="40", variable=self.bits).pack(anchor="w")
        tk.Radiobutton(encryption, text="128 bits", value="128", variable=self.bits).pack(anchor="w")

    def command(self, source: str, destination: str) -> Sequence[str]:
        return pdf.encrypt_command(
            source,
            destination,
            self.bits.get(),
            self.user_password.get(),
            self.owner_password.get(),
        )


class DecryptDialog(PdfDialog):
    dialog_title = "Desencriptar un archivo PDF"
    source_title = "Seleccione el archivo PDF que desea desencriptar"
    destination_suffix = "_desencriptado.pdf"
    empty_source_message = "Debe seleccionar el archivo PDF que desea desencriptar."
    action_text = "Desencriptar"
    action_icon = "unlock.png"

    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        self.owner_password = tk.StringVar(master)
        super().__init__(master, app)

    def build_options(self, parent: tk.Frame) -> None:
        frame = tk.LabelFrame(parent, text="Contraseña para desencriptar", padx=8, pady=8)
        frame.pack(fill="x")
        tk.Label(frame, text="Propietario:").pack(side="left", padx=5)
        tk.Entry(frame, textvariable=self.owner_password, show="•", width=30).pack(
            side="left", fill="x", expand=True, padx=5, pady=5
        )

    def command(self, source: str, destination: str) -> Sequence[str]:
        return pdf.decrypt_command(source, destination, self.owner_password.get())


class PermissionsDialog(PdfDialog):
    dialog_title = "Ajustar permisos de un archivo PDF"
    source_title = "Seleccione el archivo PDF de origen"
    destination_suffix = "_permisos.pdf"
    empty_source_message = "Debe seleccionar un archivo PDF para aplicarle los permisos."
    action_icon = "view_right.png"
    permission_rows = (
        ("DegradedPrinting", "Permitir impresión con calidad degradada"),
        ("Printing", "Permitir impresión con la mayor calidad"),
        ("ModifyContents", "Permitir la modificación del documento"),
        ("Assembly", "Permitir la concatenación del documento con otros"),
        ("CopyContents", "Permitir la copia de texto e imágenes del documento"),
        ("ModifyAnnotations", "Permitir la modificación de los comentarios y anotaciones"),
        ("FillIn", "Permitir que los formularios del fichero puedan ser completados"),
        ("AllFeatures", "Permitir todos los privilegios al usuario"),
    )

    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        self.permission_vars = {
            feature: tk.BooleanVar(master, value=False)
            for feature, _ in self.permission_rows
        }
        super().__init__(master, app)

    def build_options(self, parent: tk.Frame) -> None:
        frame = tk.LabelFrame(parent, text="Permisos", padx=10, pady=10)
        frame.pack(fill="both", expand=True)
        for feature, label in self.permission_rows:
            tk.Checkbutton(
                frame,
                text=label,
                variable=self.permission_vars[feature],
                anchor="w",
            ).pack(fill="x", pady=2)

    def command(self, source: str, destination: str) -> Sequence[str]:
        selected = [
            feature
            for feature, _ in self.permission_rows
            if self.permission_vars[feature].get()
        ]
        return pdf.permissions_command(source, destination, selected)


class MetadataDialog(PdfDialog):
    dialog_title = "Editar metadatos de un archivo PDF"
    source_title = "Seleccione el archivo PDF cuyos metadatos desea editar"
    destination_suffix = "_metadatos.pdf"
    empty_source_message = "Debe seleccionar el archivo PDF cuyos metadatos desea editar."
    action_text = "Guardar"
    action_icon = "metadata.png"
    field_labels = {
        "title": "Título:",
        "author": "Autor:",
        "subject": "Asunto:",
        "keywords": "Palabras clave:",
    }

    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        self.metadata_vars = {
            field: tk.StringVar(master)
            for field, _ in pdf.METADATA_FIELDS
        }
        self.metadata_source = ""
        self.info_path: Path | None = None
        super().__init__(master, app)

    def build_file_panel(self, parent: tk.Frame) -> None:
        super().build_file_panel(parent)
        self.source_entry.configure(state="readonly")

    def build_options(self, parent: tk.Frame) -> None:
        frame = tk.LabelFrame(parent, text="Metadatos del documento", padx=10, pady=10)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(1, weight=1)
        for row, (field, _) in enumerate(pdf.METADATA_FIELDS):
            tk.Label(frame, text=self.field_labels[field], anchor="w").grid(
                row=row,
                column=0,
                padx=5,
                pady=5,
                sticky="w",
            )
            tk.Entry(frame, textvariable=self.metadata_vars[field], width=52).grid(
                row=row,
                column=1,
                padx=5,
                pady=5,
                sticky="ew",
            )

    def choose_source(self) -> None:
        source = filedialog.askopenfilename(
            parent=self,
            title=self.source_title,
            filetypes=PDF_FILETYPES,
        )
        if not source:
            return
        try:
            values = self.app.pdf.read_metadata(source)
        except (OSError, ValueError, PdfTkError) as error:
            messagebox.showerror(
                "gpdftk",
                f"No se pudieron leer los metadatos:\n{error}",
                parent=self,
            )
            return
        self.metadata_source = source
        self.source.set(source)
        self.destination.set(self.default_destination(source))
        for field, variable in self.metadata_vars.items():
            variable.set(values.get(field, ""))

    def validate(self) -> tuple[str, str] | None:
        paths = super().validate()
        if paths is None:
            return None
        if self.metadata_source != paths[0]:
            messagebox.showerror(
                "gpdftk",
                "Seleccione el PDF con el botón de carpeta para cargar sus metadatos.",
                parent=self,
            )
            return None
        return paths

    def prepare(self, source: str, destination: str) -> None:
        values = {
            field: variable.get()
            for field, variable in self.metadata_vars.items()
        }
        content = pdf.metadata_info(values)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            prefix="gpdftk-metadata-",
            suffix=".txt",
            delete=False,
        ) as info_file:
            self.info_path = Path(info_file.name)
            info_file.write(content)

    def command(self, source: str, destination: str) -> Sequence[str]:
        if self.info_path is None:
            raise ValueError("No se pudo preparar el archivo de metadatos.")
        return pdf.metadata_command(source, destination, str(self.info_path))

    def cleanup(self) -> None:
        path, self.info_path = self.info_path, None
        if path is not None:
            try:
                path.unlink()
            except OSError:
                pass


class NumberingDialog(PdfDialog):
    dialog_title = "Numerar las páginas de un archivo PDF"
    source_title = "Seleccione el archivo PDF que desea numerar"
    destination_suffix = "_numerado.pdf"
    empty_source_message = "Debe seleccionar el archivo PDF que desea numerar."
    action_text = "Numerar"
    action_icon = "numbering.png"

    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        self.format = tk.StringVar(master, value="Página {page} de {total}")
        self.start = tk.StringVar(master, value="1")
        self.end = tk.StringVar(master)
        self.horizontal = tk.StringVar(master, value="center")
        self.vertical = tk.StringVar(master, value="bottom")
        self.font_size = tk.StringVar(master, value="10")
        self.margin = tk.StringVar(master, value="20")
        self.color = tk.StringVar(master, value="#4F46E5")
        self.geometries: list[pdf.PageGeometry] = []
        self.geometry_source = ""
        self.overlay_path: Path | None = None
        super().__init__(master, app)

    def build_file_panel(self, parent: tk.Frame) -> None:
        super().build_file_panel(parent)
        self.source_entry.configure(state="readonly")

    def build_options(self, parent: tk.Frame) -> None:
        numbering_frame = tk.LabelFrame(parent, text="Numeración", padx=10, pady=8)
        numbering_frame.pack(fill="x")
        numbering_frame.columnconfigure(1, weight=1)
        tk.Label(numbering_frame, text="Formato:").grid(row=0, column=0, padx=5, pady=4, sticky="w")
        tk.Entry(numbering_frame, textvariable=self.format, width=46).grid(
            row=0, column=1, columnspan=3, padx=5, pady=4, sticky="ew"
        )
        tk.Label(numbering_frame, text="Desde:").grid(row=1, column=0, padx=5, pady=4, sticky="w")
        tk.Entry(numbering_frame, textvariable=self.start, width=8).grid(
            row=1, column=1, padx=5, pady=4, sticky="w"
        )
        tk.Label(numbering_frame, text="Hasta:").grid(row=1, column=2, padx=5, pady=4, sticky="w")
        tk.Entry(numbering_frame, textvariable=self.end, width=8).grid(
            row=1, column=3, padx=5, pady=4, sticky="w"
        )
        self.total_label = tk.Label(numbering_frame, text="")
        self.total_label.grid(row=2, column=1, columnspan=3, padx=5, pady=4, sticky="w")
        appearance = tk.LabelFrame(parent, text="Apariencia", padx=10, pady=8)
        appearance.pack(fill="x", pady=(8, 0))
        tk.Label(appearance, text="Horizontal:").grid(row=0, column=0, padx=5, pady=4, sticky="w")
        for column, (value, label) in enumerate(
            (("left", "Izquierda"), ("center", "Centro"), ("right", "Derecha")),
            start=1,
        ):
            tk.Radiobutton(
                appearance,
                text=label,
                value=value,
                variable=self.horizontal,
            ).grid(row=0, column=column, padx=5, pady=4, sticky="w")
        tk.Label(appearance, text="Vertical:").grid(row=1, column=0, padx=5, pady=4, sticky="w")
        for column, (value, label) in enumerate(
            (("bottom", "Pie"), ("top", "Cabecera")),
            start=1,
        ):
            tk.Radiobutton(
                appearance,
                text=label,
                value=value,
                variable=self.vertical,
            ).grid(row=1, column=column, padx=5, pady=4, sticky="w")
        tk.Label(appearance, text="Tamaño:").grid(row=2, column=0, padx=5, pady=4, sticky="w")
        tk.Entry(appearance, textvariable=self.font_size, width=6).grid(
            row=2, column=1, padx=5, pady=4, sticky="w"
        )
        tk.Label(appearance, text="Margen:").grid(row=2, column=2, padx=5, pady=4, sticky="w")
        tk.Entry(appearance, textvariable=self.margin, width=6).grid(
            row=2, column=3, padx=5, pady=4, sticky="w"
        )
        tk.Label(appearance, text="Color:").grid(row=3, column=0, padx=5, pady=4, sticky="w")
        tk.Entry(appearance, textvariable=self.color, width=10).grid(
            row=3, column=1, padx=5, pady=4, sticky="w"
        )

    def choose_source(self) -> None:
        source = filedialog.askopenfilename(
            parent=self,
            title=self.source_title,
            filetypes=PDF_FILETYPES,
        )
        if not source:
            return
        try:
            geometries = self.app.pdf.page_geometries(source)
        except (OSError, ValueError, PdfTkError) as error:
            messagebox.showerror(
                "gpdftk",
                f"No se pudo leer la geometría del documento:\n{error}",
                parent=self,
            )
            return
        self.geometries = geometries
        self.geometry_source = source
        self.source.set(source)
        self.destination.set(self.default_destination(source))
        self.start.set("1")
        self.end.set(str(len(geometries)))
        self.total_label.configure(text=f"Total: {len(geometries)} páginas")

    def validate(self) -> tuple[str, str] | None:
        paths = super().validate()
        if paths is None:
            return None
        if self.geometry_source != paths[0]:
            messagebox.showerror(
                "gpdftk",
                "Seleccione el PDF con el botón de carpeta para leer sus páginas.",
                parent=self,
            )
            return None
        return paths

    def options(self) -> numbering.NumberingOptions:
        try:
            start = int(self.start.get())
            end = int(self.end.get()) if self.end.get().strip() else None
            font_size = int(self.font_size.get())
            margin = int(self.margin.get())
        except ValueError as error:
            raise ValueError("Desde, Hasta, Tamaño y Margen deben ser números enteros.") from error
        return numbering.NumberingOptions(
            format=self.format.get(),
            start=start,
            end=end,
            horizontal=self.horizontal.get(),
            vertical=self.vertical.get(),
            font_size=font_size,
            margin=margin,
            color=self.color.get(),
        )

    def prepare(self, source: str, destination: str) -> None:
        options = self.options()
        with tempfile.NamedTemporaryFile(
            prefix="gpdftk-numbering-",
            suffix=".pdf",
            delete=False,
        ) as overlay:
            self.overlay_path = Path(overlay.name)
        numbering.create_overlay(self.geometries, self.overlay_path, options)

    def command(self, source: str, destination: str) -> Sequence[str]:
        if self.overlay_path is None:
            raise ValueError("No se pudo preparar el PDF de numeración.")
        return pdf.numbering_command(source, str(self.overlay_path), destination)

    def cleanup(self) -> None:
        path, self.overlay_path = self.overlay_path, None
        if path is not None:
            try:
                path.unlink()
            except OSError:
                pass


class HeaderFooterDialog(NumberingDialog):
    dialog_title = "Agregar cabeceras y pies de página"
    source_title = "Seleccione el archivo PDF al que desea agregar cabeceras o pies"
    destination_suffix = "_cabeceras_pies.pdf"
    empty_source_message = "Debe seleccionar el archivo PDF al que desea agregar cabeceras o pies."
    action_text = "Aplicar"
    action_icon = "headers.png"

    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        self.header = tk.StringVar(master)
        self.footer = tk.StringVar(master)
        super().__init__(master, app)

    def build_options(self, parent: tk.Frame) -> None:
        texts = tk.LabelFrame(parent, text="Textos e intervalo", padx=10, pady=8)
        texts.pack(fill="x")
        texts.columnconfigure(1, weight=1)
        tk.Label(texts, text="Cabecera:").grid(row=0, column=0, padx=5, pady=4, sticky="w")
        tk.Entry(texts, textvariable=self.header, width=52).grid(
            row=0, column=1, columnspan=3, padx=5, pady=4, sticky="ew"
        )
        tk.Label(texts, text="Pie:").grid(row=1, column=0, padx=5, pady=4, sticky="w")
        tk.Entry(texts, textvariable=self.footer, width=52).grid(
            row=1, column=1, columnspan=3, padx=5, pady=4, sticky="ew"
        )
        tk.Label(texts, text="Desde:").grid(row=2, column=0, padx=5, pady=4, sticky="w")
        tk.Entry(texts, textvariable=self.start, width=8).grid(
            row=2, column=1, padx=5, pady=4, sticky="w"
        )
        tk.Label(texts, text="Hasta:").grid(row=2, column=2, padx=5, pady=4, sticky="w")
        tk.Entry(texts, textvariable=self.end, width=8).grid(
            row=2, column=3, padx=5, pady=4, sticky="w"
        )
        self.total_label = tk.Label(texts, text="")
        self.total_label.grid(row=3, column=1, columnspan=3, padx=5, pady=4, sticky="w")
        appearance = tk.LabelFrame(parent, text="Apariencia", padx=10, pady=8)
        appearance.pack(fill="x", pady=(8, 0))
        tk.Label(appearance, text="Horizontal:").grid(row=0, column=0, padx=5, pady=4, sticky="w")
        for column, (value, label) in enumerate(
            (("left", "Izquierda"), ("center", "Centro"), ("right", "Derecha")),
            start=1,
        ):
            tk.Radiobutton(
                appearance,
                text=label,
                value=value,
                variable=self.horizontal,
            ).grid(row=0, column=column, padx=5, pady=4, sticky="w")
        tk.Label(appearance, text="Tamaño:").grid(row=1, column=0, padx=5, pady=4, sticky="w")
        tk.Entry(appearance, textvariable=self.font_size, width=6).grid(
            row=1, column=1, padx=5, pady=4, sticky="w"
        )
        tk.Label(appearance, text="Margen:").grid(row=1, column=2, padx=5, pady=4, sticky="w")
        tk.Entry(appearance, textvariable=self.margin, width=6).grid(
            row=1, column=3, padx=5, pady=4, sticky="w"
        )
        tk.Label(appearance, text="Color:").grid(row=2, column=0, padx=5, pady=4, sticky="w")
        tk.Entry(appearance, textvariable=self.color, width=10).grid(
            row=2, column=1, padx=5, pady=4, sticky="w"
        )

    def options(self) -> headers.HeaderFooterOptions:
        try:
            start = int(self.start.get())
            end = int(self.end.get()) if self.end.get().strip() else None
            font_size = int(self.font_size.get())
            margin = int(self.margin.get())
        except ValueError as error:
            raise ValueError("Desde, Hasta, Tamaño y Margen deben ser números enteros.") from error
        return headers.HeaderFooterOptions(
            header=self.header.get(),
            footer=self.footer.get(),
            start=start,
            end=end,
            horizontal=self.horizontal.get(),
            font_size=font_size,
            margin=margin,
            color=self.color.get(),
        )

    def prepare(self, source: str, destination: str) -> None:
        options = self.options()
        with tempfile.NamedTemporaryFile(
            prefix="gpdftk-headers-",
            suffix=".pdf",
            delete=False,
        ) as overlay:
            self.overlay_path = Path(overlay.name)
        headers.create_header_footer_overlay(
            self.geometries,
            self.overlay_path,
            source,
            options,
        )


class ManualDialog(ModalDialog):
    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        super().__init__(master, app, "Manual de usuario")
        self.resizable(True, True)
        self.minsize(640, 400)
        center_window(self, 800, 600)

    def build(self) -> None:
        container = tk.Frame(self, padx=12, pady=12)
        container.pack(fill="both", expand=True)
        buttons = tk.Frame(container)
        buttons.pack(side="bottom", fill="x", pady=(10, 0))
        text_frame = tk.Frame(container, relief="sunken", borderwidth=1)
        text_frame.pack(fill="both", expand=True)
        self.manual_text = tk.Text(
            text_frame,
            wrap="word",
            width=88,
            height=32,
            relief="flat",
            padx=16,
            pady=16,
            cursor="arrow",
        )
        scrollbar = tk.Scrollbar(text_frame, command=self.manual_text.yview)
        self.manual_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.manual_text.pack(side="left", fill="both", expand=True)
        try:
            content = manual.load_manual()
        except OSError as error:
            content = f"# Error al abrir el manual\n\n{error}"
        for tag, text in manual.manual_blocks(content):
            self.manual_text.insert("end", text, tag)
        self.manual_text.tag_configure("h1", font=("Sans", 18, "bold"), foreground=palette.PRIMARY, spacing3=12)
        self.manual_text.tag_configure("h2", font=("Sans", 14, "bold"), foreground=palette.PRIMARY, spacing3=9)
        self.manual_text.tag_configure("h3", font=("Sans", 12, "bold"), foreground=palette.PRIMARY, spacing3=7)
        self.manual_text.tag_configure("blank", font=("Sans", 2), spacing3=0)
        self.manual_text.tag_configure("body", font=("Sans", 10), foreground=palette.TEXT, spacing3=3)
        self.manual_text.tag_configure("bullet", font=("Sans", 10), foreground=palette.TEXT, lmargin1=18, lmargin2=18, spacing3=2)
        self.manual_text.tag_configure("code", font=("Monospace", 9), background=palette.PRIMARY_LIGHT, lmargin1=12, lmargin2=12)
        self.manual_text.tag_configure("note", font=("Sans", 10), foreground=palette.MUTED, background=palette.PRIMARY_LIGHT, lmargin1=12, lmargin2=12, spacing3=3)
        self.manual_text.configure(state="disabled")
        tk.Button(
            buttons,
            text="Cerrar",
            image=self.images.load("Exit.png"),
            compound="left",
            command=self.destroy,
            default="active",
        ).pack(side="right")
        self.bind("<Escape>", lambda event: self.destroy())


class AboutDialog(ModalDialog):

    def __init__(self, master: tk.Tk, app: MainWindow) -> None:
        self._scroll_job: str | None = None
        super().__init__(master, app, "Acerca de ...")

    def build(self) -> None:
        container = tk.Frame(self, padx=12, pady=12)
        container.pack(fill="both", expand=True)
        text_frame = tk.Frame(container, relief="sunken", borderwidth=2)
        text_frame.pack(fill="both", expand=True)
        self.credits = tk.Text(
            text_frame,
            wrap="word",
            width=64,
            height=18,
            relief="flat",
            padx=12,
            pady=12,
            cursor="arrow",
        )
        scrollbar = tk.Scrollbar(text_frame, command=self.credits.yview)
        self.credits.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.credits.pack(side="left", fill="both", expand=True)
        self.credits.tag_configure("center", justify="center")
        self.credits.tag_configure("heading", justify="center", font=("Sans", 10, "bold"))
        self.credits.tag_configure("title", justify="center", font=("Sans", 12, "bold"))
        self.insert_credits()
        self.credits.configure(state="disabled")
        tk.Button(
            container,
            text="Cerrar",
            image=self.images.load("Exit.png"),
            compound="left",
            command=self.destroy,
            default="active",
            padx=16,
            pady=6,
        ).pack(pady=(12, 0))
        self.bind("<Return>", lambda event: self.destroy())
        self.bind("<Escape>", lambda event: self.destroy())
        self._scroll_job = self.after(100, self.scroll_credits)

    def insert_credits(self) -> None:
        blocks = (
            (f"gpdftk v{__version__}\n\n", "title"),
            ("Autor\n\n", "heading"),
            ("Esteban M. Navas Martín\n", "center"),
            ('Administrador Informático del I.E.S. "Valle del Jerte"\n\n', "center"),
            ("Aplicación original creada con Gambas 1.9.49 bajo LinEx 2006\n", "center"),
            ("Compilada en Gambas 2.7 en Debian Lenny\n\n", "center"),
            ("Versión migrada a Python con Tkinter\n", "heading"),
            ("Textos originales, con iconos renovados y diseño compacto actualizado.\n", "center"),
        )
        for text, tag in blocks:
            self.credits.insert("end", text, tag)

    def scroll_credits(self) -> None:
        self.credits.yview_scroll(1, "units")
        if self.credits.yview()[1] >= 1.0:
            self.credits.yview_moveto(0)
        self._scroll_job = self.after(50, self.scroll_credits)

    def destroy(self) -> None:
        if self._scroll_job is not None:
            self.after_cancel(self._scroll_job)
            self._scroll_job = None
        super().destroy()


class MainWindow(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        hide_hidden_files(self)
        self.images = Images()
        self.pdf = PdfTk()
        self.title(f"gpdftk v{__version__} - GUI para PDF Toolkit")
        self.iconphoto(True, self.images.application_icon())
        self.resizable(False, False)
        container = tk.Frame(self, padx=12, pady=12)
        container.pack(fill="both", expand=True)
        operations = tk.Frame(container)
        operations.pack(fill="x")
        for column in range(4):
            operations.columnconfigure(column, weight=1, uniform="operations")
        buttons = (
            ("Comprimir\narchivo PDF", "ark.png", CompressDialog),
            ("Descomprimir\narchivo PDF", "ark_extract.png", DecompressDialog),
            ("Ajustar\npermisos", "view_right.png", PermissionsDialog),
            ("Reparar\narchivo PDF", "edit_add.png", RepairDialog),
            ("Dividir\narchivo PDF", "editcut.png", SplitDialog),
            ("Unir\narchivos PDF", "kwikdisk.png", MergeDialog),
            ("Extraer pág.\nde un PDF", "editpaste.png", ExtractDialog),
            ("Borrar páginas\nde un PDF", "eraser.png", DeleteDialog),
            ("Encriptar\narchivo PDF", "file_locked.png", EncryptDialog),
            ("Desencriptar\narchivo PDF", "unlock.png", DecryptDialog),
            ("Añadir marca\nde agua", "mail.png", WatermarkDialog),
            ("Orientación\nde páginas", "view_orientation.png", RotateDialog),
            ("Metadatos", "metadata.png", MetadataDialog),
            ("Intercalar\npáginas", "shuffle.png", ShuffleDialog),
            ("Numerar\npáginas", "numbering.png", NumberingDialog),
            ("Cabeceras y\npies", "headers.png", HeaderFooterDialog),
        )
        for index, (label, icon, dialog_class) in enumerate(buttons):
            row, column = divmod(index, 4)
            tk.Button(
                operations,
                text=label,
                image=self.images.load(icon),
                compound="left",
                command=lambda dialog=dialog_class: self.open_dialog(dialog),
            ).grid(row=row, column=column, padx=6, pady=6, sticky="ew")
        bottom = tk.Frame(container)
        bottom.pack(fill="x", pady=(10, 0))
        bottom.columnconfigure(0, weight=1)
        bottom.columnconfigure(4, weight=1)
        tk.Button(
            bottom,
            text="Acerca de",
            image=self.images.load("acercade.png"),
            compound="left",
            command=lambda: self.open_dialog(AboutDialog),
            padx=12,
            pady=6,
        ).grid(row=0, column=1, padx=5)
        tk.Button(
            bottom,
            text="Manual",
            image=self.images.load("manual.png"),
            compound="left",
            command=lambda: self.open_dialog(ManualDialog),
            padx=12,
            pady=6,
        ).grid(row=0, column=2, padx=5)
        tk.Button(
            bottom,
            text="Salir",
            image=self.images.load("Exit.png"),
            compound="left",
            command=self.destroy,
            padx=12,
            pady=6,
        ).grid(row=0, column=3, padx=5)
        self.bind("<Alt-a>", lambda event: self.open_dialog(AboutDialog))
        self.bind("<Alt-m>", lambda event: self.open_dialog(ManualDialog))
        self.bind("<Alt-s>", lambda event: self.destroy())
        apply_theme(self)
        self.update_idletasks()
        center_window(self, max(self.winfo_reqwidth(), 760), self.winfo_reqheight())

    def open_dialog(self, dialog_class: type[ModalDialog]) -> None:
        dialog = dialog_class(self, self)
        self.wait_window(dialog)


def main() -> None:
    app = MainWindow()
    app.mainloop()
