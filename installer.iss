; Inno Setup script - builds DuluSetup.exe, a normal Windows installer for Dulu.
; Build dist\Dulu.exe first (PyInstaller), then compile this with ISCC.exe.

#define AppName "Dulu"
#define AppVersion "1.1"
#define AppExe "Dulu.exe"

[Setup]
AppId={{6F3B2C1E-8D4A-4E7B-9C21-D0A1F5E3B7C9}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=UTAMU Game Development
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=installer
OutputBaseFilename=DuluSetup
SetupIconFile=assets\dulu.ico
UninstallDisplayIcon={app}\{#AppExe}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "dist\{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{group}\Uninstall {#AppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent
