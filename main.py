"""Entry point for Vikram Betal maze game."""

from game.app import VikramBetalApp


def main() -> None:
    app = VikramBetalApp()
    app.run()


if __name__ == "__main__":
    main()
