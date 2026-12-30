"""Button that saves the user's changes as an IPS patch and a patched ROM."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import filedialog as fd

from app.controls.section import section
from app.file_io.ips import apply_ips

TITLE         = "Save Patch and ROM"
IPS_FILETYPES = (('IPS patch', '*.ips'),)

class patch_saver(section):
    def __init__(self,parentFrame:tk.Frame=None,r:int=0,c:int=0,get_game=None):
        super().__init__(name=self.__class__.__name__,parentFrame=parentFrame,r=r,c=c)
        self.get_game = get_game # Returns the loaded Struct_Game, or None
        self.element  = ttk.Button(self.frame, text=TITLE, command=self.save)
        self.element.grid(row=0, column=0)

    def save(self):
        game = self.get_game()
        if game is None:
            messagebox.showinfo(TITLE, "Open a ROM first.")
            return
        changes = game.getChangedBytes()
        if not changes:
            messagebox.showinfo(TITLE, "There are no changes to save.")
            return
        chosen = fd.asksaveasfilename(
            title=TITLE,
            initialfile=f"{Path(game.rom_path).stem} (edited).ips",
            defaultextension=".ips",
            filetypes=IPS_FILETYPES)
        if not chosen: # Dialog was cancelled
            return
        ips_path = Path(chosen)
        if ips_path.suffix.lower() != ".ips":
            ips_path = Path(f"{chosen}.ips")
        gg_path = ips_path.with_suffix(".gg")

        if Path(game.rom_path).resolve() in (ips_path.resolve(), gg_path.resolve()):
            messagebox.showerror(TITLE, f"That would replace the ROM you have open:\n{game.rom_path}\n\nPick a different name.")
            return
        # The save dialog only asks about replacing the exact file that was chosen
        replaced = [path.name for path in (ips_path, gg_path) if path.exists() and path != Path(chosen)]
        if replaced and not messagebox.askyesno(TITLE, f"Replace {' and '.join(replaced)}?"):
            return

        try:
            patch   = game.to_ips_patch()
            patched = apply_ips(Path(game.rom_path).read_bytes(), patch)
            ips_path.write_bytes(patch)
            gg_path.write_bytes(patched)
        except (OSError, ValueError) as error:
            messagebox.showerror(TITLE, f"The files could not be saved.\n\n{error}")
            return
        messagebox.showinfo(TITLE, f"Saved {len(changes)} changed bytes to:\n{ips_path}\n{gg_path}")
