# Folder Generator (Ordnergenerator)

A small Windows app that creates random folders and files with made-up names such as
`backup_Syncdraft_Synclist`, filled with nonsense text. The app is in English by default
and can be switched to German.

![Folder Generator window](docs/screenshot.jpg)

## Download

Get `Ordnergenerator-Setup-1.1.0.exe` from the
[latest release](../../releases/latest) and run it. Python and admin rights are not required.

The installer is not code-signed, so Windows SmartScreen may show a warning.
To continue, choose **More info → Run anyway**.

## Use

1. Choose a target folder.
2. Choose a base word, the number of top-level folders and the maximum depth.
3. Click **Create folders**.

The app only creates new items. It never overwrites or deletes anything.

More details: [English](app/README.md) · [Deutsch](app/LIESMICH.md)

## Run from source

Python 3 on Windows, no extra packages:

```
python app/ordnergenerator.pyw
python app/ordnergenerator.pyw "C:\path\to\target" --word Sync --folders 6 --depth 5 --lang en
```

## Build the installer

Needs Python 3 and [Inno Setup 6](https://jrsoftware.org/isinfo.php):

```
pip install pyinstaller
powershell -ExecutionPolicy Bypass -File build.ps1
```

The installer is written to `dist/`.
