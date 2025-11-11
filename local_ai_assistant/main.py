from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from audio_utils import listen_for_wake_word, listen_and_transcribe, speak
from agent import Agent
import torch

def load_model():
    """
    Loads the google/gemma-2-2b-it model with 4-bit quantization.
    This is a state-of-the-art, small, and powerful model.
    """
    model_id = "google/gemma-2-2b-it"

    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
    )

    print(f"Loading the correct model ({model_id}) and tokenizer...")
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        trust_remote_code=True,
        quantization_config=quantization_config,
        device_map="auto",
    )
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    print("Model and tokenizer loaded successfully.")

    return model, tokenizer

if __name__ == "__main__":
    model, tokenizer = load_model()

    jarvis = Agent(model, tokenizer)

    speak("AI Assistant is ready.")

    while True:
        if listen_for_wake_word():
            command = listen_and_transcribe()

            if command:
                if "exit program" in command.lower():
                    speak("Exiting program.")
                    break

                response = jarvis.run(command)
                speak(response)
