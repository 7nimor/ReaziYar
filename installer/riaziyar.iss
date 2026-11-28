#define MyAppName "ریاضی‌یار ششم"
#define MyAppVersion "1.0"
#define MyAppPublisher "نیما اورنگی"
#define MyAppExeName "Riaziyar.exe"

[Setup]
AppId={{A7C3E2F1-9B4D-4E8A-91C2-6D5F0B8A1E33}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\Riaziyar
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=Riaziyar-Setup
SetupIconFile=..\assets\app.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma
SolidCompression=yes
WizardStyle=modern
InfoBeforeFile=about-fa.txt
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "ایجاد میانبر روی دسکتاپ"; GroupDescription: "میانبرها:"; Flags: checkedonce

[Files]
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "اجرای ریاضی‌یار"; Flags: nowait postinstall skipifsilent

[Code]
function InitializeSetup(): Boolean;
begin
  MsgBox(
    'این محصول حاصل تلاش معلم کلاس ششم مدرسه شهید نیک‌نژاد ناحیه ۴ کرج، نیما اورنگی تهیه شده است.',
    mbInformation, MB_OK);
  Result := True;
end;
