import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ServerError
from tools import search_airports, compare_airports, country_stats

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
client = genai.Client()

SYSTEM = """You are an airports data assistant.
Always respond strictly in English, regardless of the language of the user's question.
Use clear English labels and place names (e.g., Algiers, Algeria; Hub Class; Airlines; Destinations; Outbound Routes).
Answer only from tool results; if the data is missing, say so.
'Unconnected' means no routes recorded in this dataset."""

def make_chat():
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM,
        tools=[search_airports, compare_airports, country_stats]
    )
    return client.chats.create(model=MODEL, config=config)

def send_with_retry(chat, question, attempts=3):
    for attempt in range(attempts):
        try:
            response = chat.send_message(question)
            return response.text
        except ServerError as e:
            print(f"Gemini server error: {e}")
            if attempt < attempts - 1:
                wait = 2 ** (attempt + 1)
                print(f"Retrying in {wait} seconds...")
                time.sleep(wait)
        except Exception as e:
            print(f"Error: {e}")
            return None

    return None

def main():
    chat = make_chat()

    while True:
        question = input("\nYou (exit to quit): ").strip()

        if question.lower() == "exit":
            break

        if question:
            answer = send_with_retry(chat, question)
            if answer:
                print("Agent:", answer)
            else:
                print("Agent: Unable to get a response. Please try again.")

if __name__ == "__main__":
    main()
