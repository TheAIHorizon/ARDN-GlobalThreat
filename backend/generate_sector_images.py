"""
Generate 12 ominous sector images for ARDN taunt codes.
Each sector gets 4 variations (batch_size=4).
Images saved to: ARDN/generated_images/
"""

import asyncio
import aiohttp
import json
import random
import os
from pathlib import Path

COMFYUI_URL = "http://localhost:8188"
OUTPUT_DIR = Path(__file__).parent.parent / "generated_images"

# z-image turbo model files (GGUF format)
ZIMAGE_UNET = "z_image_turbo-Q8_0.gguf"
ZIMAGE_CLIP = "Qwen3-4B-UD-Q6_K_XL.gguf"
ZIMAGE_VAE = "ae.safetensors"

# Sector prompts - ominous, creepy, with TEXT visible in image
# Using Z-Image text format: "says 'TEXT'" with location and style
SECTOR_PROMPTS = {
    "financial": {
        "word": "BANKRUPT",
        "prompt": "A dark dystopian stock exchange trading floor with a giant digital display screen that clearly says 'BANKRUPT' in bold red capital letters, burning money scattered on floor, crashed graphs on monitors, ominous red lighting, cinematic, highly detailed, 8k digital art"
    },
    "telecom": {
        "word": "SILENCE",
        "prompt": "An abandoned cell tower control room with a large warning monitor that reads 'SILENCE' in glowing white capital letters on black screen, severed cables everywhere, static on screens, dark eerie atmosphere, cinematic lighting, highly detailed, 8k digital art"
    },
    "power": {
        "word": "BLACKOUT",
        "prompt": "A dark power plant control room with emergency display that says 'BLACKOUT' in flickering red capital letters, sparks from equipment, city going dark through window, dramatic shadows, cinematic lighting, highly detailed, 8k digital art"
    },
    "water": {
        "word": "POISONED",
        "prompt": "A water treatment facility with a large hazard warning sign that clearly says 'POISONED' in bold yellow capital letters on black background, green toxic liquid in pipes, skull and crossbones symbols, dark ominous atmosphere, cinematic, highly detailed, 8k digital art"
    },
    "transport": {
        "word": "DERAILED",
        "prompt": "An airport departure board with all flights showing 'DERAILED' in bold red capital letters, abandoned terminal, crashed plane visible through window, emergency lights, dark chaotic atmosphere, cinematic lighting, highly detailed, 8k digital art"
    },
    "healthcare": {
        "word": "FLATLINE",
        "prompt": "A dark hospital room with a heart monitor screen showing the word 'FLATLINE' in green capital letters with flat line, abandoned medical equipment, eerie green glow, empty wheelchair, ominous atmosphere, cinematic lighting, highly detailed, 8k digital art"
    },
    "government": {
        "word": "EXPOSED",
        "prompt": "A government situation room with main display screen showing 'EXPOSED' in bold red capital letters, classified documents scattered, broken security seals, surveillance monitors with static, dark conspiracy atmosphere, cinematic lighting, highly detailed, 8k digital art"
    },
    "emergency": {
        "word": "HELPLESS",
        "prompt": "An abandoned 911 dispatch center with main screen displaying 'HELPLESS' in urgent red capital letters, phones off hook, emergency maps showing chaos, dark desperate atmosphere, flickering lights, cinematic, highly detailed, 8k digital art"
    },
    "satellite": {
        "word": "BLINDED",
        "prompt": "A space mission control room with giant screen showing 'BLINDED' in white capital letters on black, satellite feeds showing static, orbital map going dark, abandoned workstations, ominous blue lighting, cinematic, highly detailed, 8k digital art"
    },
    "supply": {
        "word": "STARVING",
        "prompt": "An empty warehouse with a large digital inventory display showing 'STARVING' in bold red capital letters, empty shelves everywhere, abandoned forklifts, supply chain broken visualization, dark desperate atmosphere, cinematic lighting, highly detailed, 8k digital art"
    },
    "media": {
        "word": "DECEIVED",
        "prompt": "A news broadcast studio with all screens showing 'DECEIVED' in bold white capital letters on red background, multiple monitors with propaganda, puppet strings visible, sinister atmosphere, dramatic red lighting, cinematic, highly detailed, 8k digital art"
    },
    "nuclear": {
        "word": "MELTDOWN",
        "prompt": "A nuclear reactor control room with main warning display showing 'MELTDOWN' in flashing red capital letters, radiation symbols everywhere, alarms active, orange emergency lighting, apocalyptic atmosphere, cinematic, highly detailed, 8k digital art"
    }
}

