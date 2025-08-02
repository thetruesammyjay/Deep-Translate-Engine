import pyaudiowpatch as pyaw
import numpy as np
from PyQt6.QtCore import QObject, QThread, pyqtSignal

# Constants
SAMPLE_RATE = 16000  # Whisper works best with 16kHz
BUFFER_SECONDS = 1   # Process audio in 1-second chunks

class AudioRecorder(QObject):
    data_ready = pyqtSignal(np.ndarray, int)
    
    def __init__(self):
        super().__init__()
        self._is_running = False

    def start(self):
        self._is_running = True
        self.thread = QThread()
        self.moveToThread(self.thread)
        self.thread.started.connect(self._record)
        self.thread.start()

    def stop(self):
        self._is_running = False
        if self.thread.isRunning():
            self.thread.quit()
            self.thread.wait()

    def _record(self):
        with pyaw.PyAudio() as p:
            # Find the default WASAPI output device
            try:
                wasapi_info = p.get_host_api_info_by_type(pyaw.paWASAPI)
                default_device_index = wasapi_info["defaultOutputDevice"]
                default_device_info = p.get_device_info_by_index(default_device_index)
            except OSError:
                print("WASAPI not found. Make sure you are on Windows.")
                return

            # Find the loopback device for the default output device
            loopback_device = None
            for device in p.get_device_info_generator():
                if device["hostApi"] == wasapi_info["index"] and device["isLoopbackDevice"]:
                    if default_device_info["name"] in device["name"]:
                        loopback_device = device
                        break
            
            if not loopback_device:
                print("Default loopback device not found.")
                return

            # Open stream
            stream = p.open(format=pyaw.paInt16,
                            channels=loopback_device["maxInputChannels"],
                            rate=int(loopback_device["defaultSampleRate"]),
                            input=True,
                            input_device_index=loopback_device["index"],
                            frames_per_buffer=int(loopback_device["defaultSampleRate"] * BUFFER_SECONDS))

            print("Recording...")
            while self._is_running:
                try:
                    data = stream.read(int(loopback_device["defaultSampleRate"] * BUFFER_SECONDS), exception_on_overflow=False)
                    audio_array = np.frombuffer(data, dtype=np.int16)
                    # Convert to float32 and normalize
                    audio_float = audio_array.astype(np.float32) / 32768.0
                    
                    # Simple VAD: Check audio energy before emitting
                    rms = np.sqrt(np.mean(audio_float**2))
                    if rms > 0.01:  # Increased threshold to be stricter
                        self.data_ready.emit(audio_float, int(loopback_device["defaultSampleRate"]))
                except IOError as e:
                    if e.errno == pyaw.paInputOverflowed:
                        print("Input overflowed. Skipping.")
                        continue
                    else:
                        raise
            
            stream.stop_stream()
            stream.close()
            print("Recording stopped.")