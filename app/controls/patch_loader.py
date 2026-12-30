"""Button that opens an existing IPS patch to carry on editing it."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import filedialog as fd

from app.controls.section import section

TITLE         = "Open IPS Patch"
IPS_FILETYPES = (('IPS patch', '*.ips'), ('All files', '*.*'))

class patch_loader(section):
    def __init__(self,parentFrame:tk.Frame=None,r:int=0,c:int=0,get_game=None,on_loaded=None):
        super().__init__(name=self.__class__.__name__,parentFrame=parentFrame,r=r,c=c)
        self.get_game  = get_game  # Returns the loaded Struct_Game, or None
        self.on_loaded = on_loaded # Called once the game holds the patch's changes
        self.element   = ttk.Button(self.frame, text=TITLE, command=self.load)
        self.element.grid(row=0, column=0)

    def load(self):
        game = self.get_game()
        if game is None:
            messagebox.showinfo(TITLE, "Open the ROM this patch was made for first.")
            return
        path = fd.askopenfilename(title=TITLE, filetypes=IPS_FILETYPES)
        if not path: # Dialog was cancelled
            return
        if game.getChangedBytes() and not messagebox.askyesno(TITLE, "This replaces all changes made since you opened the ROM. Continue?"):
            return
        try:
            game.load_ips_patch(Path(path).read_bytes())
        except (OSError, ValueError) as error:
            messagebox.showerror(TITLE, f"The patch could not be opened.\n\n{error}")
            return
        if self.on_loaded is not None:
            self.on_loaded()

        changes = game.getChangedBytes()
        if not changes:
            message = "This patch makes no changes to the ROM you have open. Is that ROM already patched?"
        else:
            message = f"Loaded {len(changes)} changed bytes."
            if game.other_changes:
                message += (f"\n\n{len(game.other_changes)} of them are in parts of the ROM this editor doesn't show. "
                            "They are kept when you save.")
        messagebox.showinfo(TITLE, message)
