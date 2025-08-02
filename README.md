# Deep-Translate-Engine

A real-time subtitle generation and translation engine that provides live subtitles with multi-language translation capabilities.

## 🌟 Features

- **Real-time Speech Recognition**: Convert live audio to text subtitles
- **Multi-language Translation**: Translate subtitles to multiple target languages
- **Live Processing**: Real-time subtitle generation and translation
- **Multiple Translation Providers**: Support for various translation APIs
- **Customizable Output**: Configurable subtitle formatting and display options
- **Cross-platform Compatibility**: Works on Windows, macOS, and Linux

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- Microphone access for live audio input
- Internet connection for translation services

### Installation

1. Clone the repository:
```bash
git clone https://github.com/thetruesammyjay/Deep-Translate-Engine.git
cd Deep-Translate-Engine
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up API keys for translation services (see Configuration section)

### Basic Usage

```python
from deep_translate_engine import TranslateEngine

# Initialize the engine
engine = TranslateEngine(
    source_language='en',
    target_language='es',
    translation_provider='google'
)

# Start live translation
engine.start_live_translation()
```

## 📋 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Translation API Keys
GOOGLE_TRANSLATE_API_KEY=your_google_api_key
DEEPL_API_KEY=your_deepl_api_key
AZURE_TRANSLATOR_KEY=your_azure_key
AZURE_TRANSLATOR_REGION=your_region

# Audio Settings
AUDIO_SAMPLE_RATE=16000
AUDIO_CHUNK_SIZE=1024

# Translation Settings
DEFAULT_SOURCE_LANG=auto
DEFAULT_TARGET_LANG=en
TRANSLATION_PROVIDER=google
```

### Supported Translation Providers

- **Google Translate**: High accuracy, supports 100+ languages
- **DeepL**: Premium quality for European languages
- **Azure Translator**: Enterprise-grade with custom models
- **LibreTranslate**: Open-source, self-hosted option

### Supported Languages

The engine supports translation between 100+ languages including:
- English (en)
- Spanish (es)
- French (fr)
- German (de)
- Chinese (zh)
- Japanese (ja)
- Korean (ko)
- Arabic (ar)
- Russian (ru)
- Portuguese (pt)
- Italian (it)
- Dutch (nl)
- And many more...

## 🛠️ Advanced Configuration

### Custom Audio Input

```python
from deep_translate_engine import TranslateEngine, AudioConfig

# Configure custom audio settings
audio_config = AudioConfig(
    sample_rate=44100,
    channels=2,
    chunk_size=2048,
    device_index=1  # Specific microphone
)

engine = TranslateEngine(audio_config=audio_config)
```

### Subtitle Formatting

```python
from deep_translate_engine import SubtitleConfig

subtitle_config = SubtitleConfig(
    max_line_length=80,
    max_lines=2,
    font_size=16,
    font_color='white',
    background_color='black',
    position='bottom'
)

engine = TranslateEngine(subtitle_config=subtitle_config)
```

### Batch Processing

```python
# Process audio file
engine.translate_audio_file(
    input_path='speech.wav',
    output_path='subtitles.srt',
    source_lang='en',
    target_lang='es'
)

# Process video file
engine.translate_video_subtitles(
    video_path='video.mp4',
    output_format='srt',
    target_languages=['es', 'fr', 'de']
)
```

## 📊 Performance Optimization

### GPU Acceleration

For faster speech recognition on supported hardware:

```python
engine = TranslateEngine(
    use_gpu=True,
    gpu_device=0  # CUDA device index
)
```

### Caching

Enable translation caching to improve performance:

```python
engine = TranslateEngine(
    enable_cache=True,
    cache_size=1000,
    cache_ttl=3600  # 1 hour
)
```

## 🎯 Use Cases

- **Live Streaming**: Real-time subtitle translation for streams
- **Video Conferencing**: Multi-language meeting subtitles
- **Educational Content**: Language learning and accessibility
- **Broadcasting**: International content localization
- **Accessibility**: Hearing-impaired assistance with translation

## 📁 Project Structure

```
Deep-Translate-Engine/
├── src/
│   ├── audio/
│   │   ├── recorder.py
│   │   ├── processor.py
│   │   └── utils.py
│   ├── translation/
│   │   ├── providers/
│   │   │   ├── google.py
│   │   │   ├── deepl.py
│   │   │   ├── azure.py
│   │   │   └── libre.py
│   │   ├── translator.py
│   │   └── language_detector.py
│   ├── speech/
│   │   ├── recognizer.py
│   │   ├── models.py
│   │   └── preprocessing.py
│   ├── subtitles/
│   │   ├── generator.py
│   │   ├── formatter.py
│   │   └── renderer.py
│   └── core/
│       ├── engine.py
│       ├── config.py
│       └── utils.py
├── tests/
├── examples/
├── docs/
├── requirements.txt
├── setup.py
├── .env.example
└── README.md
```

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
python -m pytest tests/

# Run specific test categories
python -m pytest tests/test_translation.py
python -m pytest tests/test_audio.py
python -m pytest tests/test_speech_recognition.py

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=html
```

## 📖 API Reference

### TranslateEngine Class

#### Constructor
```python
TranslateEngine(
    source_language='auto',
    target_language='en',
    translation_provider='google',
    audio_config=None,
    subtitle_config=None
)
```

#### Methods

- `start_live_translation()`: Begin real-time translation
- `stop_translation()`: Stop the translation process
- `translate_text(text, target_lang)`: Translate a text string
- `translate_audio_file(file_path, output_path)`: Process audio file
- `set_translation_provider(provider)`: Change translation service
- `get_supported_languages()`: List available languages

## 🔧 Troubleshooting

### Common Issues

**Audio Input Problems**
```bash
# List available audio devices
python -c "from deep_translate_engine.audio import list_devices; list_devices()"
```

**Translation API Issues**
- Verify API keys are correctly set
- Check API quotas and limits
- Ensure internet connectivity

**Performance Issues**
- Reduce audio chunk size for lower latency
- Enable GPU acceleration if available
- Use caching for repeated translations

### Debug Mode

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

engine = TranslateEngine(debug=True)
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Development Setup

1. Fork the repository
2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install development dependencies:
```bash
pip install -r requirements-dev.txt
```

4. Run pre-commit hooks:
```bash
pre-commit install
```

### Submitting Changes

1. Create a feature branch
2. Make your changes
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Speech recognition powered by various open-source libraries
- Translation services integration with multiple providers
- Community contributors and testers

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/thetruesammyjay/Deep-Translate-Engine/issues)
- **Discussions**: [GitHub Discussions](https://github.com/thetruesammyjay/Deep-Translate-Engine/discussions)
- **Email**: [Contact the maintainer](mailto:sammyjayisthename@gmail.com)

## 🗺️ Roadmap

- [ ] WebRTC integration for browser-based usage
- [ ] Mobile app development (iOS/Android)
- [ ] Custom neural translation models
- [ ] Real-time voice cloning and dubbing
- [ ] Integration with popular streaming platforms
- [ ] Offline translation capabilities

---

**Made with ❤️ by [sammyjayisthename](https://github.com/thetruesammyjay)**