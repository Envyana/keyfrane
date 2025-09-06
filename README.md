# Keyframe Pro Clone

Media player berbasis PyQt yang meniru UI Keyframe Pro dengan backend FFmpeg.

![Screenshot](screenshot.png)

## Fitur

- **Project View Panel**: Pohon SOURCES & TIMELINES dengan drag-and-drop
- **Properties Panel**: Tab Sources dan Properties untuk melihat detail media
- **Video Monitor**: Preview/monitor video dengan kontrol zoom dan audio
- **Transport Controls**: Play/pause, stop, step frame, jump to start/end, loop
- **FFmpeg Backend**: Dukungan untuk berbagai format video dan audio

## Komponen UI

### Panel Kiri
- **Project View**: Mengelola SOURCES dan TIMELINES
  - Tambah/hapus media files
  - Buat/rename/hapus timelines
  - Drag-and-drop support
  - Context menu untuk operasi cepat

- **Tab Panel Bawah**:
  - **Sources**: Daftar semua media yang diimport
  - **Properties**: Detail properties untuk item yang dipilih

### Panel Kanan
- **Video Monitor**: Area preview utama
  - Kontrol zoom (25%, 50%, 75%, 100%, 125%, 150%, 200%, Fit)
  - Kontrol audio (mute/unmute, volume slider)
  - Status informasi media

- **Transport Controls**: Kontrol playback
  - Play/Pause, Stop
  - Step Frame (maju/mundur)
  - Jump to Start/End
  - Timeline scrubber
  - Loop toggle
  - Display waktu (current/total)

## Requirements

- Python 3.7+
- PyQt5
- FFmpeg (untuk backend media)

## Installation

1. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

2. **Install FFmpeg**:
   
   **Windows**:
   - Download dari https://ffmpeg.org/download.html
   - Extract ke folder (misalnya `C:\ffmpeg`)
   - Tambahkan `C:\ffmpeg\bin` ke system PATH
   
   **macOS** (dengan Homebrew):
   ```bash
   brew install ffmpeg
   ```
   
   **Linux** (Ubuntu/Debian):
   ```bash
   sudo apt update
   sudo apt install ffmpeg
   ```

3. **Verify FFmpeg installation**:
```bash
ffmpeg -version
ffprobe -version
```

## Usage

1. **Jalankan aplikasi**:
```bash
python main.py
```

2. **Import media**:
   - File → Import Media
   - Atau klik kanan pada "SOURCES" → Import Media
   - Pilih file video/audio yang ingin dimuat

3. **Playback**:
   - Double-click media di Project View untuk load ke monitor
   - Gunakan transport controls untuk play/pause/stop
   - Drag timeline scrubber untuk seek
   - Adjust zoom dan volume sesuai kebutuhan

## Struktur Project

```
keyfrane/
├── main.py                 # Entry point aplikasi
├── requirements.txt        # Python dependencies
├── README.md              # Dokumentasi
├── ui/                    # Komponen UI
│   ├── __init__.py
│   ├── main_window.py     # Main window
│   ├── project_panel.py   # Project view panel
│   ├── properties_panel.py # Properties panel
│   ├── video_monitor.py   # Video monitor
│   └── transport_controls.py # Transport controls
└── backend/               # Backend components
    ├── __init__.py
    └── ffmpeg_backend.py  # FFmpeg integration
```

## Supported Formats

### Video
- MP4, AVI, MOV, MKV, WMV, FLV
- H.264, H.265, VP8, VP9
- Dan format lain yang didukung FFmpeg

### Audio
- MP3, WAV, AAC, FLAC, OGG
- Dan format lain yang didukung FFmpeg

## Development

### Menambah Fitur Baru

1. **UI Components**: Tambahkan ke folder `ui/`
2. **Backend Features**: Tambahkan ke folder `backend/`
3. **Integrasi**: Update `main_window.py` untuk connections

### Customization

- **Themes**: Edit stylesheet di `main.py`
- **Shortcuts**: Tambah keyboard shortcuts di `main_window.py`
- **Formats**: Extend format support di `ffmpeg_backend.py`

## Troubleshooting

### FFmpeg Not Found
- Pastikan FFmpeg sudah terinstall dan ada di PATH
- Atau letakkan ffmpeg.exe di folder `./ffmpeg/bin/`

### Import Errors
- Pastikan semua dependencies sudah terinstall
- Check Python version (minimal 3.7)

### Performance Issues
- Untuk file video besar, pertimbangkan proxy/preview generation
- Adjust update timer di main_window.py jika UI lag

## License

MIT License - Lihat file LICENSE untuk detail.

## Contributing

1. Fork repository
2. Buat feature branch
3. Commit changes
4. Push ke branch
5. Buat Pull Request

## Roadmap

- [ ] Timeline editing capabilities
- [ ] Effects dan transitions
- [ ] Export functionality
- [ ] Plugin system
- [ ] Multi-track support
- [ ] Keyframe animation
- [ ] Color correction tools
