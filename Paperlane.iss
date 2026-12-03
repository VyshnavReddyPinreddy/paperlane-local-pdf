
#define MyAppName "Paperlane"
#define MyAppVersion "1.6.0"
#define MyAppPublisher "Paperlane"
#define MyAppExeName "Paperlane.exe"

[Setup]
AppId={{7CC6C561-9F2B-4B58-91BC-36F11EBEC803}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}

DefaultDirName={localappdata}\Programs\Paperlane
DefaultGroupName=Paperlane

PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

OutputDir=installer-output
OutputBaseFilename=Paperlane-Setup

Compression=lzma2
SolidCompression=yes
WizardStyle=modern

UninstallDisplayName=Paperlane
UninstallDisplayIcon={app}\Paperlane.exe

DisableProgramGroupPage=yes
AllowNoIcons=yes
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "dist\Paperlane\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Paperlane"; Filename: "{app}\Paperlane.exe"
Name: "{autodesktop}\Paperlane"; Filename: "{app}\Paperlane.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Paperlane.exe"; Description: "Launch Paperlane"; Flags: nowait postinstall skipifsilent
