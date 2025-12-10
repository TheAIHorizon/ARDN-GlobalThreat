"""Regenerate just DECEIVED and POISONED images."""

import asyncio
import aiohttp
import random
from pathlib import Path

COMFYUI_URL = "http://localhost:8188"
OUTPUT_DIR = Path(__file__).parent.parent / "generated_images"

# GGUF model files
ZIMAGE_UNET = "z_image_turbo-Q8_0.gguf"
ZIMAGE_CLIP = "Qwen3-4B-UD-Q6_K_XL.gguf"
ZIMAGE_VAE = "ae.safetensors"

# Just the two that need regeneration
SECTORS_TO_REGEN = {
    "water": {
        "word": "POISONED",
        "prompt": "A water treatment facility control room with a large red warning screen that clearly says 'POISONED' in bold white capital letters, toxic green liquid visible in pipes through window, hazmat warning symbols, dark ominous atmosphere, cinematic lighting, highly detailed, 8k digital art"
    },
    "media": {
        "word": "DECEIVED",
        "prompt": "A dark news broadcast control room with the main monitor displaying the word 'DECEIVED' in large bold white capital letters on red background, multiple TV screens showing fake news, sinister propaganda atmosphere, dramatic red lighting, cinematic, highly detailed, 8k digital art"
    }
}

def build_workflow(prompt: str, batch_size: int = 4) -> dict:
    return {
        "10": {"inputs": {"unet_name": ZIMAGE_UNET}, "class_type": "UnetLoaderGGUF"},
        "14": {"inputs": {"clip_name": ZIMAGE_CLIP, "type": "lumina2"}, "class_type": "CLIPLoaderGGUF"},
        "15": {"inputs": {"vae_name": ZIMAGE_VAE}, "class_type": "VAELoader"},
        "11": {"inputs": {"model": ["10", 0], "shift": 3.1}, "class_type": "ModelSamplingAuraFlow"},
        "8": {"inputs": {"text": prompt, "clip": ["14", 0]}, "class_type": "CLIPTextEncode"},
        "2": {"inputs": {"text": "blurry, misspelled text, garbled letters", "clip": ["14", 0]}, "class_type": "CLIPTextEncode"},
        "12": {"inputs": {"width": 1024, "height": 1024, "batch_size": batch_size}, "class_type": "EmptySD3LatentImage"},
        "13": {
            "inputs": {
                "seed": random.randint(0, 2**63),
                "steps": 9, "cfg": 1, "sampler_name": "euler", "scheduler": "simple", "denoise": 1,
                "model": ["11", 0], "positive": ["8", 0], "negative": ["2", 0], "latent_image": ["12", 0]
            },
            "class_type": "KSampler"
        },
        "7": {"inputs": {"samples": ["13", 0], "vae": ["15", 0]}, "class_type": "VAEDecode"},
        "9": {"inputs": {"filename_prefix": "ARDN_sector", "images": ["7", 0]}, "class_type": "SaveImage"}
    }

async def generate_sector(session, sector, data):
    print(f"\n{'='*60}")
    print(f"🎨 Regenerating: {sector.upper()} - Code word: {data['word']}")
    print(f"{'='*60}")
    
    workflow = build_workflow(data['prompt'], batch_size=4)
    workflow["9"]["inputs"]["filename_prefix"] = f"ARDN_{sector}_{data['word']}_v2"
    
    async with session.post(f"{COMFYUI_URL}/prompt", json={"prompt": workflow}) as resp:
        result = await resp.json()
        prompt_id = result.get("prompt_id")
        print(f"📋 Queued: {prompt_id}")
    
    for poll in range(180):
        await asyncio.sleep(1)
        async with session.get(f"{COMFYUI_URL}/history/{prompt_id}") as hist_resp:
            history = await hist_resp.json()
            if prompt_id in history:
                outputs = history[prompt_id].get("outputs", {})
                for node_id, output in outputs.items():
                    if "images" in output:
                        for img in output["images"]:
                            filename = img.get("filename")
                            subfolder = img.get("subfolder", "")
                            async with session.get(f"{COMFYUI_URL}/view?filename={filename}&subfolder={subfolder}&type=output") as img_resp:
                                if img_resp.status == 200:
                                    OUTPUT_DIR.mkdir(exist_ok=True)
                                    (OUTPUT_DIR / filename).write_bytes(await img_resp.read())
                                    print(f"✅ Saved: {filename}")
                        return
        if poll % 15 == 0 and poll > 0:
            print(f"⏳ Still generating... ({poll}s)")

async def main():
    print("🔄 Regenerating POISONED and DECEIVED...")
    async with aiohttp.ClientSession() as session:
        for sector, data in SECTORS_TO_REGEN.items():
            await generate_sector(session, sector, data)
    print("\n✅ Done regenerating!")

if __name__ == "__main__":
    asyncio.run(main())








