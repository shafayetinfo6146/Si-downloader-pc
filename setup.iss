[Setup]
AppName=SI Downloader
AppVersion=3.2
DefaultDirName={localappdata}\Programs\SI Downloader
PrivilegesRequired=lowest
OutputDir=out
OutputBaseFilename=SI-Downloader-Setup
[Files]
Source: "dist\SIDownloader\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs
Source: "dist\si-cli.exe"; DestDir: "{app}"
Source: "bin\*.exe"; DestDir: "{app}"
Source: "extension\*"; DestDir: "{%USERPROFILE}\SI Downloader Extension"; Flags: recursesubdirs createallsubdirs
Source: "help.html"; DestDir: "{app}"
[Icons]
Name: "{autoprograms}\SI Downloader"; Filename: "{app}\SIDownloader.exe"
Name: "{autodesktop}\SI Downloader"; Filename: "{app}\SIDownloader.exe"
[Tasks]
Name: "startup"; Description: "Start with Windows"
Name: "links"; Description: "Open magnet links and .torrent files with SI Downloader"
[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "SIDownloader"; ValueData: """{app}\SIDownloader.exe"" --hidden"; Tasks: startup; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\magnet"; ValueType: string; ValueData: "URL:magnet"; Tasks: links; Flags: uninsdeletevalue uninsdeletekeyifempty
Root: HKCU; Subkey: "Software\Classes\magnet"; ValueType: string; ValueName: "URL Protocol"; ValueData: ""; Tasks: links; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\magnet\shell\open\command"; ValueType: string; ValueData: """{app}\SIDownloader.exe"" ""%1"""; Tasks: links; Flags: uninsdeletevalue uninsdeletekeyifempty
Root: HKCU; Subkey: "Software\Classes\SIDownloader.torrent\shell\open\command"; ValueType: string; ValueData: """{app}\SIDownloader.exe"" ""%1"""; Tasks: links; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\.torrent"; ValueType: string; ValueData: "SIDownloader.torrent"; Tasks: links; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "SIDownloader"; Flags: uninsdeletevalue dontcreatekey
[UninstallRun]
Filename: "{sys}\taskkill.exe"; Parameters: "/F /IM SIDownloader.exe"; Flags: runhidden; RunOnceId: "stop"
[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var Code: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM SIDownloader.exe', '', SW_HIDE, ewWaitUntilTerminated, Code);
  Result := '';
end;
[Run]
Filename: "{app}\SIDownloader.exe"; Parameters: "--make-folders"; Flags: runhidden waituntilterminated
Filename: "{app}\SIDownloader.exe"; Flags: nowait; Check: WizardSilent
Filename: "{app}\help.html"; Flags: shellexec postinstall skipifsilent; Description: "Add the browser extension"
Filename: "{app}\SIDownloader.exe"; Flags: nowait postinstall skipifsilent; Description: "Open SI Downloader"
