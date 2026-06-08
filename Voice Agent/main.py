from io import BytesIO
import tempfile
from gtts import gTTS
from openai import AsyncOpenAI
from openai.helpers import LocalAudioPlayer
import speech_recognition as sr
from google import genai
from dotenv import load_dotenv
import os

load_dotenv()

client = genai.Client(
    api_key = os.getenv("GOOGLE_API_KEY")
)

# async_client = AsyncOpenAI(
#     api_key=os.getenv("GOOGLE_API_KEY")
# )

# convert output text to speech(TTS)
def tts_func(speech: str):
    tts = gTTS(text=speech, lang='en', slow=False)
    # Save to temporary file and play
    with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp_file:
        tts.write_to_fp(tmp_file)
        tmp_path = tmp_file.name
    
    # Play the temp file
    os.system(f"start {tmp_path}")
    
    # Optional: Delete after playing
    os.remove(tmp_path)
    

# for openai 
'''
async def tts(speech: str):
    async with async_client.audio.speech.with_streaming_response.create(
        model="gpt-4o-mini-tts",
        voice="coral",
        instructions="always speak in cheerful manner with full of delight and happy",
        input=speech,
        response_format="pcm"
    ) as response:
        await LocalAudioPlayer().play(response)
'''

def main():
    r = sr.Recognizer() # speech to text (STT)

    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source) 
        r.pause_threshold = 2

        # to process the text and generate the output text
        SYSTEM_PROMPT = """
            You are expert voice agent. You are given the transcript of what user has said using voice.
            You need to output as if you are an voice agent and whatever you speak
            will be converted back to audio using AI and played back to user.
        """

        while True:
            print("speak something")
            audio = r.listen(source)

            print("Processing Audio...(STT)")
            stt = r.recognize_google(audio)

            print("You Said:", stt)

           
            response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=SYSTEM_PROMPT + "\n\n" + stt
            )

            print("AI response: ", response.text)

            tts_func(speech=response.text)
    
main()

