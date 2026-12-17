; Inno Setup 6 script for Café TLU desktop.
; Build the desktop executable first (desktop/cafe_tlu.spec), then compile
; this file on Windows with ISCC or the Inno Setup IDE.

#define MyAppName "Café TLU"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Café TLU"
#define MyAppExeName "CafeTLU.exe"

[Setup]
AppId={{8B9B5D5B-5D3E-4A4B-9C8E-3A6B2D7C4E21}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\CafeTLU
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..\dist\installer
OutputBaseFilename=CafeTLU-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
VersionInfoVersion=1.0.0.0
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Tạo lối tắt ngoài Desktop"; GroupDescription: "Lối tắt:"; Flags: unchecked

[Files]
Source: "..\dist\CafeTLU.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Khởi chạy {#MyAppName}"; Flags: nowait postinstall skipifsilent
