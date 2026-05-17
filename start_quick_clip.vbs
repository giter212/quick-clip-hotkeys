Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
appDir = fso.GetParentFolderName(WScript.ScriptFullName)
shell.Run "pyw -3.11 """ & appDir & "\quick_clip_hotkeys.pyw""", 0, False
