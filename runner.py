import os
import subprocess

def getApps():
	localDir = os.path.expanduser("~/.local/share/applications")
	apps = os.listdir(localDir)
	#apps += os.listdir("/usr/share/applications")

	return apps

def runApp(app):
	print(app)
	localDir = os.path.expanduser("~/.local/share/applications")
	subprocess.Popen(os.path.join(localDir, app))
