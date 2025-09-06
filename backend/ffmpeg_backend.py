"""
FFmpeg Backend - Backend untuk handling media dengan FFmpeg
"""

import subprocess
import json
import os
import threading
from pathlib import Path
from PyQt5.QtCore import QObject, pyqtSignal, QThread, QTimer
from PyQt5.QtGui import QPixmap, QImage
import tempfile

class FFmpegProbe(QObject):
    """Class untuk probe informasi media dengan ffprobe"""
    
    # Signals
    probe_finished = pyqtSignal(dict)  # Media info
    probe_error = pyqtSignal(str)  # Error message
    
    def __init__(self):
        super().__init__()
        self.ffprobe_path = self.find_ffprobe()
        
    def find_ffprobe(self):
        """Cari ffprobe executable"""
        # Coba beberapa lokasi umum
        possible_paths = [
            "ffprobe",  # System PATH
            "ffprobe.exe",  # Windows
            "/usr/bin/ffprobe",  # Linux
            "/usr/local/bin/ffprobe",  # macOS Homebrew
            "./ffmpeg/bin/ffprobe.exe",  # Local directory
        ]
        
        for path in possible_paths:
            try:
                result = subprocess.run([path, "-version"], 
                                      capture_output=True, 
                                      text=True, 
                                      timeout=5)
                if result.returncode == 0:
                    return path
            except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
                continue
                
        return None
        
    def probe_file(self, file_path):
        """Probe file untuk mendapatkan informasi media"""
        if not self.ffprobe_path:
            self.probe_error.emit("FFprobe not found. Please install FFmpeg.")
            return
            
        if not os.path.exists(file_path):
            self.probe_error.emit(f"File not found: {file_path}")
            return
            
        try:
            # Gunakan ffprobe untuk mendapatkan info dalam format JSON
            cmd = [
                self.ffprobe_path,
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                file_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                try:
                    info = json.loads(result.stdout)
                    parsed_info = self.parse_media_info(info)
                    self.probe_finished.emit(parsed_info)
                except json.JSONDecodeError as e:
                    self.probe_error.emit(f"Failed to parse probe output: {e}")
            else:
                self.probe_error.emit(f"FFprobe error: {result.stderr}")
                
        except subprocess.TimeoutExpired:
            self.probe_error.emit("Probe timeout - file may be corrupted")
        except Exception as e:
            self.probe_error.emit(f"Probe failed: {str(e)}")
            
    def parse_media_info(self, probe_data):
        """Parse hasil probe menjadi format yang berguna"""
        info = {
            "file_path": "",
            "duration": 0.0,
            "size": 0,
            "bitrate": 0,
            "video_streams": [],
            "audio_streams": [],
            "has_video": False,
            "has_audio": False
        }
        
        # Format info
        format_info = probe_data.get("format", {})
        info["duration"] = float(format_info.get("duration", 0))
        info["size"] = int(format_info.get("size", 0))
        info["bitrate"] = int(format_info.get("bit_rate", 0))
        info["file_path"] = format_info.get("filename", "")
        
        # Stream info
        streams = probe_data.get("streams", [])
        
        for stream in streams:
            codec_type = stream.get("codec_type", "")
            
            if codec_type == "video":
                video_info = {
                    "index": stream.get("index", 0),
                    "codec": stream.get("codec_name", ""),
                    "width": stream.get("width", 0),
                    "height": stream.get("height", 0),
                    "frame_rate": self.parse_frame_rate(stream.get("r_frame_rate", "0/1")),
                    "pixel_format": stream.get("pix_fmt", ""),
                    "bitrate": int(stream.get("bit_rate", 0)) if stream.get("bit_rate") else 0
                }
                info["video_streams"].append(video_info)
                info["has_video"] = True
                
            elif codec_type == "audio":
                audio_info = {
                    "index": stream.get("index", 0),
                    "codec": stream.get("codec_name", ""),
                    "sample_rate": int(stream.get("sample_rate", 0)),
                    "channels": stream.get("channels", 0),
                    "channel_layout": stream.get("channel_layout", ""),
                    "bitrate": int(stream.get("bit_rate", 0)) if stream.get("bit_rate") else 0
                }
                info["audio_streams"].append(audio_info)
                info["has_audio"] = True
                
        return info
        
    def parse_frame_rate(self, rate_str):
        """Parse frame rate dari string fraction"""
        try:
            if "/" in rate_str:
                num, den = rate_str.split("/")
                return float(num) / float(den) if float(den) != 0 else 0.0
            else:
                return float(rate_str)
        except (ValueError, ZeroDivisionError):
            return 0.0

class FFmpegPlayer(QObject):
    """Class untuk playback media dengan FFmpeg"""
    
    # Signals
    frame_ready = pyqtSignal(QImage)  # New frame available
    position_changed = pyqtSignal(float)  # Current position
    playback_finished = pyqtSignal()  # Playback ended
    error_occurred = pyqtSignal(str)  # Error message
    
    def __init__(self):
        super().__init__()
        self.ffmpeg_path = self.find_ffmpeg()
        self.ffplay_path = self.find_ffplay()
        
        self.current_file = None
        self.is_playing = False
        self.current_position = 0.0
        self.duration = 0.0
        self.process = None
        
    def find_ffmpeg(self):
        """Cari ffmpeg executable"""
        possible_paths = [
            "ffmpeg",
            "ffmpeg.exe",
            "/usr/bin/ffmpeg",
            "/usr/local/bin/ffmpeg",
            "./ffmpeg/bin/ffmpeg.exe",
        ]
        
        for path in possible_paths:
            try:
                result = subprocess.run([path, "-version"], 
                                      capture_output=True, 
                                      text=True, 
                                      timeout=5)
                if result.returncode == 0:
                    return path
            except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
                continue
                
        return None
        
    def find_ffplay(self):
        """Cari ffplay executable"""
        possible_paths = [
            "ffplay",
            "ffplay.exe",
            "/usr/bin/ffplay",
            "/usr/local/bin/ffplay",
            "./ffmpeg/bin/ffplay.exe",
        ]
        
        for path in possible_paths:
            try:
                result = subprocess.run([path, "-version"], 
                                      capture_output=True, 
                                      text=True, 
                                      timeout=5)
                if result.returncode == 0:
                    return path
            except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
                continue
                
        return None
        
    def load_file(self, file_path):
        """Load file untuk playback"""
        if not os.path.exists(file_path):
            self.error_occurred.emit(f"File not found: {file_path}")
            return False
            
        self.current_file = file_path
        self.current_position = 0.0
        
        return True
        
    def play(self):
        """Mulai playback"""
        if not self.current_file or not self.ffmpeg_path:
            return False
            
        self.is_playing = True
        # TODO: Implement actual FFmpeg playback
        # Untuk sekarang, simulasi saja
        
        return True
        
    def pause(self):
        """Pause playback"""
        self.is_playing = False
        # TODO: Implement pause
        
    def stop(self):
        """Stop playback"""
        self.is_playing = False
        self.current_position = 0.0
        
        if self.process:
            self.process.terminate()
            self.process = None
            
    def seek(self, position):
        """Seek ke posisi tertentu"""
        self.current_position = position
        # TODO: Implement seek
        
    def extract_frame(self, file_path, timestamp=0.0, output_path=None):
        """Extract frame pada timestamp tertentu"""
        if not self.ffmpeg_path:
            return None
            
        if output_path is None:
            output_path = os.path.join(tempfile.gettempdir(), "frame_temp.png")
            
        try:
            cmd = [
                self.ffmpeg_path,
                "-ss", str(timestamp),
                "-i", file_path,
                "-vframes", "1",
                "-y",  # Overwrite output
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and os.path.exists(output_path):
                # Load sebagai QImage
                image = QImage(output_path)
                if not image.isNull():
                    return image
                    
        except subprocess.TimeoutExpired:
            self.error_occurred.emit("Frame extraction timeout")
        except Exception as e:
            self.error_occurred.emit(f"Frame extraction failed: {str(e)}")
            
        return None

class MediaManager(QObject):
    """Manager untuk mengelola semua operasi media"""
    
    # Signals
    media_info_ready = pyqtSignal(str, dict)  # file_path, info
    frame_extracted = pyqtSignal(str, QImage)  # file_path, frame
    error_occurred = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.probe = FFmpegProbe()
        self.player = FFmpegPlayer()
        
        # Setup connections
        self.probe.probe_finished.connect(self.on_probe_finished)
        self.probe.probe_error.connect(self.error_occurred)
        self.player.error_occurred.connect(self.error_occurred)
        
        # Cache untuk info media
        self.media_cache = {}
        
    def probe_media(self, file_path):
        """Probe media file untuk info"""
        if file_path in self.media_cache:
            # Return cached info
            self.media_info_ready.emit(file_path, self.media_cache[file_path])
        else:
            # Probe file
            self.current_probe_file = file_path
            self.probe.probe_file(file_path)
            
    def on_probe_finished(self, info):
        """Handle probe finished"""
        file_path = getattr(self, 'current_probe_file', '')
        if file_path:
            self.media_cache[file_path] = info
            self.media_info_ready.emit(file_path, info)
            
    def extract_thumbnail(self, file_path, timestamp=0.0):
        """Extract thumbnail dari video"""
        def extract_async():
            frame = self.player.extract_frame(file_path, timestamp)
            if frame:
                self.frame_extracted.emit(file_path, frame)
                
        # Run in thread
        thread = threading.Thread(target=extract_async)
        thread.daemon = True
        thread.start()
        
    def get_cached_info(self, file_path):
        """Dapatkan cached info untuk file"""
        return self.media_cache.get(file_path, None)
        
    def clear_cache(self):
        """Clear media cache"""
        self.media_cache.clear()
