from __future__ import annotations

import tkinter as tk


def _create_rounded_rect(canvas: tk.Canvas, size: int, radius: int, fill: str) -> None:
    """Draw a filled rounded square background using basic canvas primitives."""
    canvas.create_rectangle(radius, 0, size - radius, size, fill=fill, outline=fill)
    canvas.create_rectangle(0, radius, size, size - radius, fill=fill, outline=fill)
    canvas.create_arc(0, 0, 2 * radius, 2 * radius, start=90, extent=90, fill=fill, outline=fill)
    canvas.create_arc(size - 2 * radius, 0, size, 2 * radius, start=0, extent=90, fill=fill, outline=fill)
    canvas.create_arc(0, size - 2 * radius, 2 * radius, size, start=180, extent=90, fill=fill, outline=fill)
    canvas.create_arc(
        size - 2 * radius,
        size - 2 * radius,
        size,
        size,
        start=270,
        extent=90,
        fill=fill,
        outline=fill,
    )


def _build_logo(root: tk.Misc, size: int) -> tk.PhotoImage | None:
    canvas: tk.Canvas | None = None
    try:
        if size <= 0:
            return None

        canvas = tk.Canvas(root, width=size, height=size, highlightthickness=0, bd=0)

        bg = "#1e2a4a"
        accent = "#89b4fa"
        green = "#a6e3a1"

        radius = max(6, int(size * 0.2))
        _create_rounded_rect(canvas, size, radius, bg)

        t_size = max(12, int(size * 0.5))
        canvas.create_text(
            size / 2,
            size * 0.36,
            text="T",
            fill="#ffffff",
            font=("Times", t_size, "bold"),
        )

        line_y = size * 0.57
        line_w = max(1, int(size * 0.04))
        canvas.create_line(size * 0.24, line_y, size * 0.76, line_y, fill=accent, width=line_w)

        thsp_size = max(7, int(size * 0.14))
        canvas.create_text(
            size / 2,
            size * 0.74,
            text="THSP",
            fill=accent,
            font=("Courier", thsp_size, "bold"),
        )

        dot = max(4, int(size * 0.14))
        margin = max(3, int(size * 0.08))
        canvas.create_oval(
            size - margin - dot,
            margin,
            size - margin,
            margin + dot,
            fill=green,
            outline="",
        )

        canvas.update_idletasks()
        ps = canvas.postscript(
            colormode="color",
            x=0,
            y=0,
            width=size,
            height=size,
            pagewidth=f"{size}p",
            pageheight=f"{size}p",
        )
        return tk.PhotoImage(master=root, data=ps, format="postscript")
    except Exception:
        return None
    finally:
        if canvas is not None:
            canvas.destroy()


def create_logo_image(root: tk.Misc, size: int = 64) -> tk.PhotoImage | None:
    """Create the main THSP logo image with no external dependencies."""
    try:
        return _build_logo(root, size=size)
    except Exception:
        return None


def create_favicon(root: tk.Misc, size: int = 32) -> tk.PhotoImage | None:
    """Create a small favicon version of the THSP logo."""
    try:
        return _build_logo(root, size=size)
    except Exception:
        return None

