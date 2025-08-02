import re
from huggingface_hub import HfApi
from whisper_languages import WHISPER_LANGUAGES

def get_supported_languages(source_lang="en"):
    """
    Fetches a list of supported target languages for a given source language
    from the Helsinki-NLP models on the Hugging Face Hub.
    """
    api = HfApi()
    models = api.list_models(filter="translation", author="Helsinki-NLP")
    
    supported_languages = {}
    # Create a reverse mapping from language code to full name
    code_to_name = {v: k for k, v in WHISPER_LANGUAGES.items()}

    # Regex to find models like 'opus-mt-en-fr'
    pattern = re.compile(rf"Helsinki-NLP/opus-mt-{source_lang}-([a-zA-Z_]+)")

    for model in models:
        match = pattern.match(model.modelId)
        if match:
            target_lang_code = match.group(1)
            # Use the full name if available, otherwise capitalize the code
            lang_name = code_to_name.get(target_lang_code, target_lang_code.capitalize())
            supported_languages[lang_name] = target_lang_code
            
    return supported_languages

if __name__ == '__main__':
    # Example usage:
    languages = get_supported_languages()
    print("Supported languages for translation from English:")
    for name, code in languages.items():
        print(f"- {name} ({code})")