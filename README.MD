<img src=images/window_logo.png width=400 height=500>

# Lazy Finger Autoclicker 1.0.0

A minimalist and simple Autoclicker for your computer.

![](screenshots/20261031_150050_image.png)

![](screenshots/20261031_150257_image.png)

### Background

I remember using an autoclicker called [Rapid Autoclicker](https://apps.apple.com/us/app/rapidclick/id419891002?mt=12) when I had a Mac desktop computer, which my autoclicker takes some inspiration from for it's UI design and functionality. I tried to find a similar autoclicker, but I could not find a lot of options I liked, so I decided to make an open source autoclicker with the idea in mind. I thought it would be cool to create a minimalist autoclicker that is similar called Lazy Finger Autoclicker. It only supports windows for now, but may expand the app to other operating systems to if it gets enough support. This is also my first official github project, any feedback is appreciated.

### Technology

* Python for code
* CustomTkinter and Tkinter for UI
* Pynput for clicking and hotkey detection
* Pillow to display images
* JSON API and dataclass to store user settings

### Features

* Minimal design
* Hotkey for turning autoclicker on and off
* Click start position setting
* Ability to change tick interval in ms and amount of clicks per tick
* Ability to set maximum clicks

# How to run from code

* Make sure to have [python installed](https://www.python.org)
* Install required modules from requirements.txt with the command `pip install -r requirements.txt` or `python -m pip install -r requirements.txt`
* In the project folder, run main script main.py with `python main.py` to start program
