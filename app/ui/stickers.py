import os

import customtkinter as ctk
from PIL import Image

from app.helper import ASSETS_DIR, WRITE_DIR


STICKER_SPECS = [
    ('star.png', 0.08, 0.10, 42),
    ('rocket.png', 0.78, 0.14, 48),
    ('trophy.png', 0.88, 0.58, 44),
    ('target.png', 0.10, 0.72, 40),
    ('spark.png', 0.05, 0.40, 34),
    ('books.png', 0.55, 0.84, 40),
]

_CACHE = {}


def sticker_path(name):
    candidates = [
        os.path.join(ASSETS_DIR, 'stickers', name),
        os.path.join(WRITE_DIR, 'assets', 'stickers', name),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return ''


def sticker_image(name, size=36):
    key = (name, size)
    if key in _CACHE:
        return _CACHE[key]
    path = sticker_path(name)
    if not path:
        return None
    img = ctk.CTkImage(light_image=Image.open(path), size=(size, size))
    _CACHE[key] = img
    return img


class StickerLayer(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color='transparent')
        self.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.lower()
        self._imgs = []
        self._labels = []
        for name, rx, ry, size in STICKER_SPECS:
            img = sticker_image(name, size)
            if img is None:
                continue
            self._imgs.append(img)
            label = ctk.CTkLabel(self, text='', image=img, fg_color='transparent')
            label.place(relx=rx, rely=ry, anchor='center')
            self._labels.append(label)
        self.bind('<Configure>', self._keep_back)

    def _keep_back(self, _event=None):
        try:
            self.lower()
        except Exception:
            pass
