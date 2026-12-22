; Inno Setup script for Folder Generator / Ordnergenerator
; Build: ISCC.exe /DDistDir=<PyInstaller dist\Ordnergenerator> /DAppDir=<folder with README.md, LIESMICH.md, .ico> Ordnergenerator.iss

#define AppName "Folder Generator"
#define AppVersion "1.1.0"
#define AppExe "Ordnergenerator.exe"

[Setup]
; Same AppId as 1.0.0, so this version upgrades an existing installation.
AppId={{6F1C2B7A-3D4E-4A8B-9C21-7E5D0F4A1B93}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppName}
DefaultDirName={autopf}\Ordnergenerator
DisableProgramGroupPage=yes
; Default: install for the current user only, no admin rights needed.
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputBaseFilename=Ordnergenerator-Setup-{#AppVersion}
SetupIconFile={#AppDir}\ordnergenerator.ico
UninstallDisplayIcon={app}\{#AppExe}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
; English is the default; a dialog at the start lets the user pick German.
ShowLanguageDialog=yes
LanguageDetectionMethod=none

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"

[CustomMessages]
english.ShortcutName=Folder Generator
german.ShortcutName=Ordnergenerator

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; Shortcuts of version 1.0.0
Type: files; Name: "{autoprograms}\Ordnergenerator.lnk"
Type: files; Name: "{autodesktop}\Ordnergenerator.lnk"

[Files]
Source: "{#DistDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#AppDir}\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#AppDir}\LIESMICH.md"; DestDir: "{app}"; Flags: ignoreversion

[INI]
; The language picked in setup becomes the app's starting language,
; unless the user already chose one in the app. It can be changed in the app at any time.
Filename: "{userappdata}\Ordnergenerator\settings.ini"; Section: "settings"; Key: "language"; String: "{language}"; Flags: createkeyifdoesntexist

[Icons]
Name: "{autoprograms}\{cm:ShortcutName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{cm:ShortcutName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{cm:ShortcutName}}"; Flags: nowait postinstall skipifsilent
