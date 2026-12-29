; Instalador para el usuario actual: no pide permisos de administrador.
; Lo compila GitHub Actions; la versión llega en la variable de entorno VERSION.
#define Version GetEnv("VERSION")

[Setup]
; No cambiar nunca AppId: así las versiones nuevas reemplazan a la anterior
AppId={{AE78C33E-1683-49A2-9186-8F1488C93710}
AppName=TranslateScreen
AppVersion={#Version}
AppPublisher=Kronoku
AppPublisherURL=https://kronoku.github.io/
DefaultDirName={localappdata}\Programs\TranslateScreen
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
SetupIconFile=..\recursos\robot.ico
UninstallDisplayIcon={app}\TranslateScreen.exe
LicenseFile=..\LICENSE
OutputDir=..\dist
OutputBaseFilename=TranslateScreen-Setup
WizardStyle=modern

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "inicio"; Description: "Iniciar TranslateScreen con Windows"
Name: "escritorio"; Description: "Crear acceso directo en el escritorio"; Flags: unchecked

[Files]
Source: "..\dist\TranslateScreen.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENCIAS_DE_TERCEROS.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{userprograms}\TranslateScreen"; Filename: "{app}\TranslateScreen.exe"
Name: "{userstartup}\TranslateScreen"; Filename: "{app}\TranslateScreen.exe"; Tasks: inicio
Name: "{userdesktop}\TranslateScreen"; Filename: "{app}\TranslateScreen.exe"; Tasks: escritorio

[Run]
Filename: "{app}\TranslateScreen.exe"; Description: "Abrir TranslateScreen"; Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "{sys}\taskkill.exe"; Parameters: "/im TranslateScreen.exe /f"; Flags: runhidden; RunOnceId: "Cerrar"

[Code]
{ Cierra la copia abierta para poder reemplazarla al actualizar }
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Codigo: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/im TranslateScreen.exe /f', '', SW_HIDE, ewWaitUntilTerminated, Codigo);
  Sleep(1000);
  Result := '';
end;
