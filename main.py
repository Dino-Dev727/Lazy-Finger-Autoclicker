from tkinter import messagebox
import ctypes
from collections import deque
from dataclasses import asdict, dataclass, replace
from typing import Callable
import time
import customtkinter as ctk
from PIL import Image
import pynput.keyboard
import pynput.mouse
from pynput import keyboard, mouse
from pynput.keyboard import Key, KeyCode
from pynput.mouse import Button
import settings_handler
from customwidgets import NumberInput

ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("lazyfinger.autoclicker")
ctk.set_default_color_theme("themes/theme.json")
ctk.set_appearance_mode("system")

@dataclass
class config():
    toggle_key: str = "f2"
    toggle_key_enabled: bool = True
    start_position: tuple = (0,0)
    start_position_enabled: bool = False
    click_amount: int = 1
    click_interval_ms: int = 1000
    max_clicks: int = 0
    click_button: str = "left"
    topmost: bool = True

    def __post_init__(self):
        if type(self.start_position) == list:
            self.start_position = tuple(self.start_position)

configs = config(**settings_handler.get_settings())

class MainFrame(ctk.CTkFrame):
    def __init__(self, master: "App", **kwargs):
        super().__init__(master, **kwargs)
        self.master: "App" = master
        self.mouse_status_label = ctk.CTkLabel(self, text="CPS: 0", font=("Arial", 12))
        self.mouse_status_label.pack()
        self.toggle_button = ctk.CTkButton(
                    self, 
                    text="Start", 
                    font=("Arial Bold",20),
                    text_color=("black","white"),
                    fg_color=("#BAB7B7", "#343131"), 
                    hover_color=("#D1CCCC", "#474242"),
                    height=130, 
                    command=master.toggle_auto_clicker)
        self.toggle_button.pack()

