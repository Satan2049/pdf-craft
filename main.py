import sys

def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("cli", "--cli"):
        from cli import main as cli_main
        raise SystemExit(cli_main(sys.argv[2:]))

    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help", "help"):
        print("PDF Craft")
        print("  python main.py          Launch GUI")
        print("  python main.py cli -h   Command-line tools")
        return

    from gui.main_window import MainWindow

    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
