import tkinter as tk


class StatusLight(tk.Frame):
    def __init__(self, master, label_text):
        super().__init__(master)
        self.canvas = tk.Canvas(self, width=20, height=20, highlightthickness=0)
        self.light = self.canvas.create_oval(2, 2, 18, 18, fill="red", outline="black")
        self.canvas.pack(side="left", padx=(0, 6))
        self.label = tk.Label(self, text=label_text)
        self.label.pack(side="left")

    def set_ok(self):
        self.canvas.itemconfig(self.light, fill="green")

    def set_error(self):
        self.canvas.itemconfig(self.light, fill="red")

    def set_process(self):
        self.canvas.itemconfig(self.light, fill="orange")

class LoginFrame(tk.Frame):
    def validate_id(self):
        user_input=self.username.get()
        if len(user_input)>0:
            self.register_button.configure(state=tk.NORMAL)
            if getattr(self, 'warning_label', None) is not None:
                try:
                    self.warning_label.destroy()
                except Exception:
                    pass
                self.warning_label = None
            try:
                self.set_id_button.configure(bg=self.default_set_id_bg)
            except Exception:
                pass
        else:
            self.register_button.configure(state=tk.DISABLED)
            self.set_id_button.configure(bg="red")
            if getattr(self, 'warning_label', None) is None:
                lbl = tk.Label(self, text="Enter valid ID", fg="red")
                lbl.grid(row=1, column=0, columnspan=3)
                self.warning_label = lbl


    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(3, weight=1)

        self.username = tk.StringVar()

        self.warning_label = None

        label = tk.Label(self, text="Enter your ID")
        label.grid(row=0, column=0, padx=10, pady=10)

        entry = tk.Entry(self, textvariable=self.username)
        entry.grid(row=0, column=1, padx=10, pady=10)

        self.set_id_button=tk.Button(self, text="Set ID",command=self.validate_id)
        self.set_id_button.grid(row=0, column=2, padx=10, pady=10)
        self.default_set_id_bg = self.set_id_button.cget('bg')

        self.register_button = tk.Button(
            self,
            text="Register to TTP",
            state=tk.DISABLED,
            command=lambda:( self.register_to_ttp_status.set_process(),
                             self.generate_rsa_keys_status.set_process(),
                             self.generate_id_status.set_process() )
        )

        self.register_button.grid(row=2, column=0, padx=10, pady=10)

        self.generate_id_status=StatusLight(self, "Generate ID")
        self.generate_id_status.grid(row=2, column=1, padx=10, pady=10, columnspan=2, sticky="w")

        self.generate_rsa_keys_status=StatusLight(self, "Generate RSA keys")
        self.generate_rsa_keys_status.grid(row=3, column=1, padx=10, pady=10, columnspan=2, sticky="w")

        self.register_to_ttp_status=StatusLight(self, "Register to TTP")
        self.register_to_ttp_status.grid(row=4, column=1, padx=10, pady=10, columnspan=2, sticky="w")


class ClientFrame(tk.Frame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)

        # request serivce - radiobutton, data transfer so entry
        tk.Label(self, text="Select service").grid(row=0, column=0, padx=10, pady=10, columnspan=1)

        self.service_buttons = []
        selected_service = tk.StringVar()
        radio_button_values = {
            "Data transfer": "data_transfer",
            "Web service": "web_service"
        }

        # Set a default value
        selected_service.set("data_transfer")

        row_num = 0
        for (text, value) in radio_button_values.items():
            rb = tk.Radiobutton(
                self,
                text=text,
                variable=selected_service,
                value=value,
                indicatoron=0,
                width=20
            )
            rb.grid(row=row_num, column=3, padx=10, pady=5, sticky="w")
            self.service_buttons.append(rb)
            row_num += 1

        self.request_service_button=tk.Button(
            self,
            text="Request service",
        )

        self.request_service_button.grid(row=row_num, column=0, padx=10, pady=5, columnspan=3)

        # status light for server and user auth
        # text feild for data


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