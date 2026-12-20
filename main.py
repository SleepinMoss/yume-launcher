import tkinter as tk
import tomllib
from runner import getApps, runApp, refresh
import threading
from pathlib import Path

# Import
projDir = Path(__file__).resolve().parent
runnerDir = projDir / "runner.py"
confDir = projDir / "config.toml"

with open(confDir, "rb") as f:
	config = tomllib.load(f)

apps, ignore = getApps()

# Set up
root = tk.Tk(className="yume-launcher")
root.geometry(f"{config["main"]["width"]}x{config["main"]["height"]}")
root.config(bg=config["main"]["bg"])

mainFrame = tk.Frame(
	root,
	bg=config["main"]["bg"],
)
mainFrame.pack(padx=config["main"]["padx"],pady=config["main"]["pady"],fill="both",expand=True)

searchBox = tk.Label(
	mainFrame, 
	font=(config["searchbox"]["fontname"],config["searchbox"]["fontsize"]),
	text=config["searchbox"]["temporarytext"],
	fg=config["searchbox"]["temporarytextcolor"],
	bg=config["searchbox"]["bg"],
	highlightthickness=config["searchbox"]["highlightthickness"],
	highlightbackground=config["listbox"]["highlightbackground"],
	padx=config["searchbox"]["insidepadx"],
	pady=config["searchbox"]["insidepady"],
	anchor="w"
)
searchBox.pack(padx=config["searchbox"]["padx"],pady=config["searchbox"]["pady"],fill="both")
search = ""

listBox = tk.Listbox(
	mainFrame,
	font=(config["searchbox"]["fontname"],config["searchbox"]["fontsize"]),
	bg=config["listbox"]["bg"],
	fg=config["listbox"]["fg"],
	borderwidth=0,
	highlightthickness=config["listbox"]["highlightthickness"],
	highlightbackground=config["listbox"]["highlightbackground"],
	selectbackground=config["listbox"]["selectbackground"],
	selectforeground=config["listbox"]["selectforeground"],
	selectborderwidth=config["listbox"]["selectborderwidth"],
	activestyle="none",
)
listBox.pack(fill="both",expand=True,padx=config["listbox"]["padx"],pady=config["listbox"]["pady"])

for i, app in enumerate(apps):
	listBox.insert(tk.END, apps[i]["Name"])

listBox.selection_set(0)
selected = 0
listLen = len(apps)

# func n stuff

def scroll(i):
	global selected, listLen
	if listLen == 0:
		selected = 0
	if selected <= 0: selected = 0
	if selected >= listLen-1: selected = listLen-1
	listBox.selection_clear(0, tk.END)
	listBox.selection_set(selected)
	listBox.see(selected)

def refreshList(search=""):
	global listLen
	listBox.delete(0, tk.END)
	listLen = 0
	for i, app in enumerate(list(apps)):
		if search.lower() in app["Name"].lower():
			listBox.insert(tk.END, apps[i]["Name"])
			listLen += 1
	scroll(0)

if ignore != None:
	threading.Thread(
		target=refresh,
		args=(apps, ignore, lambda: root.after(0, refreshList(search)),),
		daemon=True
	).start()

def keyPress(event):
	global search, selected
	if event.keysym == "Escape":
		root.destroy()
	elif event.keysym == "Up":
		selected -= 1
		scroll(selected)
	elif event.keysym == "Down":
		selected += 1
		scroll(selected)
	elif event.keysym == "Return":
		selection = listBox.curselection()
		if selection:
			app = listBox.get(selection[0])
			for i, item in enumerate(apps):
				if app == item["Name"]:
					runApp(apps[i])
					root.destroy()
	elif event.keysym == "BackSpace":
		search = search[:-1]
		if search:
			searchBox.config(text=search,fg=config["searchbox"]["fg"])
		else:
			searchBox.config(text=config["searchbox"]["temporarytext"],fg=config["searchbox"]["temporarytextcolor"])
		refreshList(search)
	elif event.char and len(event.char) == 1 and event.char.isprintable():
		search += event.char
		searchBox.config(text=search,fg=config["searchbox"]["fg"])
		refreshList(search)

root.bind("<KeyPress>", keyPress)

root.mainloop()
