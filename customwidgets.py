import customtkinter as ctk
from typing import Callable

class NumberInput(ctk.CTkFrame):
    """ For Input fields requiring number, set name field for name of setting and command field for callback function. Value and name are sent to callback """
    def __init__(self, master, fg="transparent", min: int=0, max: int=float('inf'), default: int=0, name: str=None, command: Callable=None, **kwargs):
        super().__init__(master, fg_color=fg, **kwargs)
        self.master = master
        self.min = min
        self.max = max
        self.default=default
        self.name = name 
        self.listen_command = command

        self.deincrement_button = ctk.CTkButton(
            self, text="-", font=("Arial Bold", 20), 
            width=20, height=5, command=self.deincrement)
        
        self.deincrement_button.pack(side="left", padx=2)
        self.StringVar = ctk.StringVar(self, value=str(default))
        self.number_entry = ctk.CTkEntry(
            self,
            width=50,
            justify="center",
            textvariable=self.StringVar,
            validate="key",
            validatecommand=(self.register(self.validate_input), '%P')
        )
        self.number_entry.pack(side="left", padx=2)
        self.increment_button = ctk.CTkButton(
            self, text="+", font=("Arial Bold", 20), 
            width=20, height=5, command=self.increment)
        self.increment_button.pack(side="left", padx=2)

        self.StringVar.trace_add("write", self._on_value_changed)

    def set_value(self, n: int):
        new_input = int(n)
        if self.validate_input(new_input):
            self.StringVar.set(new_input)
            
    def _on_value_changed(self, *_):
        val = self.StringVar.get()
        if val == "":
            return
        if self.listen_command:
            self.listen_command(int(val), self.name)

    def deincrement(self,amount=1):
        input = self.StringVar.get()
        if input == "":
            self.StringVar.set(str(self.min))
            return
        n = int(input)
        new_input = str(n - amount)
        if self.validate_input(new_input):
            self.StringVar.set(new_input)

    def increment(self,amount=1):
            input = self.StringVar.get()
            if input == "":
                self.StringVar.set(str(self.min))
                return
            n = int(input)
            new_input = str(n + amount)
            if self.validate_input(new_input):
                    self.StringVar.set(new_input)

    def validate_input(self, user_input: str):
        if user_input == "":
            return True
        # No leading zero, check if the input is a digit, and in range of min and max values
        return (not user_input.startswith("0") or user_input == "0") and user_input.isdigit() and self.min <= int(user_input) <= self.max
        