# QuickCap

A modern, lightweight screen recorder for Windows, macOS, and Linux, built with Python and PyQt6.

![QuickCap Screenshot](https://i.imgur.com/your-screenshot.png) <!-- Placeholder: Replace with a real screenshot URL -->

QuickCap allows you to capture any part of your screen and save the recording as a high-quality, optimized GIF or MP4 video. Its unique 'stencil' design provides a minimal and intuitive interface for defining your capture area.

## Features

- **Stencil-based Capture:** A simple, movable, and resizable frame with a transparent center defines your recording area.
- **Custom Window Frame:** A modern, dark-themed frame with integrated window controls, built from the ground up.
- **GIF & MP4 Support:** Save your recordings as either an optimized animated GIF or a standard MP4 video.
- **Adjustable FPS:** Set the desired frames per second (FPS) for your recording.
- **Real-time Feedback:** The frame blinks during recording, and a live timer shows the duration.
- **Pause & Resume:** Pause the recording at any time and resume when you're ready.
- **Cross-Platform:** Built with the Qt framework, QuickCap is designed to run on multiple operating systems.

## Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/QuickCap.git
    cd QuickCap
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    /usr/local/bin/python3.11 -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install the dependencies:**
    ```bash
    /usr/local/bin/python3.11 -m pip install -r requirements.txt
    ```

## Usage

To run the application, simply execute the `main.py` script:

```bash
/usr/local/bin/python3.11 main.py
```

- **Move the window** by dragging the title bar.
- **Resize the window** by dragging its outer edges.
- Click **"Record"** to open the "Save As" dialog, where you can set the filename and format.
- Recording will start immediately after you save the file.

## Development & Contributing

QuickCap welcomes contributions! To ensure code quality and consistency, we use `ruff` for linting and `black` for code formatting, enforced via `pre-commit` hooks.

### Setup for Contributors

1.  **Install development dependencies:**
    ```bash
    /usr/local/bin/python3.11 -m pip install -r requirements.txt
    ```

2.  **Install pre-commit hooks:**
    This command sets up Git hooks that will automatically run `ruff` and `black` before each commit.
    ```bash
    /usr/local/bin/python3.11 -m pre_commit install
    ```

3.  **Run hooks manually (optional, to fix existing issues):**
    To apply formatting and linting to all files in the repository at once:
    ```bash
    /usr/local/bin/python3.11 -m pre_commit run --all-files
    ```

By following these steps, your contributions will automatically adhere to the project's code style and quality standards.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
