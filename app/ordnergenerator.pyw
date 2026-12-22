"""Folder Generator / Ordnergenerator – creates random decoy folders and files.

Window: start without arguments.
Command line:
    Ordnergenerator.exe TARGET [--word Sync] [--folders 6] [--depth 5] [--seed 42] [--lang en|de]

Only creates NEW items; never overwrites or deletes anything.
The UI language (English by default) is stored in %APPDATA%\\Ordnergenerator\\settings.ini.
"""
import argparse
import configparser
import os
import random
import sys

# ---------- Languages ----------
SPRACHEN = {
    "en": {
        "name": "English",
        "praefixe": ["new_", "old_", "temp_", "backup_", "x_", "_", "2023_", ""],
        "endungen": ["Stack", "List", "Pattern", "Draft"],
        "adjektive": ["square", "cheerful", "whispering", "half", "lost", "forgotten",
                      "ancient", "striped", "blue", "wobbly", "double", "crooked"],
        "verben": ["dances", "waits", "tips over", "whispers", "sleeps", "calculates", "wobbles", "counts"],
        "kopie": "_copy", "alt": "_OLD",
        "saetze": [
            "Note: {a} is not a {b}, even if it {v}.",
            "{a} {v} {n} times, but {b} stays {adj}.",
            "Why does {a} never {v0} without {b}?",
        ],
        "csv": "name;value;state",
        "ui": {
            "title": "Folder Generator",
            "target": "Target folder",
            "browse": "Browse …",
            "word": "Base word",
            "folders": "Top-level folders",
            "depth": "Max. depth",
            "run": "Create folders",
            "language": "Language",
            "pick_first": "Please choose a target folder first.",
            "done": "Done: {o} folders and {d} files in {z}",
            "missing": "Target folder does not exist: {z}",
        },
    },
    "de": {
        "name": "Deutsch",
        "praefixe": ["neu_", "alt_", "temp_", "backup_", "x_", "_", "2023_", ""],
        "endungen": ["Stapel", "Liste", "Muster", "Entwurf"],
        "adjektive": ["eckiger", "fröhlicher", "flüsternder", "halber", "verlorener", "vergessener",
                      "uralter", "gestreifter", "blauer", "wackliger", "doppelter", "schiefer"],
        "verben": ["tanzt", "wartet", "kippt", "flüstert", "schläft", "rechnet", "wackelt", "zählt"],
        "kopie": "_kopie", "alt": "_ALT",
        "saetze": [
            "Merke: {a} ist kein {b}, auch wenn es {v}.",
            "{a} {v} {n} Mal, aber {b} bleibt {adj}.",
            "Warum {v} der {a} eigentlich nie ohne {b}?",
        ],
        "csv": "name;wert;zustand",
        "ui": {
            "title": "Ordnergenerator",
            "target": "Zielordner",
            "browse": "Wählen …",
            "word": "Grundwort",
            "folders": "Ordner oben",
            "depth": "Max. Tiefe",
            "run": "Ordner erzeugen",
            "language": "Sprache",
            "pick_first": "Bitte zuerst einen Zielordner wählen.",
            "done": "Fertig: {o} Ordner und {d} Dateien in {z}",
            "missing": "Zielordner existiert nicht: {z}",
        },
    },
}
STANDARD = "en"
# Inno Setup passes its language names ("english"/"german") into settings.ini
ALIASE = {"english": "en", "german": "de", "deutsch": "de"}
DATEITYPEN = [".ini", ".html", ".md", ".dat", ".json", ".txt", ".log", ".csv"]


def norm_sprache(code):
    code = (code or "").strip().lower()
    code = ALIASE.get(code, code)
    return code if code in SPRACHEN else STANDARD


# ---------- Settings ----------
def einstellungsdatei():
    basis = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(basis, "Ordnergenerator", "settings.ini")


def lade_sprache():
    cp = configparser.ConfigParser(strict=False)  # tolerate duplicate sections
    try:
        cp.read(einstellungsdatei(), encoding="utf-8-sig")  # tolerates a BOM
        return norm_sprache(cp.get("settings", "language", fallback=STANDARD))
    except (configparser.Error, OSError):
        return STANDARD


def speichere_sprache(code):
    pfad = einstellungsdatei()
    cp = configparser.ConfigParser(strict=False)  # tolerate duplicate sections
    try:
        cp.read(pfad, encoding="utf-8-sig")
        if not cp.has_section("settings"):
            cp.add_section("settings")
        cp.set("settings", "language", code)
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, "w", encoding="utf-8") as f:
            cp.write(f)
    except (configparser.Error, OSError):
        pass  # not being able to save the language must not break the app


