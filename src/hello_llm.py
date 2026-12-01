import ollama

MODEL = "qwen3:8b"
client = ollama.Client(host="http://127.0.0.1:11434")

def ask(question: str) -> str:
    response = client.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are a helpful banking assistant. Answer in Turkish."},
            {"role": "user", "content": question},
        ],
        think=False,  # disable Qwen3 reasoning mode for faster answers
    )
    return response["message"]["content"]

if __name__ == "__main__":
    print(ask("Kredi kartı aidatı nedir?"))