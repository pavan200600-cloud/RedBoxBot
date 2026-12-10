#!/usr/bin/env python3
"""RedBox Bot for Windows: add exactly one red rectangle to each selected image in a ZIP."""
from __future__ import annotations
import io, json, re, zipfile
from pathlib import Path, PurePosixPath
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw

IMAGE_EXTS = {'.png', '.jpg', '.jpeg', '.bmp', '.tif', '.tiff'}
RED = '#ff0000'

def natural_key(s):
    return [int(x) if x.isdigit() else x.casefold() for x in re.split(r'(\d+)', s)]

def is_junk(name):
    p = PurePosixPath(name)
    return '__MACOSX' in p.parts or p.name == '.DS_Store' or p.name.startswith('._')

class RedBoxBot:
    def __init__(self, root):
        self.root = root
        root.title('RedBox Bot — One Box Per Image')
        root.geometry('1180x820')
        self.zip_path = None
        self.zf = None
        self.names = []
        self.index = 0
        self.boxes = {}
        self.photo = None
        self.current_image = None
        self.scale = 1.0
        self.offset = (0, 0)
        self.drag_start = None
        self.preview_box = None
        self.display_box = None
        self.color = tk.StringVar(value=RED)
        self.width = tk.IntVar(value=4)
        self.status = tk.StringVar(value='Open a target ZIP to begin.')
        self._build_ui()

    def _build_ui(self):
        top = ttk.Frame(self.root, padding=8); top.pack(fill='x')
        ttk.Button(top, text='Open Target ZIP', command=self.open_zip).pack(side='left', padx=3)
        ttk.Button(top, text='Previous', command=self.previous).pack(side='left', padx=3)
        ttk.Button(top, text='Next', command=self.next).pack(side='left', padx=3)
        ttk.Button(top, text='Clear Box', command=self.clear_box).pack(side='left', padx=3)
        ttk.Button(top, text='Skip Image', command=self.skip_image).pack(side='left', padx=3)
        ttk.Button(top, text='Export ZIP', command=self.export_zip).pack(side='left', padx=12)
        ttk.Label(top, text='Border:').pack(side='left', padx=(12, 3))
        ttk.Spinbox(top, from_=1, to=20, width=4, textvariable=self.width).pack(side='left')
        ttk.Label(top, text='Colour:').pack(side='left', padx=(12, 3))
        ttk.Entry(top, textvariable=self.color, width=10).pack(side='left')
        self.counter = ttk.Label(top, text='0 / 0'); self.counter.pack(side='right', padx=8)

        self.canvas = tk.Canvas(self.root, background='#252525', highlightthickness=0, cursor='crosshair')
        self.canvas.pack(fill='both', expand=True, padx=8, pady=5)
        self.canvas.bind('<ButtonPress-1>', self.on_down)
        self.canvas.bind('<B1-Motion>', self.on_move)
        self.canvas.bind('<ButtonRelease-1>', self.on_up)
        bottom = ttk.Frame(self.root, padding=8); bottom.pack(fill='x')
        ttk.Label(bottom, textvariable=self.status).pack(side='left', fill='x', expand=True)
        ttk.Label(bottom, text='Drag once to draw ONE box around all relevant code lines.').pack(side='right')
        self.root.bind('<Left>', lambda e: self.previous())
        self.root.bind('<Right>', lambda e: self.next())
        self.root.bind('<Return>', lambda e: self.next())

    def open_zip(self):
        path = filedialog.askopenfilename(title='Select target ZIP', filetypes=[('ZIP files', '*.zip')])
        if not path: return
        try:
            new_zip = zipfile.ZipFile(path, 'r')
            names = sorted([n for n in new_zip.namelist() if not n.endswith('/') and not is_junk(n) and Path(n).suffix.lower() in IMAGE_EXTS], key=natural_key)
            if not names: raise ValueError('No supported images found in this ZIP.')
            if self.zf: self.zf.close()
            self.zf, self.zip_path, self.names = new_zip, Path(path), names
            self.index, self.boxes = 0, {}
            state_path = self.state_path()
            if state_path.exists():
                try:
                    data = json.loads(state_path.read_text(encoding='utf-8'))
                    if data.get('zip') == str(self.zip_path) and data.get('size') == self.zip_path.stat().st_size:
                        self.boxes = data.get('boxes', {})
                except Exception: pass
            self.show_image()
            self.status.set(f'Loaded {len(names)} images. Drag one box around the relevant code lines.')
        except Exception as exc:
            messagebox.showerror('Cannot open ZIP', str(exc))

    def state_path(self):
        return self.zip_path.with_name(self.zip_path.stem + '_redbox_progress.json')

    def save_state(self):
        if not self.zip_path: return
        data = {'zip': str(self.zip_path), 'size': self.zip_path.stat().st_size, 'boxes': self.boxes}
        self.state_path().write_text(json.dumps(data, indent=2), encoding='utf-8')

    def load_current_image(self):
        raw = self.zf.read(self.names[self.index])
        im = Image.open(io.BytesIO(raw))
        im.load()
        return im.copy()

    def show_image(self):
        if not self.zf or not self.names: return
        try:
            self.current_image = self.load_current_image()
            self.root.update_idletasks()
            cw, ch = max(200, self.canvas.winfo_width()), max(200, self.canvas.winfo_height())
            iw, ih = self.current_image.size
            self.scale = min(cw / iw, ch / ih, 1.0)
            dw, dh = max(1, round(iw*self.scale)), max(1, round(ih*self.scale))
            self.offset = ((cw-dw)//2, (ch-dh)//2)
            shown = self.current_image.copy().convert('RGB').resize((dw, dh), Image.Resampling.LANCZOS)
            self.photo = ImageTk.PhotoImage(shown)
            self.canvas.delete('all')
            self.canvas.create_image(*self.offset, image=self.photo, anchor='nw', tags='image')
            self.display_box = None
            box = self.boxes.get(self.names[self.index])
            if box: self.draw_display_box(box)
            self.counter.config(text=f'{self.index+1} / {len(self.names)}   •   {len(self.boxes)} boxed')
            self.status.set(self.names[self.index] + (' — box saved' if box else ' — no box yet'))
        except Exception as exc:
            messagebox.showerror('Image error', str(exc))

    def draw_display_box(self, box):
        ox, oy = self.offset; s = self.scale
        x0,y0,x1,y1 = box
        coords = (ox+x0*s, oy+y0*s, ox+x1*s, oy+y1*s)
        self.canvas.delete('redbox')
        self.canvas.create_rectangle(*coords, outline=self.color.get(), width=max(1, int(self.width.get())), tags='redbox')
        self.display_box = coords

    def canvas_to_image(self, x, y):
        ox, oy = self.offset; iw, ih = self.current_image.size
        ix = max(0, min(iw-1, round((x-ox)/self.scale)))
        iy = max(0, min(ih-1, round((y-oy)/self.scale)))
        return ix, iy

    def on_down(self, event):
        if self.current_image is None: return
        x,y = self.canvas_to_image(event.x, event.y)
        self.drag_start = (x,y); self.preview_box = (x,y,x,y)

    def on_move(self, event):
        if not self.drag_start: return
        x,y = self.canvas_to_image(event.x, event.y)
        x0,y0 = self.drag_start
        self.preview_box = (min(x0,x), min(y0,y), max(x0,x), max(y0,y))
        self.draw_display_box(self.preview_box)

    def on_up(self, event):
        if not self.drag_start: return
        x,y = self.canvas_to_image(event.x, event.y); x0,y0 = self.drag_start
        box = [min(x0,x), min(y0,y), max(x0,x), max(y0,y)]
        self.drag_start = None
        if box[2]-box[0] < 3 or box[3]-box[1] < 3:
            self.show_image(); return
        self.boxes[self.names[self.index]] = box
        self.save_state(); self.draw_display_box(box)
        self.counter.config(text=f'{self.index+1} / {len(self.names)}   •   {len(self.boxes)} boxed')
        self.status.set('One box saved for this image. Draw again to replace it; it never adds a second box.')

    def clear_box(self):
        if not self.zf: return
        self.boxes.pop(self.names[self.index], None); self.save_state(); self.show_image()

    def skip_image(self): self.next()
    def previous(self):
        if self.zf and self.index > 0: self.index -= 1; self.show_image()
    def next(self):
        if self.zf and self.index < len(self.names)-1: self.index += 1; self.show_image()

    def export_zip(self):
        if not self.zf: messagebox.showinfo('Open ZIP first', 'Choose a target ZIP first.'); return
        if not self.boxes: messagebox.showinfo('No boxes', 'Draw at least one red box before exporting.'); return
        try:
            color = self.color.get().strip()
            if not re.fullmatch(r'#[0-9a-fA-F]{6}', color): raise ValueError('Colour must be like #FF0000.')
            rgb = tuple(bytes.fromhex(color[1:])); width = max(1, min(20, int(self.width.get())))
            out_path = self.zip_path.with_name(self.zip_path.stem + '_Red_Boxes.zip')
            with zipfile.ZipFile(out_path, 'w', compression=zipfile.ZIP_DEFLATED) as out:
                for info in self.zf.infolist():
                    if info.is_dir() or is_junk(info.filename): continue
                    data = self.zf.read(info.filename)
                    box = self.boxes.get(info.filename)
                    if box:
                        with Image.open(io.BytesIO(data)) as src:
                            im = src.copy(); d = ImageDraw.Draw(im)
                            x0,y0,x1,y1 = map(int, box)
                            d.rectangle((x0,y0,x1,y1), outline=rgb, width=width)
                            buf = io.BytesIO(); fmt = src.format or 'PNG'
                            save_kwargs = {}
                            if fmt == 'JPEG': save_kwargs['quality'] = 95
                            im.save(buf, format=fmt, **save_kwargs); data = buf.getvalue()
                    out.writestr(info, data)
            messagebox.showinfo('Export complete', f'Saved {len(self.boxes)} boxed images to:\n{out_path}')
            self.status.set(f'Exported: {out_path}')
        except Exception as exc:
            messagebox.showerror('Export failed', str(exc))

if __name__ == '__main__':
    root = tk.Tk()
    app = RedBoxBot(root)
    root.mainloop()