# ---------- Generator ----------
class Generator:
    def __init__(self, wort="Sync", seed=None, sprache=STANDARD):
        self.rnd = random.Random(seed)
        self.L = SPRACHEN[norm_sprache(sprache)]
        self.w = wort.strip() or "Sync"
        self.woerter = [self.w] + [self.w + e.lower() for e in self.L["endungen"]]

    # ---------- Names ----------
    def wort(self):
        return self.rnd.choice(self.woerter)

    def name(self):
        r, L = self.rnd, self.L
        teil = r.choice([
            lambda: self.wort(),
            lambda: f"{r.choice(L['adjektive'])}_{self.wort()}",
            lambda: f"{self.wort()}_{self.wort()}",
        ])()
        endung = r.choice(["", "", f"_v{r.randint(1, 9)}_final", L["kopie"], L["alt"], "(2)",
                           f"_{r.randint(100, 999)}"])
        return r.choice(L["praefixe"]) + teil + endung

    # ---------- Contents ----------
    def satz(self):
        r, L = self.rnd, self.L
        v = r.choice(L["verben"])
        # "{v0}" = base form for English questions ("dances" -> "dance")
        v0 = v[:-1] if v.endswith("s") and not v.endswith("ss") else v
        v0 = v0.replace("s over", " over")
        return r.choice(L["saetze"]).format(a=self.wort(), b=self.wort(), v=v, v0=v0,
                                            n=r.randint(2, 99), adj=r.choice(L["adjektive"]))

    def inhalt(self, typ):
        r, L = self.rnd, self.L
        adj = L["adjektive"]
        if typ == ".ini":
            zeilen = [f"[{self.wort()}]"] + [f"{self.wort().lower()}={r.choice(adj)}"
                                              for _ in range(r.randint(2, 5))]
        elif typ == ".md":
            zeilen = [f"# {self.wort()} {r.choice(L['verben'])}", ""] + [f"- {self.satz()}"
                                                                          for _ in range(r.randint(2, 4))]
        elif typ == ".json":
            paare = ", ".join(f'"{self.wort().lower()}": "{r.choice(adj)}"'
                              for _ in range(r.randint(1, 3)))
            zeilen = ["{" + paare + "}"]
        elif typ == ".html":
            zeilen = [f"<html><head><title>{self.wort()}</title></head>",
                      f"<body><p>{self.satz()}</p></body></html>"]
        elif typ == ".csv":
            zeilen = [L["csv"]] + [f"{self.wort()};{r.randint(1, 999)};{r.choice(adj)}"
                                   for _ in range(r.randint(3, 6))]
        elif typ == ".log":
            zeilen = [f"2023-{r.randint(1, 12):02d}-{r.randint(1, 28):02d} "
                      f"{r.randint(0, 23):02d}:{r.randint(0, 59):02d} INFO {self.satz()}"
                      for _ in range(r.randint(3, 6))]
        else:
            zeilen = [self.satz() for _ in range(r.randint(1, 3))]
        return "\n".join(zeilen) + "\n"

    # ---------- Create ----------
    def frei(self, pfad):
        basis, i = pfad, 2
        while os.path.exists(pfad):
            pfad = f"{basis}({i})" if not os.path.splitext(basis)[1] else \
                f"{os.path.splitext(basis)[0]}({i}){os.path.splitext(basis)[1]}"
            i += 1
        return pfad

    def baue(self, ziel, ordner=6, tiefe=5, dateien=(0, 2), log=print):
        ui = self.L["ui"]
        if not os.path.isdir(ziel):
            raise ValueError(ui["missing"].format(z=ziel))
        zaehler = {"ordner": 0, "dateien": 0}

        def ebene(pfad, stufe):
            anzahl = ordner if stufe == 1 else self.rnd.randint(0, 3)
            for _ in range(anzahl):
                neu = self.frei(os.path.join(pfad, self.name()))
                os.makedirs(neu)
                zaehler["ordner"] += 1
                for _ in range(self.rnd.randint(*dateien)):
                    typ = self.rnd.choice(DATEITYPEN)
                    datei = self.frei(os.path.join(neu, self.name() + typ))
                    with open(datei, "x", encoding="utf-8") as f:
                        f.write(self.inhalt(typ))
                    zaehler["dateien"] += 1
                if stufe < tiefe and self.rnd.random() < 0.75:
                    ebene(neu, stufe + 1)

        ebene(ziel, 1)
        log(ui["done"].format(o=zaehler["ordner"], d=zaehler["dateien"], z=ziel))
        return zaehler


