with import <nixpkgs> { };

let
  pythonPackages = python3Packages;
in pkgs.mkShell rec {
  name = "impurePythonEnv";
  venvDir = "./.venv";
  buildInputs = [
    pythonPackages.sqlalchemy 
    pythonPackages.venvShellHook
    pythonPackages.python
    pythonPackages.pip
    pythonPackages.django
    pythonPackages.requests
    pythonPackages.pip
    pythonPackages.django
    pythonPackages.mysqlclient
    pythonPackages.python-dateutil
  ];

  # Run this command, only after creating the virtual environment
  postVenvCreation = ''
    unset SOURCE_DATE_EPOCH
    pip install -r requirements.txt
  '';

  # Now we can execute any commands within the virtual environment.
  # This is optional and can be left out to run pip manually.
  postShellHook = ''
    # allow pip to install wheels
    unset SOURCE_DATE_EPOCH
  '';

}