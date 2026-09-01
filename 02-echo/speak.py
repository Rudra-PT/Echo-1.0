import asyncio
import os
import tempfile
import edge_tts
import pygame

# Default natural Microsoft Edge neural voice (natural, clear female tone)
VOICE = "en-US-AvaNeural"

# Pre-initialize Pygame mixer on module load to eliminate device startup delay
try:
    if not pygame.mixer.get_init():
        pygame.mixer.init()
except Exception:
    pass


async def _synthesize_and_play(text: str, voice: str = VOICE) -> None:
    """Asynchronously generates neural audio with edge-tts and plays it via pygame."""
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_file:
        temp_path = temp_file.name

    try:
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(temp_path)

        if not pygame.mixer.get_init():
            pygame.mixer.init()

        pygame.mixer.music.load(temp_path)
        pygame.mixer.music.play()

        # Wait for audio playback to complete
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

        pygame.mixer.music.unload()
    finally:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception:
                pass


def speak(text: str) -> None:
    """Prints and speaks the provided text using Edge TTS (neural voice synthesis)."""
    if not text:
        return

    print(f"Echo says: {text}")
    try:
        asyncio.run(_synthesize_and_play(text))
    except Exception as e:
        print(f"[Echo TTS Error] Failed to generate/play speech: {e}")