# ---------- Window ----------
def fenster():
    import tkinter as tk
    from tkinter import filedialog, messagebox

    root = tk.Tk()
    root.resizable(False, False)
    pad = {"padx": 8, "pady": 4}
    try:
        root.iconbitmap(os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))),
                                     "ordnergenerator.ico"))
    except tk.TclError:
        pass

    sprache = tk.StringVar(value=lade_sprache())
    ziel = tk.StringVar()
    wort = tk.StringVar(value="Sync")
    ordner = tk.IntVar(value=6)
    tiefe = tk.IntVar(value=5)
    texte = {}  # key -> widget whose text is translated

    def t(key):
        return SPRACHEN[sprache.get()]["ui"][key]

    texte["target"] = tk.Label(root)
    texte["target"].grid(row=0, column=0, sticky="w", **pad)
    tk.Entry(root, textvariable=ziel, width=42).grid(row=0, column=1, **pad)
    texte["browse"] = tk.Button(root, command=lambda: ziel.set(filedialog.askdirectory() or ziel.get()))
    texte["browse"].grid(row=0, column=2, **pad)
    texte["word"] = tk.Label(root)
    texte["word"].grid(row=1, column=0, sticky="w", **pad)
    tk.Entry(root, textvariable=wort, width=20).grid(row=1, column=1, sticky="w", **pad)
    texte["folders"] = tk.Label(root)
    texte["folders"].grid(row=2, column=0, sticky="w", **pad)
    tk.Spinbox(root, from_=1, to=50, textvariable=ordner, width=6).grid(row=2, column=1, sticky="w", **pad)
    texte["depth"] = tk.Label(root)
    texte["depth"].grid(row=3, column=0, sticky="w", **pad)
    tk.Spinbox(root, from_=1, to=8, textvariable=tiefe, width=6).grid(row=3, column=1, sticky="w", **pad)

    # Language selector (bottom right)
    namen = {SPRACHEN[c]["name"]: c for c in SPRACHEN}
    anzeige = tk.StringVar(value=SPRACHEN[sprache.get()]["name"])
    sprachzeile = tk.Frame(root)
    sprachzeile.grid(row=4, column=2, sticky="e", **pad)
    texte["language"] = tk.Label(sprachzeile)
    texte["language"].pack(side="left")
    tk.OptionMenu(sprachzeile, anzeige, *namen,
                  command=lambda n: wechsle(namen[n])).pack(side="left")

    status = tk.Label(root, text="", fg="#555")
    status.grid(row=5, column=0, columnspan=3, sticky="w", **pad)

    def los():
        if not ziel.get():
            messagebox.showwarning(t("title"), t("pick_first"))
            return
        try:
            Generator(wort.get(), sprache=sprache.get()).baue(
                ziel.get(), ordner.get(), tiefe.get(), log=lambda s: status.config(text=s))
        except Exception as e:  # noqa: BLE001
            messagebox.showerror(t("title"), str(e))

    texte["run"] = tk.Button(root, command=los, width=20)
    texte["run"].grid(row=4, column=1, sticky="w", **pad)

    def beschrifte():
        root.title(t("title"))
        for key, widget in texte.items():
            widget.config(text=t(key) + (":" if key == "language" else ""))

    def wechsle(code):
        sprache.set(code)
        speichere_sprache(code)
        status.config(text="")
        beschrifte()

    beschrifte()
    root.mainloop()


def main():
    if len(sys.argv) == 1:
        fenster()
        return
    p = argparse.ArgumentParser(description="Creates random decoy folders and files.")
    p.add_argument("ziel", metavar="target")
    p.add_argument("--word", "--wort", dest="wort", default="Sync")
    p.add_argument("--folders", "--ordner", dest="ordner", type=int, default=6)
    p.add_argument("--depth", "--tiefe", dest="tiefe", type=int, default=5)
    p.add_argument("--seed", type=int)
    p.add_argument("--lang", choices=sorted(SPRACHEN), help="language (default: saved setting, else en)")
    a = p.parse_args()
    Generator(a.wort, a.seed, a.lang or lade_sprache()).baue(a.ziel, a.ordner, a.tiefe)


if __name__ == "__main__":
    main()
