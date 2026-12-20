import os
import subprocess
import configparser
import json
import re
import shlex
from pathlib import Path

projDir = Path(__file__).resolve().parent
indexDir = projDir / "index.json"

def getApps():
	apps = []
	ignore = []
	try:
		with open(indexDir, "r") as f:
			data = json.load(f)
			apps = data["apps"]
			ignore = data["ignore"]
	except Exception as e:
		print(e)
	if apps == []:
		refresh(apps, ignore)
		return apps, None
	else:
		return apps, ignore

def refresh(apps, ignore, on_done=None):
	global seenFiles
	localDir = os.path.expanduser("~/.local/share/applications")
	try:
		seenFiles = {item["File"] for item in apps}
	finally:
		pass
	readFilesIn("/usr/share/applications", apps, ignore)
	readFilesIn(localDir, apps, ignore)
	
	if seenFiles:
		for file in seenFiles:
			for i, app in enumerate(apps):
				if app.get("File") == file:
					del apps[i]
					break
	
	with open(indexDir, "w") as f:
		data = {"apps":apps,"ignore":ignore}
		json.dump(data, f, indent=4)
		
	if on_done is not None: on_done()

def readFilesIn(dir, apps, ignore):
	global seenFiles
	for app in os.listdir(dir):
		if not app.endswith(".desktop") or app in ignore:
			continue
		if app in seenFiles:
			seenFiles.remove(app)
			continue
		config = configparser.ConfigParser(interpolation=None)
		config.read(os.path.join(dir,app))
		if "Desktop Entry" in config:
			entry = config["Desktop Entry"]
			if entry.getboolean("Hidden", fallback=False) or entry.getboolean("NoDisplay", fallback=False) or "OnlyShowIn" in entry:
				ignore.append(app)
				continue
			if not entry.get("Type") == "Application":
				continue
			rawExec = entry.get("Exec", "")
			execCommand = re.sub(r'\s*%[a-zA-Z]', '', rawExec).strip()
			apps.append({
				"File":app,
				"Name":entry.get("Name"),
				"Exec":execCommand
			})

def runApp(app):
	command = shlex.split(app["Exec"])
	subprocess.Popen(command ,start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
