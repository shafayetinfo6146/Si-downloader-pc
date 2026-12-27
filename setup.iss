[Setup]
AppName=SI Downloader
AppVersion=1.5
DefaultDirName={localappdata}\Programs\SI Downloader
PrivilegesRequired=lowest
OutputDir=out
OutputBaseFilename=SI-Downloader-Setup
[Files]
Source: "dist\SIDownloader.exe"; DestDir: "{app}"
Source: "bin\*.exe"; DestDir: "{app}"
Source: "extension\*"; DestDir: "{%USERPROFILE}\SI Downloader Extension"
Source: "help.html"; DestDir: "{app}"
[Icons]
Name: "{autoprograms}\SI Downloader"; Filename: "{app}\SIDownloader.exe"
Name: "{autodesktop}\SI Downloader"; Filename: "{app}\SIDownloader.exe"
[Tasks]
Name: "startup"; Description: "Start with Windows"
[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "SIDownloader"; ValueData: """{app}\SIDownloader.exe"" --hidden"; Tasks: startup; Flags: uninsdeletevalue
[Run]
Filename: "{app}\help.html"; Flags: shellexec postinstall; Description: "Add the browser extension"
Filename: "{app}\SIDownloader.exe"; Flags: nowait postinstall; Description: "Open SI Downloader"