class SettingsFrame(ctk.CTkFrame):
    def __init__(self, master: "App", **kwargs):
        super().__init__(master, **kwargs)
        self.master: "App" = master
        self.kwagrs = kwargs
        self.sample_config = replace(configs)
        # Setting for which button to press (Left, Midde, Right)
        self.toggle_key_label = ctk.CTkLabel(self, text="Toggle Key")
        self.toggle_key_label.pack()
        self.toggle_key_setting = ctk.CTkButton(self, text=configs.toggle_key.upper(), width=20, command=self.change_togglekey)
        self.toggle_key_setting.pack()
        self.toggle_key_enabled_Boolvar = ctk.BooleanVar(value=configs.toggle_key_enabled)
        self.toggle_key_enabled_setting = ctk.CTkSwitch(
            self, 
            text="Enabled",
            variable=self.toggle_key_enabled_Boolvar,
            onvalue=True,
            offvalue=False,
            command=lambda: self.update_setting(self.toggle_key_enabled_Boolvar.get(), "toggle_key_enabled"))
        self.toggle_key_enabled_setting.pack(pady=5)

        # Setting to set click position
        self.click_position_label = ctk.CTkLabel(self, text="Click Start Position")
        self.click_position_label.pack(pady=2)
        self.cord_format = str.maketrans({"[": "(", "]": ")", " ": ""}) # Format for displaying position in button text
        self.click_position_setting = ctk.CTkButton(self, text=str(configs.start_position).translate(self.cord_format), width=20, command=self.change_startpos)
        self.click_position_setting.pack()
        self.click_position_enabled_Boolvar = ctk.BooleanVar(value=configs.start_position_enabled)
        self.click_position_enabled_setting = ctk.CTkSwitch(
            self, 
            text="Enabled",
            variable=self.click_position_enabled_Boolvar,
            onvalue=True,
            offvalue=False,
            command=lambda: self.update_setting(self.click_position_enabled_Boolvar.get(), "start_position_enabled"))
        self.click_position_enabled_setting.pack(pady=5)

        # Toggle to click left or right
        self.click_button_label = ctk.CTkLabel(self, text="Click Button")
        self.click_button_label.pack()
        self.click_button_setting = ctk.CTkSegmentedButton(self, values=["Left", "Middle", "Right"], command=lambda o: self.update_setting(o, "click_button"))
        self.click_button_setting.set(configs.click_button.title())
        self.click_button_setting.pack()

        # Setting for how many clicks to make per wait time
        self.click_amount_setting_label = ctk.CTkLabel(self, text="Clicks per tick (1-1000)")
        self.click_amount_setting_label.pack(pady=2)
        self.click_amount_setting = NumberInput(self, name="click_amount", default=configs.click_amount, min=1, max=1000, command=self.update_setting)
        self.click_amount_setting.pack()

        # Setting for how much to wait between clicks
        self.click_interval_setting_label = ctk.CTkLabel(self, text="Tick Interval (ms)")
        self.click_interval_setting_label.pack(pady=2)
        self.click_interval_setting = NumberInput(self, name="click_interval_ms", default=configs.click_interval_ms, min=1, command=self.update_setting)
        self.click_interval_setting.pack()


        # Setting for max clicks
        self.max_click_setting_label = ctk.CTkLabel(self, text="Max Clicks (0 for None)")
        self.max_click_setting_label.pack(pady=2)
        self.max_click_setting = NumberInput(self, name="max_clicks", default=configs.max_clicks, command=self.update_setting)
        self.max_click_setting.pack()

        # Pin Window Setting (Topmost toggle)
        self.pin_window_setting_Boolvar = ctk.BooleanVar(value=configs.topmost)
        self.pin_window_setting = ctk.CTkCheckBox(
            self, 
            text="Pin to top",
            variable=self.pin_window_setting_Boolvar,
            onvalue=True,
            offvalue=False,
            command=lambda: self.update_setting(self.pin_window_setting_Boolvar.get(), "topmost"))
        self.pin_window_setting.pack(pady=15)

        # Reset defaults setting
        rest_defaults_setting = ctk.CTkButton(self, text="Reset Defaults", fg_color="red", hover_color="#8a0707", command=self.reset_defaults)
        rest_defaults_setting.pack(pady=5)

    def change_togglekey(self):
        # Prompt to change toggle key
        self.master.keyboard_callback = self._finish_togglekey
        self.toggle_key_setting.configure(text="Press any key")

    def _finish_togglekey(self, key: Key = None):
        self.master.keyboard_callback = None
        name = self.master.get_keyname(key)
        self.update_setting(name, "toggle_key")
        self.toggle_key_setting.configure(text=name.upper())

    def change_startpos(self):
        # Prompt to change start position
        self.master.mouse_callback = self._finish_startpos
        self.click_position_setting.configure(text="Click on screen")

    def _finish_startpos(self, x, y, button = None, pressed = None, bypass_active_check = False):
        if not self.master.window_active or bypass_active_check:
            self.master.mouse_callback = None
            pos = (x,y)
            self.update_setting(pos, "start_position")
            self.click_position_setting.configure(text=str(pos).translate(self.cord_format))

    def update_setting(self, v, name: str):
        setattr(self.sample_config, name, v)

    def update_settings(self):
        """ Run final settings code and save to main settings from sample_config """

        # Run finish togglekey if a key was never entered
        if self.master.keyboard_callback == self._finish_togglekey:
            self._finish_togglekey(key=KeyCode.from_char(configs.toggle_key))

        # Run finish start pos if a position was never decided
        if self.master.mouse_callback == self._finish_startpos:
            x,y = configs.start_position
            self._finish_startpos(x, y, bypass_active_check=True)

        # Check if any settings have ever changed and save changes
        if configs != self.sample_config:
            # Warn about disabling toggle key if disabled
            if not self.sample_config.toggle_key_enabled and configs.toggle_key_enabled:
                warning = messagebox.askokcancel(
                    parent=self,
                    title="Disable toggle key?",
                    message="Disabling toggle key would mean you have to " \
                    "manually click to go back to window to disabale " \
                    "autoclicker once started, " \
                    "which may cause issues. " \
                    "Click Ok to confirm or Cancel to enable toggle key.",
                    icon="warning"
                    )
                if not warning:
                    self.sample_config.toggle_key_enabled = True
                    self.toggle_key_enabled_setting.set(True)

            for k,v in asdict(self.sample_config).items():
                setattr(configs,k,v)
                settings_handler.update_setting(k,v)
            self.master.attributes("-topmost", configs.topmost)

    def reset_defaults(self):
        confirm = messagebox.askyesno(
            parent=self,
            title="Reset defaults",
            message="Are you sure you want to reset all settings to default?",
            icon="question"
            )
        if not confirm: return

        self.sample_config = config(**settings_handler.get_defaults())
        settings_handler.restore_default()
        self.update_settings()
        self.destroy()
        self.master.SettingsFrame = SettingsFrame(master=self.master, **self.kwagrs)
        self.master.SettingsFrame.pack()

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        # Inital window settings
        self.title("Lazy Finger Autoclicker")
        self.geometry("152x204")
        self.iconbitmap("images/app_icon.ico")
        self.eval('tk::PlaceWindow . center')
        self.after(100,self.show_in_taskbar)
        self.overrideredirect(True)
        self.attributes("-topmost", configs.topmost)
        self.resizable(False, False)
        #self.lift()
        #self.focus_force()
        """Variables"""
        self.mouse = pynput.mouse.Controller()
        self.keyboard = pynput.keyboard.Controller()
        self.mouse_callback: Callable = None
        self.keyboard_callback: Callable = None

        self.auto_click_active = False
        self.window_active = False
        self._auto_clicker_id = None
        self.click_times = deque() # For measuring CPS
        self.clicks = 0 # Keep track of clicks if there is a max for clicks
        """ GUI """
        """ Top Bar """
        self.top_bar = ctk.CTkFrame(self, height=30, corner_radius=0)
        self.top_bar.pack(side="top", fill="x")
        self.top_bar.pack_propagate(False) 
        # Logo and Title
        img = Image.open("images/window_logo.png")
        bbox = img.getbbox()
        if bbox:
            img = img.crop(bbox)
        w,h = img.size
        image_logo = ctk.CTkImage(dark_image=img, size=(int(18 * w /h), 18))
        self.logo_container = ctk.CTkLabel(self.top_bar, image=image_logo, text="")
        self.logo_container.pack(side="left", padx=(5,0))

        self.window_title = ctk.CTkLabel(self.top_bar,text="Lazy Finger")
        self.window_title.pack(side="left", padx=(4,0))
        # Buttons
        self.close_button = ctk.CTkButton(
            self.top_bar, 
            text="✕", 
            width=30, 
            height=30, 
            fg_color="transparent",
            hover_color="#ff4d4d", 
            text_color=(("black","white")),
            command=self.on_closing
        )
        self.close_button.pack(side="right")
        self.setting_button = ctk.CTkButton(
            self.top_bar,
            text="⚙",
            width=30,
            height=30,
            fg_color="transparent",
            hover_color="grey",
            text_color=(("black","white")),
            command=self.toggle_main_settings
        )

        self.setting_button.pack(side="right")
        
        # Bind Mouse Events for Dragging

        self.top_bar.bind("<Button-1>", self.start_drag)
        self.top_bar.bind("<B1-Motion>", self.do_drag)
        # Bind the rest of the elements for dragging events
        bind_types = {ctk.CTkLabel, ctk.CTkImage}
        for e in self.top_bar.winfo_children():
            if type(e) in bind_types:
                e.bind("<Button-1>", self.start_drag)
                e.bind("<B1-Motion>", self.do_drag)

        """ Main Frame """
        self.Mainframe = MainFrame(self, fg_color="transparent", corner_radius=0)
        self.Mainframe.pack(side="top", fill="both", expand=True)

        """ Settings Frame """
        self.SettingsFrame = SettingsFrame(self, fg_color="transparent", corner_radius=0)

        """ Focus Event binding """
        self.bind("<FocusIn>", self.on_focus_in)
        self.bind("<FocusOut>", self.on_focus_out)

        """ Start Keyboard Listener """
        self.keyboard_listner = keyboard.Listener(on_press=self.on_key_press)
        self.keyboard_listner.start()

        """ Start Mouse Listener """
        self.mouse_listener = mouse.Listener(on_click=self.on_mouse_press)
        self.mouse_listener.start()

        """Start CPS update function"""
        self.update_cps()

        """ Window Closing """
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    # Functions to handle moving the window around the screen
    def start_drag(self, event):
        self.x = event.x
        self.y = event.y

    def do_drag(self, event):
        deltax = event.x - self.x
        deltay = event.y - self.y
        new_x = self.winfo_x() + deltax
        new_y = self.winfo_y() + deltay
        self.geometry(f"+{new_x}+{new_y}")

    # Focus event handlers
    def on_focus_in(self, _):
        self.top_bar.configure(fg_color=("#D4CECE","#2b2b2b"))
        self.window_active = True

    def on_focus_out(self, _):
        self.top_bar.configure(fg_color=("grey","#393939"))
        self.window_active = False

    # Update CPS in click status
    def update_cps(self):
            now = time.time()
            while self.click_times and now - self.click_times[0] >= 1:
                self.click_times.popleft()
            current_cps = len(self.click_times)
            self.Mainframe.mouse_status_label.configure(text=f"CPS: {current_cps}")
            self.after(50, self.update_cps)

    # Auto Clicker Functions
    def _auto_clicker(self):
            """ Main loop for auto clicker """
            # Make sure that the auto clicker is still supposed to be running
            if self.auto_click_active:
                self._auto_clicker_id = self.after(configs.click_interval_ms , self._auto_clicker)
            elif self._auto_clicker_id:
                self.after_cancel(self._auto_clicker_id)
                self._auto_clicker_id = None
                return

            # Click the button and amount of times given, if the user is not in the window
            if not self.window_active:
                if configs.click_button.lower() == "left":
                    self.mouse.click(Button.left, configs.click_amount)
                elif configs.click_button.lower() == 'right':
                    self.mouse.click(Button.right, configs.click_amount)
                elif configs.click_button.lower() == 'middle':
                    self.mouse.click(Button.middle, configs.click_amount)
                # Track how many times clicks have been made if a max is set
                if configs.max_clicks:
                    self.clicks += configs.click_amount
                    if self.clicks >= configs.max_clicks:
                        self.toggle_auto_clicker()
                        self.clicks = 0

    def toggle_auto_clicker(self):
        if not self.auto_click_active:
            # Start
            self.auto_click_active = True

            if configs.start_position_enabled:
                self.window_active = False
                self.mouse.position = tuple(configs.start_position)

            self.Mainframe.toggle_button.configure(text="Stop")
            self._auto_clicker()
        else:
            # Stop
            self.auto_click_active = False
            if self._auto_clicker_id:
                self.after_cancel(self._auto_clicker_id)
                self._auto_clicker_id = None
            self.Mainframe.toggle_button.configure(text="Start")

    # Toggle between settings and main window
    def toggle_main_settings(self):
        if self.Mainframe.winfo_ismapped():
            # Display settings frame
            self.geometry("152x553")
            self.Mainframe.pack_forget()
            self.SettingsFrame.pack()
            self.setting_button.configure(text="✅")
        else:
            # Display main frame
            self.SettingsFrame.update_settings()
            self.geometry("152x204")
            self.SettingsFrame.pack_forget()
            self.Mainframe.pack()
            self.setting_button.configure(text="⚙")

    # Keyboard Listener
    @staticmethod
    def get_keyname(key: Key):
        try:
            name = key.char.lower()
        except AttributeError:
            try:
                name = key.name.lower()
            except AttributeError:
                name = "null"
        return name
    
    def on_key_press(self, key: Key):
        name = self.get_keyname(key)

        if self.keyboard_callback:
            self.keyboard_callback(key)
            return

        if name == configs.toggle_key.lower() and configs.toggle_key_enabled:
            self.toggle_auto_clicker()
    
    # Mouse Listener
    def on_mouse_press(self,x, y, button, pressed):
        if self.mouse_callback:
            self.mouse_callback(x, y, button, pressed)
            return
        
        if pressed and not self.window_active:
            now = time.time()
            self.click_times.append(now)

    # Window Closing
    def on_closing(self):
            self.destroy()
    
    """ Function to Display in Task Bar"""
    def show_in_taskbar(self):
        # Obtain the internal window handle (HWND) from Tkinter
        hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
        
        # Windows API Constants
        GWL_EXSTYLE = -20
        WS_EX_APPWINDOW = 0x00040000
        WS_EX_TOOLWINDOW = 0x00000080

        # Fetch current extended window styles
        style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        
        # Append APPWINDOW (forces taskbar icon) and remove TOOLWINDOW (which hides it)
        style = (style | WS_EX_APPWINDOW) & ~WS_EX_TOOLWINDOW
        
        # Apply the new styles back to the window
        ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
        
        # Force Windows to refresh the window styling
        ctypes.windll.user32.ShowWindow(hwnd, 5) # 5 = SW_SHOW
   
if __name__ == "__main__":
    app = App()
    app.mainloop()