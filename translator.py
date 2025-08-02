from faster_whisper import WhisperModel
import numpy as np
import torch
from PyQt6.QtCore import QObject, QThread, pyqtSignal
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM

class Translator(QObject):
    translation_ready = pyqtSignal(str)
    model_loading_started = pyqtSignal(str)
    model_loading_finished = pyqtSignal()

    def __init__(self, model_size, latency_mode, source_language, target_language):
        super().__init__()
        self.model_size = model_size
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        # Set compute type based on device for optimal performance
        if self.device == "cuda":
            self.compute_type = "int8_float16"
        else:
            self.compute_type = "int8"
        print(f"Using device: {self.device} with compute_type: {self.compute_type}")
        
        self.set_latency_mode(latency_mode)

        self.whisper_model = None
        self.translation_pipeline = None
        self.source_language = source_language
        self.target_language = target_language
        self._is_running = False
        self.audio_queue = []
        self.thread = None

    def start(self):
        self._is_running = True
        self.thread = QThread()
        self.moveToThread(self.thread)
        self.thread.started.connect(self._load_models_and_process)
        self.thread.start()

    def stop(self):
        self._is_running = False
        if self.thread.isRunning():
            self.thread.quit()
            self.thread.wait()


    def set_latency_mode(self, mode):
        self.latency_mode = mode
        if self.latency_mode == "Realtime":
            self.batch_size = 1
        elif self.latency_mode == "Balanced":
            self.batch_size = 5
        elif self.latency_mode == "Accurate":
            self.batch_size = 10
        print(f"Latency mode set to: {self.latency_mode}, batch size: {self.batch_size}")

    def set_source_language(self, lang_code):
        self.source_language = lang_code
        print(f"Source language set to: {self.source_language}")
        # When the source language changes, we must also update the pipeline
        if self.whisper_model:
            self._update_translation_pipeline(self.source_language, self.target_language)

    def set_target_language(self, lang_code):
        self.target_language = lang_code
        print(f"Target language set to: {self.target_language}")
        if self.whisper_model:  # only update if model is loaded
            self._update_translation_pipeline(self.source_language, self.target_language)

    def add_audio_chunk(self, audio_chunk):
        self.audio_queue.append(audio_chunk)

    def _load_models_and_process(self):
        try:
            self.model_loading_started.emit(f"Loading Whisper model: {self.model_size}...")
            # Use the specified compute_type
            self.whisper_model = WhisperModel(self.model_size, device=self.device, compute_type=self.compute_type)
            self._update_translation_pipeline(self.source_language, self.target_language)
            self.model_loading_finished.emit()
            self._process_queue()
        except Exception as e:
            print(f"Error loading models: {e}")
            self.model_loading_finished.emit() # Ensure we always signal completion

    def _update_translation_pipeline(self, source_lang, target_lang):
        if source_lang == target_lang:
            self.translation_pipeline = None
            print("Source and target language are the same. Disabling translation.")
            return

        try:
            model_name = f"Helsinki-NLP/opus-mt-{source_lang}-{target_lang}"
            self.model_loading_started.emit(f"Loading translation model: {model_name}...")
            
            # Explicitly load tokenizer and model
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
            model.to(self.device) # Move model to the correct device before creating pipeline

            self.translation_pipeline = pipeline(
                "translation",
                model=model,
                tokenizer=tokenizer
            )
            self.model_loading_finished.emit()
        except Exception as e:
            print(f"Could not load model for {source_lang} to {target_lang}. Error: {e}")
            self.translation_pipeline = None
            self.model_loading_finished.emit() # Ensure we always signal completion

    def _process_queue(self):
        while self._is_running:
            if len(self.audio_queue) >= self.batch_size:
                
                # 1. Get a batch of audio chunks
                audio_batch = [self.audio_queue.pop(0) for _ in range(self.batch_size)]

                # 2. Transcribe each chunk and collect the texts
                transcribed_texts = []
                for audio_chunk in audio_batch:
                    segments, info = self.whisper_model.transcribe(audio_chunk, beam_size=5, language=self.source_language)
                    transcribed_text = " ".join(segment.text for segment in segments).strip()
                    if transcribed_text:
                        transcribed_texts.append(transcribed_text)

                # 3. Translate the batch of texts if necessary
                if transcribed_texts:
                    if self.translation_pipeline:
                        try:
                            # The pipeline can handle a list of strings for batch translation
                            translated_batch = self.translation_pipeline(transcribed_texts)
                            for translation in translated_batch:
                                translated_text = translation['translation_text']
                                # Filter out common hallucinations from silence
                                if "thank you" not in translated_text.lower() and "watching" not in translated_text.lower():
                                    self.translation_ready.emit(translated_text)
                        except Exception as e:
                            print(f"Error during batch translation: {e}")
                    else: # If no pipeline, just show the transcriptions
                        for text in transcribed_texts:
                            self.translation_ready.emit(text)

            QThread.msleep(100)