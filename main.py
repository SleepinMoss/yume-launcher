import tkinter as tk
import tomllib
from runner import getApps, runApp

# Import
with open("config.toml", "rb") as f:
	config = tomllib.load(f)

apps = getApps()

# Set up
root = tk.Tk(className="yume-launcher")
root.attributes("-type", "dialog")
root.geometry(f"{config["main"]["width"]}x{config["main"]["height"]}")
root.config(bg=config["main"]["bg"])

searchBox = tk.Label(root, text="", fg=config["searchbox"]["fg"], bg=config["searchbox"]["bg"])
searchBox.pack(padx=config["main"]["padx"],pady=config["main"]["pady"],fill="both")
search = ""

listBox = tk.Listbox(root)
listBox.pack(fill="both",expand=True,padx=config["main"]["padx"],pady=config["main"]["pady"])

for app in apps:
	listBox.insert(tk.END, app)

listBox.selection_set(0)
selected = 0

# func n stuff

def scroll(i):
	global selected
	selected += i
	if selected <= 0: selected = 0
	if selected >= len(apps)-1: selected = len(apps)-1
	listBox.selection_clear(0, tk.END)
	listBox.selection_set(selected)
	listBox.see(selected)

def keyPress(event):
	global search
	if event.keysym == "Escape":
		root.destroy()
	elif event.keysym == "Up":
		scroll(-1)
	elif event.keysym == "Down":
		scroll(1)
	elif event.keysym == "Return":
		runApp(apps[selected])
		root.destroy()
	elif event.keysym == "BackSpace":
		search = search[:-1]
		searchBox.config(text=search)
	elif event.char and len(event.char) == 1 and event.char.isprintable:
		search += event.char
		searchBox.config(text=search)
		

root.bind("<KeyPress>", keyPress)

root.mainloop()
