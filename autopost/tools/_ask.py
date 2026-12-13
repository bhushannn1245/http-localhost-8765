"""Ask for a value in the terminal. Pasting works (Ctrl+V or right-click); if you just press
Enter, the value is read from the clipboard instead, so you can copy first and press Enter."""


def ask(label):
    v = input(f"{label} (paste with Ctrl+V, or copy it and just press Enter): ").strip()
    if not v:
        try:
            import tkinter
            r = tkinter.Tk()
            r.withdraw()
            v = r.clipboard_get().strip()
            r.destroy()
            print(f"  read {len(v)} characters from the clipboard")
        except Exception:
            v = ""
    if not v:
        raise SystemExit(f"Nothing entered for {label}. Run the tool again.")
    return v.strip().strip('"')
