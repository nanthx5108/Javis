from dotenv import load_dotenv
from google import genai
import pyaudio

load_dotenv()

p = pyaudio.PyAudio()
print("MIC:", p.get_default_input_device_info()["name"])
p.terminate()

client = genai.Client()
for m in client.models.list():
    print(m.name)