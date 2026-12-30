"""Button that saves the user's changes as an IPS patch."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import filedialog as fd

from app.controls.section import section

IPS_FILETYPES = (('IPS patch', '*.ips'),)

class patch_saver(section):
    def __init__(self,parentFrame:tk.Frame=None,r:int=0,c:int=0,get_game=None):
        super().__init__(name=self.__class__.__name__,parentFrame=parentFrame,r=r,c=c)
        self.get_game = get_game # Returns the loaded Struct_Game, or None
        self.element  = ttk.Button(self.frame, text="Save IPS Patch", command=self.save)
        self.element.grid(row=0, column=0)

    def save(self):
        game = self.get_game()
        if game is None:
            messagebox.showinfo("Save IPS Patch", "Open a ROM first.")
            return
        changes = game.getChangedBytes()
        if not changes:
            messagebox.showinfo("Save IPS Patch", "There are no changes to save.")
            return
        path = fd.asksaveasfilename(
            title="Save IPS Patch",
            initialfile=f"{Path(game.rom_path).stem}.ips",
            defaultextension=".ips",
            filetypes=IPS_FILETYPES)
        if not path: # Dialog was cancelled
            return
        if Path(path).resolve() == Path(game.rom_path).resolve():
            messagebox.showerror("Save IPS Patch", "That is your ROM file. Pick a different name for the patch.")
            return
        try:
            Path(path).write_bytes(game.to_ips_patch())
        except OSError as error:
            messagebox.showerror("Save IPS Patch", f"The patch could not be saved.\n\n{error}")
            return
        messagebox.showinfo("Save IPS Patch", f"Saved {len(changes)} changed bytes to:\n{path}")