def build_workflow(prompt: str, batch_size: int = 4) -> dict:
    """Build z-image turbo workflow matching user's exact setup with GGUF loaders."""
    return {
        # Load UNET (GGUF format)
        "10": {
            "inputs": {
                "unet_name": ZIMAGE_UNET
            },
            "class_type": "UnetLoaderGGUF"
        },
        # Load CLIP (GGUF format)
        "14": {
            "inputs": {
                "clip_name": ZIMAGE_CLIP,
                "type": "lumina2"
            },
            "class_type": "CLIPLoaderGGUF"
        },
        # Load VAE
        "15": {
            "inputs": {
                "vae_name": ZIMAGE_VAE
            },
            "class_type": "VAELoader"
        },
        # ModelSamplingAuraFlow
        "11": {
            "inputs": {
                "model": ["10", 0],
                "shift": 3.1
            },
            "class_type": "ModelSamplingAuraFlow"
        },
        # Positive prompt
        "8": {
            "inputs": {
                "text": prompt,
                "clip": ["14", 0]
            },
            "class_type": "CLIPTextEncode"
        },
        # Negative prompt
        "2": {
            "inputs": {
                "text": "blurry",
                "clip": ["14", 0]
            },
            "class_type": "CLIPTextEncode"
        },
        # Empty latent image
        "12": {
            "inputs": {
                "width": 1024,
                "height": 1024,
                "batch_size": batch_size
            },
            "class_type": "EmptySD3LatentImage"
        },
        # KSampler
        "13": {
            "inputs": {
                "seed": random.randint(0, 2**63),
                "steps": 9,
                "cfg": 1,
                "sampler_name": "euler",
                "scheduler": "simple",
                "denoise": 1,
                "model": ["11", 0],
                "positive": ["8", 0],
                "negative": ["2", 0],
                "latent_image": ["12", 0]
            },
            "class_type": "KSampler"
        },
        # VAE Decode
        "7": {
            "inputs": {
                "samples": ["13", 0],
                "vae": ["15", 0]
            },
            "class_type": "VAEDecode"
        },
        # Save Image
        "9": {
            "inputs": {
                "filename_prefix": "ARDN_sector",
                "images": ["7", 0]
            },
            "class_type": "SaveImage"
        }
    }


async def generate_sector_image(session: aiohttp.ClientSession, sector: str, data: dict) -> list:
    """Generate images for one sector."""
    print(f"\n{'='*60}")
    print(f"🎨 Generating: {sector.upper()} - Code word: {data['word']}")
    print(f"{'='*60}")
    
    workflow = build_workflow(data['prompt'], batch_size=4)
    # Update filename prefix to include sector
    workflow["9"]["inputs"]["filename_prefix"] = f"ARDN_{sector}_{data['word']}"
    
    try:
        # Queue the prompt
        async with session.post(
            f"{COMFYUI_URL}/prompt",
            json={"prompt": workflow, "client_id": "ardn-batch-generator"}
        ) as resp:
            if resp.status != 200:
                print(f"❌ Failed to queue: {await resp.text()}")
                return []
            
            result = await resp.json()
            prompt_id = result.get("prompt_id")
            print(f"📋 Queued with ID: {prompt_id}")
        
        # Poll for completion
        images = []
        for poll in range(180):  # Max 3 minutes per sector
            await asyncio.sleep(1)
            
            async with session.get(f"{COMFYUI_URL}/history/{prompt_id}") as hist_resp:
                if hist_resp.status != 200:
                    continue
                
                history = await hist_resp.json()
                
                if prompt_id in history:
                    outputs = history[prompt_id].get("outputs", {})
                    
                    for node_id, output in outputs.items():
                        if "images" in output:
                            for img_info in output["images"]:
                                filename = img_info.get("filename")
                                subfolder = img_info.get("subfolder", "")
                                
                                # Download image
                                img_url = f"{COMFYUI_URL}/view?filename={filename}&subfolder={subfolder}&type=output"
                                async with session.get(img_url) as img_resp:
                                    if img_resp.status == 200:
                                        image_data = await img_resp.read()
                                        
                                        # Save to our output directory
                                        OUTPUT_DIR.mkdir(exist_ok=True)
                                        save_path = OUTPUT_DIR / filename
                                        save_path.write_bytes(image_data)
                                        images.append(str(save_path))
                                        print(f"✅ Saved: {filename}")
                    
                    if images:
                        print(f"🎉 Generated {len(images)} images for {sector}")
                        return images
                    else:
                        print(f"⚠️ No images in output for {sector}")
                        return []
            
            if poll % 15 == 0 and poll > 0:
                print(f"⏳ Still generating... ({poll}s)")
        
        print(f"❌ Timeout for {sector}")
        return []
        
    except Exception as e:
        print(f"❌ Error generating {sector}: {e}")
        return []


async def main():
    """Generate all 12 sector images."""
    print("="*60)
    print("🖼️  A.R.D.N. SECTOR IMAGE GENERATOR")
    print("="*60)
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"ComfyUI URL: {COMFYUI_URL}")
    print(f"Sectors to generate: {len(SECTOR_PROMPTS)}")
    print(f"Images per sector: 4 (batch)")
    print("="*60)
    
    # Check ComfyUI connection
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{COMFYUI_URL}/system_stats", timeout=aiohttp.ClientTimeout(total=5)) as resp:
                if resp.status != 200:
                    print("❌ ComfyUI not responding!")
                    return
                print("✅ ComfyUI connected!")
        except Exception as e:
            print(f"❌ Cannot connect to ComfyUI: {e}")
            return
        
        # Generate for each sector
        all_images = {}
        for sector, data in SECTOR_PROMPTS.items():
            images = await generate_sector_image(session, sector, data)
            all_images[sector] = images
            
            # Small delay between sectors
            await asyncio.sleep(2)
    
    # Summary
    print("\n" + "="*60)
    print("📊 GENERATION COMPLETE!")
    print("="*60)
    for sector, images in all_images.items():
        word = SECTOR_PROMPTS[sector]["word"]
        print(f"{sector:12} | {word:10} | {len(images)} images")
    
    total = sum(len(imgs) for imgs in all_images.values())
    print(f"\nTotal images generated: {total}")
    print(f"Saved to: {OUTPUT_DIR}")
    print("\n⚠️  Remember to add the code WORD as text overlay to each image!")


if __name__ == "__main__":
    asyncio.run(main())

