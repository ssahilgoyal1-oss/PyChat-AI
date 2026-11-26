import time
from google.genai import errors
import os
from dotenv import load_dotenv
from google import genai

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found. Check your .env file.")

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Create a chat session
chat = client.chats.create(
    model="gemini-3.5-flash-lite"
)

print("=" * 45)
print("          WELCOME TO PYCHAT AI")
print("=" * 45)
print("Your personal AI assistant.")
print("\nAvailable Commands:")
print("  /help  - Show available commands")
print("  /clear - Clear conversation history")
print("  exit   - Close PyChat AI")
print("=" * 45)
print()

# Continuous conversation
while True:

    user_question = input("You: ")

    #help command
    if user_question.lower() == "/help":
        print("\nPyChat AI Commands:")
        print("/clear - Clear conversation history")
        print("/help  - Show available commands")
        print("exit   - Close the chatbot")
        continue
    # Clear conversation history
    if user_question.lower() == "/clear":
        chat = client.chats.create(
            model="gemini-3.5-flash-lite"
        )
        print("\nPyChat AI: Conversation history cleared!")
        continue

    # Stop chatbot if user types exit
    if user_question.lower() == "exit":
        print("PyChat AI: Goodbye! Have a nice day.")
        break

    # Handle empty messages
    if not user_question.strip():
        print("PyChat AI: Please enter a question.")
        continue

    # Send message to Gemini
    
    # Send message to Gemini
    for attempt in range(3):
        try:
            response = chat.send_message(user_question)
            print("\n" + "=" * 45)
            print("             PYCHAT AI")
            print("=" * 45)
            print(response.text)
            print("=" * 45)      
            break

        except errors.ServerError as e:
            if attempt < 2:
                print("Gemini is busy. Retrying in 3 seconds...")
                time.sleep(3)
            else:
                print("PyChat AI: Gemini is temporarily unavailable.")
                print("Error:", e)

        except Exception as e:
            print("PyChat AI: Something went wrong!")
            print("Error:", e)
            break

    print()

