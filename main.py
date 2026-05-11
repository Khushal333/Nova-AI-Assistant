import time
import speech_recognition as sr
import webbrowser
import pyttsx3
import musicLibrary
import requests
from gtts import gTTS
import pygame
import os
import pyautogui
from openai import OpenAI

# 🔑 PUT YOUR NEW OPENAI API KEY HERE
client = OpenAI(api_key="PASTE_NEW_KEY_HERE")

# ---------------- SPEECH RECOGNITION SETTINGS ----------------
r = sr.Recognizer()
r.energy_threshold = 200
r.dynamic_energy_threshold = True
r.pause_threshold = 0.5
r.phrase_threshold = 0.2
r.non_speaking_duration = 0.2

newsapi = "ad70ef470df7418aba9d9f22c3fb9f5a"

# ---------------- TEXT TO SPEECH ----------------
def speak(text):
    print("Alexa:", text)
    tts = gTTS(text)
    tts.save("temp.mp3")

    pygame.mixer.init()
    pygame.mixer.music.load("temp.mp3")
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

    pygame.mixer.music.unload()
    os.remove("temp.mp3")

# ---------------- OPENAI AI ----------------
def ask_ai(question):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are Alexa, a smart PC voice assistant. Reply short and helpful."},
                {"role": "user", "content": question}
            ],
            temperature=0.7,
            max_tokens=200
        )
        return response.choices[0].message.content

    except Exception as e:
        print("OpenAI error:", e)
        return "Sorry, I cannot connect to AI right now"

# ---------------- COMMAND PROCESS ----------------
def processCommand(c):
    c = c.lower().strip()
    print("FINAL COMMAND:", c)

    # CLOSE COMMANDS
    if "close youtube" in c:
        speak("Closing YouTube")
        pyautogui.hotkey("alt", "f4")

    elif "close google" in c or "close browser" in c:
        speak("Closing browser")
        pyautogui.hotkey("alt", "f4")

    # OPEN WEBSITES
    elif "google" in c:
        speak("Opening Google")
        webbrowser.open("https://www.google.com")

    elif "youtube" in c:
        speak("Opening YouTube")
        webbrowser.open("https://www.youtube.com")

    elif "facebook" in c:
        speak("Opening Facebook")
        webbrowser.open("https://www.facebook.com")

    elif "linkedin" in c:
        speak("Opening LinkedIn")
        webbrowser.open("https://www.linkedin.com")

    # PLAY MUSIC
    elif "play" in c:
        try:
            song = c.replace("play", "").strip()
            link = musicLibrary.music[song]
            speak("Playing " + song)
            webbrowser.open(link)
        except:
            speak("Song not found in music library")

    # NEWS
    elif "news" in c:
        speak("Fetching news")
        rnews = requests.get(f"https://newsapi.org/v2/top-headlines?country=in&apiKey={newsapi}")
        data = rnews.json()
        articles = data.get("articles", [])

        for article in articles[:5]:
            speak(article["title"])

    # AI QUESTIONS
    else:
        speak("Thinking...")
        answer = ask_ai(c)
        speak(answer)

# ---------------- MAIN LOOP ----------------
assistant_active_until = 0
ACTIVE_TIME = 15
wake_words = ["alexa"]

if __name__ == "__main__":
    speak("Initializing Alexa")

while True:
    try:
        with sr.Microphone() as source:
            print("🎤 Listening...")
            r.adjust_for_ambient_noise(source, duration=0.8)
            audio = r.listen(source, timeout=3, phrase_time_limit=4)

        text = r.recognize_google(audio).lower()
        print("HEARD:", text)

        # If assistant already active
        if time.time() < assistant_active_until:
            processCommand(text)
            continue

        # Wake word detection
        if any(word in text for word in wake_words):
            speak("Yes")
            assistant_active_until = time.time() + ACTIVE_TIME

            command = text.replace("alexa", "").strip()
            if command:
                processCommand(command)

    except sr.UnknownValueError:
        continue
    except sr.WaitTimeoutError:
        continue
    except Exception as e:
        print("Error:", e)