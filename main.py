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
	highlightthickness=config["searchbox"]["border"],
	highlightbackground=config["searchbox"]["bordercolor"],
	padx=config["searchbox"]["insidepadx"],
	pady=config["searchbox"]["insidepady"],
	anchor="w"
)
searchBox.pack(padx=config["searchbox"]["padx"],pady=config["searchbox"]["pady"],fill="both")
search = ""

# Listbox
listFrame = tk.Frame(
	mainFrame,
	bg=config["main"]["bg"]
)
listFrame.pack(padx=config["listbox"]["padx"],pady=config["listbox"]["pady"],fill="both",expand=True)

def refreshListContent(search=""):
	listItem = []
	for i, app in enumerate(apps):
		if search.lower() in apps[i]["Name"].lower():
			listItem.append(apps[i]["Name"])
	return listItem

def scrollListTo(selected, listItem):
	item = 0
	for i, app in enumerate(listItem):
		if i >= selected - config["listbox"]["verticalitem"] + 1:
			listShownItem[item].config(text=app)
			item += 1
			if len(listShownItem) == item: break

def clearList():
	for i, item in enumerate(listShownItem):
		listShownItem[i].config(text="")

def select(selected):
	if selected >= config["listbox"]["verticalitem"]:
		selected = config["listbox"]["verticalitem"] - 1
	for i, app in enumerate(listShownItem):
		if i == selected:
			listShownItem[i].config(
				bg=config["listbox"]["selectbackground"],
				fg=config["listbox"]["selectforeground"],
				highlightthickness=config["listbox"]["selectborder"],
				highlightbackground=config["listbox"]["selectbordercolor"],
			)
		else:
			listShownItem[i].config(
				bg=config["listbox"]["bg"],
				fg=config["listbox"]["fg"],
				highlightthickness=config["listbox"]["border"],
				highlightbackground=config["listbox"]["bordercolor"],
			)

listItem = refreshListContent()
repeat = config["listbox"]["verticalitem"]
listShownItem = []
for i, app in enumerate(listItem):
	if repeat == 0: break
	else: repeat -= 1
	listShownItem.append(tk.Label(
		listFrame,
		font=(config["listbox"]["fontname"],config["listbox"]["fontsize"]),
		text=app,
		fg=config["listbox"]["fg"],
		bg=config["listbox"]["bg"],
		highlightthickness=config["listbox"]["border"],
		highlightbackground=config["listbox"]["bordercolor"],
		padx=config["listbox"]["innerpadx"],
		pady=config["listbox"]["innerpady"],
		anchor="w"
	))
	listShownItem[i].pack(padx=config["listbox"]["innerpadx"],pady=config["listbox"]["innerpady"], fill="both")
selected = 0
select(selected)

# TO DO, separate refreshlist from the list manager itself. Refresh list is supposed to just literally refreshing the list, not scrolling manager
#def refreshListContent(search="", selected=0):
#	offset = 0
#	if selected >= config["listbox"]["verticalitem"]:
#		offset = abs(config["listbox"]["verticalitem"] - 1 - selected)
#	listLength = 0
#	repeat = config["listbox"]["verticalitem"]
#	offs = offset
#	for i, app in enumerate(list(apps)):
#		if search.lower() in app["Name"].lower():
#			if offs != 0:
#				offs -= 1
#				continue
#			listShownItem[config["listbox"]["verticalitem"]-repeat-1].config(text=apps[i]["Name"]) # forgive me
#			listLength += 1
#			if repeat == 0: break
#			else: repeat -= 1
#	if listLength <= config["listbox"]["verticalitem"]-1:
#		for i, app in enumerate(listShownItem):
#			if i >= listLength:
#				listShownItem[i].config(text="")
#	select(selected-offset)

# refresh index threading
if ignore != None:
	threading.Thread(
		target=refresh,
		args=(apps, ignore, lambda: root.after(0, refreshListContent(search)),),
		daemon=True
	).start()

# main function
def keyPress(event):
	global search, selected
	if event.keysym == "Escape":
		root.destroy()
		
	elif event.keysym == "Up":
		selected -= 1
		if selected <= 0:
			selected = 0
		listItem = refreshListContent(search)
		clearList()
		scrollListTo(selected, listItem)
		select(selected)
		
	elif event.keysym == "Down":
		selected += 1
		if selected >= len(apps)-1:
			selected = len(apps)-1
		listItem = refreshListContent(search)
		clearList()
		scrollListTo(selected, listItem)
		select(selected)
		
	elif event.keysym == "Return":
		listItem = refreshListContent(search)
		selection = listItem[selected]
		if selection:
			for i, item in enumerate(apps):
				if selection == item["Name"]:
					runApp(apps[i])
					root.destroy()
					
	elif event.keysym == "BackSpace":
		search = search[:-1]
		if search:
			searchBox.config(text=search,fg=config["searchbox"]["fg"])
		else:
			searchBox.config(text=config["searchbox"]["temporarytext"],fg=config["searchbox"]["temporarytextcolor"])
		selected = 0
		offset = 0
		listItem = refreshListContent(search)
		clearList()
		scrollListTo(selected, listItem)
		select(selected)
		
	elif event.char and len(event.char) == 1 and event.char.isprintable():
		search += event.char
		searchBox.config(text=search,fg=config["searchbox"]["fg"])
		selected = 0
		offset = 0
		listItem = refreshListContent(search)
		clearList()
		scrollListTo(selected, listItem)
		select(selected)

root.bind("<KeyPress>", keyPress)

root.mainloop()
