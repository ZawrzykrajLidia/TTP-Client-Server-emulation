import tkinter as tk



class LoginFrame(tk.Frame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self.label=tk.Label(self, text="Login")
        self.label.pack()


class ClientFrame(tk.Frame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self.label=tk.Label(self, text="Client Interface")
        self.label.pack()

class MainApp(tk.Tk):
    def show_frame(self, frame):
        # Bring the specified frame to the front
        frame_instance = self.frames[frame]
        self.currentFrame = frame_instance
        frame_instance.tkraise()

    def __init__(self):
        super().__init__()
        # Set up the main window
        self.title("Client GUI")
        self.geometry("500x600")
        self.currentFrame = None

        # Container for switching between frames
        self.container=tk.Frame(self)
        self.container.pack(fill="both", expand=True)

        # Initialize frames
        self.frames = {}
        for frame in (LoginFrame, ClientFrame):
            frame_instance = frame(self.container, self)
            self.frames[frame] = frame_instance
            frame_instance.grid(row=0, column=0, sticky="nsew")


        self.show_frame(LoginFrame)

        self.button=tk.Button(
            self,
            text="Switch frames",
            command=lambda:self.show_frame(ClientFrame) if isinstance(self.currentFrame, LoginFrame)  else self.show_frame(LoginFrame)
        )
        self.button.pack(side="bottom")


if __name__ == "__main__":
    app = MainApp()
    app.mainloop()