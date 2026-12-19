# English Piper Reader

A lightweight, dark-themed desktop GUI application for offline English text-to-speech (TTS) playback with real-time sentence highlighting. Built with Python, `tkinter`, and the neural TTS engine **Piper**.

## Features
* **Offline Neural TTS:** Uses the high-quality `en_US-lessac-high` Piper voice model.
* **Sentence-by-Sentence Highlighting:** Automatically tracks and highlights the currently spoken sentence.
* **Playback Controls:** Includes *Previous Sentence* (`⏮ Назад`), *Play* (`▶ Читать`), *Clear* (`Очистить`), and *Loop* (`Повтор`) toggle.
* **Adjustable Speech Speed:** Real-time speed slider from `10%` to `100%`.
* **Dark Mode UI:** Easy-on-the-eyes dark interface designed for comfortable reading.

---

## Installation

### 1. Install System Dependencies and Piper Engine
Update your package list, install Python virtual environment tools, `tkinter`, and audio utilities, then install `piper-tts` inside a virtual environment:

```bash
sudo apt update && sudo apt install -y python3-venv python3-pip python3-tk wl-clipboard alsa-utils
python3 -m venv ~/tts-env
~/tts-env/bin/pip install piper-tts
```

### 2. Download the Voice Model
Download the English voice model (`en_US-lessac-high`) to your home directory:

```bash
cd ~ && ~/tts-env/bin/python -m piper.download_voices en_US-lessac-high
```

### 3. Verify Audio Output
Test that Piper and `aplay` work properly:

```bash
echo "High quality English model is installed." | ~/tts-env/bin/piper --model ~/en_US-lessac-high.onnx --output-raw | aplay -r 22050 -f S16_LE -t raw -
```

---

## Usage

### Running from the Terminal
Clone or place `read.py` in your project directory (e.g., `~/ReadAlongEnglish/read.py`) and run:

```bash
python3 ~/ReadAlongEnglish/read.py
```

*(Note: Ensure the paths `PIPER_BIN` and `MODEL_PATH` at the top of `read.py` match your username/home directory).*

### Creating a Desktop Application Shortcut
To launch **English Piper Reader** from your system application menu:

```bash
mkdir -p ~/.local/share/applications

cat << 'EOF' > ~/.local/share/applications/piper-reader.desktop
[Desktop Entry]
Version=1.0
Type=Application
Name=English Piper Reader
Comment=Озвучка английского текста с подсветкой
Exec=python3 /home/komp/ReadAlongEnglish/read.py
Icon=audio-speakers
Terminal=false
Categories=Education;AudioVideo;
EOF

update-desktop-database ~/.local/share/applications
```

---

## Troubleshooting

### No Sound on Bluetooth Headphones
Because the app plays raw audio via `aplay`, systems using PipeWire may need the ALSA compatibility layer to route sound to Bluetooth devices:

```bash
sudo apt update
sudo apt install -y pipewire-alsa
```
