
from database import initialize
from gui.app import BusApp


if __name__ == "__main__":

    initialize()

    app = BusApp()

    app.mainloop()
