RedBox Bot
RedBox Bot is a small Windows desktop tool for adding one red rectangle to each selected image inside a ZIP file. It is useful for marking relevant code lines in screenshots.

The tool is a manual annotator: you inspect each screenshot and draw the rectangle yourself. It does not automatically detect code or decide which lines should be highlighted.
Features
- Opens a ZIP file and lists supported images in natural filename order.
- Displays one screenshot at a time.
- Lets you draw one rectangle around the relevant content in each image.
- Drawing another rectangle on the same image replaces the previous rectangle.
- Saves annotation progress automatically in a JSON file beside the selected ZIP.
- Exports a new ZIP without changing the original ZIP.
- Lets you change the rectangle colour and border width.
- Supports Previous, Next, Clear Box, and Skip Image controls.
Project files
RedBoxBot/
├── README.md
├── README_WINDOWS.txt
├── redbox_bot.py
├── requirements.txt
└── START_REDBOX_BOT.bat
- redbox_bot.py — main Python application.
- requirements.txt — Python package requirements.
- START_REDBOX_BOT.bat — Windows launcher. It creates a local virtual environment if needed, installs Pillow, and starts the application.
- README_WINDOWS.txt — short Windows usage guide.
Requirements
- Windows
- Python 3 installed and available through the py launcher
- An internet connection the first time the launcher installs Pillow
The application uses Tkinter for its desktop interface. Tkinter is normally included with the standard Windows Python installer.
Run on Windows (recommended)
1. Download or clone this project, or extract the project files into a folder such as Downloads\RedBoxBot.
2. Keep all project files together in the same folder.
3. Double-click START_REDBOX_BOT.bat.
4. On the first launch, the batch file creates a .venv folder and installs Pillow. The application then opens.
The launcher installs the dependency automatically, so you do not need to install Pillow manually when using the recommended method.
Run from the terminal
Open PowerShell in the project folder and run:
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python redbox_bot.py
If PowerShell blocks virtual-environment activation, you can run the environment's Python directly instead:
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe redbox_bot.py
How to use
1. Start RedBox Bot.
2. Click Open Target ZIP and select the ZIP file containing your screenshots.
3. Drag the mouse over the image to draw one rectangle around all relevant code lines or content.
4. Use Previous and Next to move between screenshots. You can also use the Left and Right arrow keys. Press Enter to move to the next image.
5. To replace a rectangle, drag a new one on the same image. To remove it, click Clear Box.
6. Use Skip Image to move to the next screenshot without adding a rectangle.
7. When finished, click Export ZIP.
Progress is saved automatically as a JSON file beside the target ZIP. You can reopen the same ZIP later and continue where you left off, provided the ZIP path and file size have not changed.
Supported image formats
The application recognizes these image types inside the selected ZIP:
- PNG (.png)
- JPEG (.jpg, .jpeg)
- BMP (.bmp)
- TIFF (.tif, .tiff)
Output files
For a target archive named screenshots.zip, the application creates:
- screenshots_redbox_progress.json — saved rectangle coordinates and progress.
- screenshots_Red_Boxes.zip — exported archive containing the marked images.
The original ZIP is not modified. Images with a saved rectangle are exported with that rectangle drawn on them; images without a rectangle remain unchanged. The export also copies other ordinary files in the archive.
Customization
- Border: choose a width from 1 to 20 pixels. The default is 4.
- Colour: enter a six-digit hexadecimal colour such as #FF0000. The default is red (#ff0000).
Troubleshooting
The launcher says Python is not found

Install Python 3 for Windows and make sure the Python launcher (py) is available. Then run START_REDBOX_BOT.bat again.

Pillow installation fails

Check your internet connection, then run the launcher again. You can also install the requirements manually from the project folder:
py -m pip install -r requirements.txt
The ZIP opens but no images are displayed

Make sure the ZIP contains at least one supported image format listed above.

The progress does not reopen

Open the same ZIP from the same path. Progress is associated with the ZIP path and its file size; moving or changing the ZIP can prevent the previous progress file from being reused.
Limitations
- Only one rectangle can be saved per image.
- Rectangles must be drawn manually; there is no automatic code or text detection.
- The application is a Windows desktop tool, not a web application.
License
No license is specified in this project. Add a license file if you intend to define how others may use, modify, or distribute the code.
