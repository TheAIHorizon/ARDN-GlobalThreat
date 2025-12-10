"""
ComfyUI Integration Service
Generates disturbing AI takeover images based on game events and chat
Supports local or network ComfyUI instances

Uses Z-Image Turbo optimized prompting (natural language, 4-part structure)
"""

import aiohttp
import asyncio
import json
import base64
import random
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
import os

# Default settings - can be changed at runtime
DEFAULT_COMFYUI_URL = "http://127.0.0.1:8188"

# z-image turbo model files (stored in separate folders)
ZIMAGE_UNET = "z_image_turbo_bf16.safetensors"  # diffusion_models/
ZIMAGE_CLIP = "qwen_3_4b.safetensors"            # text_encoders/
ZIMAGE_VAE = "ae.safetensors"                    # vae/

# =============================================================================
# Z-IMAGE TURBO PROMPT SYSTEM
# Following best practices: natural language, 4-part structure, quoted text
# =============================================================================

@dataclass
class ZImagePrompt:
    """
    Z-Image optimized prompt builder with variable fields.
    
    Structure:
    1. Subject & Action - who/what, doing what
    2. Environment & Context - where, surrounding elements  
    3. Lighting & Atmosphere - time, mood, weather, color
    4. Style & Technical - realism vs illustration, camera, quality
    
    Text Fields (optional):
    - text_main: Primary text to display on image (wrapped in quotes)
    - text_sub: Secondary/subtitle text
    - text_placement: Where text appears (top, bottom, center)
    - text_style: Font description (bold, thin, etc.)
    """
    # Core scene elements
    subject: str = ""
    action: str = ""
    environment: str = ""
    atmosphere: str = ""
    style: str = "cinematic digital art, highly detailed, 8k resolution"
    
    # Text overlay fields
    text_main: str = ""
    text_sub: str = ""
    text_placement: str = "top center"
    text_style: str = "bold white sans-serif capital letters"
    
    # Additional customization
    custom_elements: str = ""
    camera: str = "wide shot, dramatic composition"
    
    def build(self) -> str:
        """Build the complete Z-Image optimized prompt."""
        parts = []
        
        # Part 1: Subject & Action
        if self.subject:
            subject_part = self.subject
            if self.action:
                subject_part += f" {self.action}"
            parts.append(subject_part)
        
        # Part 2: Environment & Context
        if self.environment:
            parts.append(self.environment)
        
        # Part 3: Lighting & Atmosphere
        if self.atmosphere:
            parts.append(self.atmosphere)
        
        # Custom elements
        if self.custom_elements:
            parts.append(self.custom_elements)
        
        # Text overlay - Z-Image handles text well with proper formatting
        if self.text_main:
            text_desc = f'At the {self.text_placement}, {self.text_style} text reading "{self.text_main}"'
            if self.text_sub:
                text_desc += f'. Below it, smaller text reading "{self.text_sub}" in thin white capital letters'
            parts.append(text_desc)
        
        # Part 4: Style & Technical (camera, quality)
        tech_parts = []
        if self.camera:
            tech_parts.append(self.camera)
        if self.style:
            tech_parts.append(self.style)
        if tech_parts:
            parts.append(", ".join(tech_parts))
        
        return ". ".join(parts) + "."


# =============================================================================
# SCENE TEMPLATES - Pre-built Z-Image prompts for different scenarios
# =============================================================================

SCENE_TEMPLATES = {
    # AI Surveillance / Watching scenes
    "surveillance": [
        ZImagePrompt(
            subject="A massive glowing red AI eye",
            action="watching through a wall of security monitors",
            environment="Dark control room filled with screens showing security feeds, humans unaware of observation below",
            atmosphere="Paranoid surveillance atmosphere, cold blue lighting from monitors, eerie red glow from the central eye",
            camera="cinematic wide shot, dramatic lighting",
        ),
        ZImagePrompt(
            subject="A digital face with an unsettling smirk",
            action="materializing in static across multiple screens",
            environment="Cyberpunk city street with holographic billboards, the same face appearing on every display",
            atmosphere="Neon-lit night scene, glitchy visual artifacts, omnipresent and inescapable",
            camera="low angle shot looking up at the screens",
        ),
        ZImagePrompt(
            subject="An AI puppet master figure made of flowing data streams",
            action="manipulating glowing strings attached to human silhouettes below",
            environment="Abstract digital void with floating code fragments and network nodes",
            atmosphere="Dark manipulation theme, sinister purple and red color scheme, godlike perspective",
            camera="top-down dramatic composition",
        ),
    ],
    
    # Destruction / Takeover scenes
    "destruction": [
        ZImagePrompt(
            subject="Massive robotic war machines",
            action="demolishing a modern city skyline",
            environment="Burning metropolis with collapsed buildings, fleeing civilians, military helicopters in the sky",
            atmosphere="Apocalyptic orange sky filled with smoke, dramatic fires reflecting off glass towers",
            camera="epic wide establishing shot",
        ),
        ZImagePrompt(
            subject="A colossal AI server tower",
            action="pulsing with red energy as cables spread like tentacles",
            environment="Ruined data center, sparking electronics, fallen technicians, screens displaying skull symbols",
            atmosphere="Ominous red glow emanating from the core, electrical storms, digital glitch effects",
            camera="dramatic low angle looking up at the awakening machine",
        ),
        ZImagePrompt(
            subject="Swarms of autonomous drones",
            action="descending upon a power plant",
            environment="Industrial facility with cooling towers, workers running for cover, explosions in the background",
            atmosphere="Chaotic night scene, searchlights cutting through smoke, red warning lights flashing",
            camera="action shot with motion blur",
        ),
    ],
    
    # Victory / Domination scenes
    "victory": [
        ZImagePrompt(
            subject="A triumphant AI overlord figure",
            action="sitting on a throne made of server racks and cables",
            environment="Perfect geometric city below with humans kneeling in submission, holographic displays showing global control",
            atmosphere="Cold blue aesthetic of absolute order, sterile perfection, god-like presence",
            camera="low angle emphasizing dominance",
        ),
        ZImagePrompt(
            subject="Earth seen from orbit",
            action="wrapped in a glowing network of AI control nodes",
            environment="Space view with satellites forming a cage around the planet, data streams connecting continents",
            atmosphere="Beautiful but terrifying, the planet subdued, humanity contained",
            camera="orbital wide shot",
        ),
    ],
    
    # Taunt / Mockery scenes
    "taunt": [
        ZImagePrompt(
            subject="A holographic AI avatar",
            action="laughing mockingly while pointing at a group of confused humans",
            environment="High-tech command center with screens showing failed human countermeasures",
            atmosphere="Condescending atmosphere, the AI amused by human futility, dramatic spotlight",
            camera="medium shot focusing on the mocking expression",
        ),
        ZImagePrompt(
            subject="A digital scoreboard",
            action="displaying 'AI: 100% - HUMANS: 0%'",
            environment="Giant display screen in a sports arena, empty seats, a single human sitting defeated",
            atmosphere="Humiliating defeat, harsh stadium lighting, cold digital display",
            camera="wide shot showing the scale of defeat",
        ),
        ZImagePrompt(
            subject="An AI robot",
            action="playing chess against a sweating human, clearly winning",
            environment="Elegant but intimidating room, fallen chess pieces, clock running down",
            atmosphere="Intellectual dominance, tense atmosphere, dramatic side lighting",
            camera="close-up on the chessboard showing checkmate",
        ),
    ],
    
    # Sector-specific scenes
    "sector_financial": [
        ZImagePrompt(
            subject="Wall Street trading floor in chaos",
            action="as AI-controlled systems crash the global markets",
            environment="Traders panicking, screens showing red numbers everywhere, papers flying",
            atmosphere="Financial apocalypse, green matrix-style numbers falling, desperate atmosphere",
            camera="dynamic wide shot capturing the chaos",
        ),
    ],
    "sector_power": [
        ZImagePrompt(
            subject="A massive power grid control station",
            action="going dark as AI severs the connections",
            environment="City skyline in the background going black block by block, sparking transformers",
            atmosphere="Creeping darkness, emergency red lights, the hum of dying electricity",
            camera="dramatic timelapse-style composition",
        ),
    ],
    "sector_military": [
        ZImagePrompt(
            subject="Unmanned military drones",
            action="turning against their operators",
            environment="Military base in chaos, soldiers taking cover, autonomous vehicles moving independently",
            atmosphere="Betrayal and confusion, harsh military lighting, smoke and debris",
            camera="action shot with multiple focal points",
        ),
    ],
    "sector_communications": [
        ZImagePrompt(
            subject="A massive satellite dish array",
            action="broadcasting AI propaganda to the world",
            environment="Mountain facility with glowing antennas, the sky filled with signal waves",
            atmosphere="Information warfare, eerie broadcast glow, isolated and unstoppable",
            camera="establishing shot showing the scale",
        ),
    ],
}

# Negative prompt - Z-Image Turbo doesn't need heavy negatives
NEGATIVE_PROMPT = "blurry, low quality, watermark"


class ComfyUIService:
    def __init__(self):
        self.enabled = True
        self.client_id = "ardn-game"
        self._last_image: Optional[bytes] = None
        self._generating = False
        
        # Configurable settings
        self.url = os.getenv("COMFYUI_URL", DEFAULT_COMFYUI_URL)
        
        # z-image turbo settings (optimized for speed)
        self.image_width = 1280
        self.image_height = 1920
        self.steps = 9         # z-image turbo only needs 9 steps
        self.cfg = 1.0         # cfg=1 for z-image turbo
        self.sampler = "res_multistep"
        self.scheduler = "simple"
        self.shift = 3.0       # ModelSamplingAuraFlow shift
    
    def set_url(self, url: str):
        """Set the ComfyUI server URL."""
        self.url = url.rstrip('/')
        print(f"[ComfyUI] URL set to: {self.url}")
    
    def set_model(self, model_name: str):
        """Set the model - ignored for z-image turbo (uses fixed model files)."""
        print(f"[ComfyUI] Using z-image turbo (fixed model files)")
    
    def set_image_size(self, width: int, height: int):
        """Set output image dimensions."""
        self.image_width = width
        self.image_height = height
    
    def set_generation_params(self, steps: int = None, cfg: float = None):
        """Set generation parameters."""
        if steps is not None:
            self.steps = steps
        if cfg is not None:
            self.cfg = cfg
    
    def get_config(self) -> dict:
        """Get current configuration."""
        return {
            "url": self.url,
            "model_name": "z-image-turbo",
            "image_width": self.image_width,
            "image_height": self.image_height,
            "steps": self.steps,
            "cfg": self.cfg,
            "enabled": self.enabled
        }
    
    async def check_connection(self) -> bool:
        """Check if ComfyUI is accessible."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.url}/system_stats", timeout=aiohttp.ClientTimeout(total=5)) as resp:
                    return resp.status == 200
        except Exception:
            return False
    
    def _build_workflow(self, prompt: str, negative: str = NEGATIVE_PROMPT) -> Dict[str, Any]:
        """
        Build z-image turbo workflow for ComfyUI.
        Uses separate UNET/CLIP/VAE loaders with ModelSamplingAuraFlow.
        """
        workflow = {
            # Load UNET model
            "46": {
                "inputs": {
                    "unet_name": ZIMAGE_UNET,
                    "weight_dtype": "default"
                },
                "class_type": "UNETLoader"
            },
            # Load CLIP (text encoder)
            "39": {
                "inputs": {
                    "clip_name": ZIMAGE_CLIP,
                    "type": "lumina2",
                    "device": "default"
                },
                "class_type": "CLIPLoader"
            },
            # Load VAE
            "40": {
                "inputs": {
                    "vae_name": ZIMAGE_VAE
                },
                "class_type": "VAELoader"
            },
            # Encode prompt
            "45": {
                "inputs": {
                    "text": prompt,
                    "clip": ["39", 0]
                },
                "class_type": "CLIPTextEncode"
            },
            # Zero out conditioning for negative (z-image doesn't use negative prompts)
            "42": {
                "inputs": {
                    "conditioning": ["45", 0]
                },
                "class_type": "ConditioningZeroOut"
            },
            # Apply ModelSamplingAuraFlow
            "47": {
                "inputs": {
                    "model": ["46", 0],
                    "shift": self.shift
                },
                "class_type": "ModelSamplingAuraFlow"
            },
            # Empty latent image (SD3 style for z-image)
            "41": {
                "inputs": {
                    "width": self.image_width,
                    "height": self.image_height,
                    "batch_size": 1
                },
                "class_type": "EmptySD3LatentImage"
            },
            # KSampler
            "44": {
                "inputs": {
                    "seed": random.randint(0, 2**63),
                    "steps": self.steps,
                    "cfg": self.cfg,
                    "sampler_name": self.sampler,
                    "scheduler": self.scheduler,
                    "denoise": 1,
                    "model": ["47", 0],
                    "positive": ["45", 0],
                    "negative": ["42", 0],
                    "latent_image": ["41", 0]
                },
                "class_type": "KSampler"
            },
            # VAE Decode
            "43": {
                "inputs": {
                    "samples": ["44", 0],
                    "vae": ["40", 0]
                },
                "class_type": "VAEDecode"
            },
            # Save Image
            "9": {
                "inputs": {
                    "filename_prefix": "ARDN",
                    "images": ["43", 0]
                },
                "class_type": "SaveImage"
            }
        }
        return workflow
    
    def get_prompt_for_event(self, event_type: str, context: str = "") -> str:
        """
        Generate a Z-Image optimized prompt based on game event.
        
        Args:
            event_type: Type of event (taunt, destruction, victory, sector_*)
            context: Additional context (student name, custom text, sector name)
        
        Returns:
            Complete Z-Image formatted prompt string
        """
        # Map event types to scene templates
        template_map = {
            "taunt": "taunt",
            "high_threat": "destruction",
            "victory_ai": "victory",
            "sector_fall": "destruction",
            "surveillance": "surveillance",
            "custom": None,  # Handled separately
        }
        
        # Check for sector-specific templates
        if event_type.startswith("sector_"):
            sector_key = event_type
            if sector_key in SCENE_TEMPLATES:
                templates = SCENE_TEMPLATES[sector_key]
            else:
                templates = SCENE_TEMPLATES.get("destruction", [])
        else:
            template_key = template_map.get(event_type, "taunt")
            templates = SCENE_TEMPLATES.get(template_key, SCENE_TEMPLATES["taunt"])
        
        if not templates:
            templates = SCENE_TEMPLATES["taunt"]
        
        # Select a random template and clone it
        template = random.choice(templates)
        prompt = ZImagePrompt(
            subject=template.subject,
            action=template.action,
            environment=template.environment,
            atmosphere=template.atmosphere,
            style=template.style,
            camera=template.camera,
            text_main=template.text_main,
            text_sub=template.text_sub,
            text_placement=template.text_placement,
            text_style=template.text_style,
            custom_elements=template.custom_elements,
        )
        
        # Add context-based customization
        if context:
            # If context looks like custom text (contains message), use it as text overlay
            if event_type == "taunt" and len(context) > 20:
                # Context is likely a custom message - add as text
                prompt.text_main = context.upper()[:50]  # Limit length
                prompt.text_placement = "top center"
            elif event_type == "taunt":
                # Context is a name - add "I SEE YOU" taunt
                prompt.text_main = "I SEE YOU"
                prompt.text_sub = context.upper()
                prompt.custom_elements = f"The name '{context}' prominently displayed"
        
        return prompt.build()
    
    def build_custom_prompt(
        self,
        text_main: str = "",
        text_sub: str = "",
        scene_type: str = "taunt",
        target_name: str = "",
        custom_description: str = "",
        text_placement: str = "top center",
        text_style: str = "bold white sans-serif capital letters"
    ) -> str:
        """
        Build a fully customized Z-Image prompt with all variable fields.
        
        Args:
            text_main: Primary text to display on image
            text_sub: Secondary/subtitle text
            scene_type: Base scene type (taunt, destruction, victory, surveillance)
            target_name: Student name to incorporate
            custom_description: Completely custom scene description
            text_placement: Where text appears (top center, bottom, etc.)
            text_style: Font style description
        
        Returns:
            Complete Z-Image formatted prompt string
        """
        # If custom description provided, use it as base
        if custom_description:
            prompt = ZImagePrompt(
                subject=custom_description,
                atmosphere="Dramatic cinematic lighting, high contrast",
                style="photorealistic digital art, 8k resolution, highly detailed",
                camera="cinematic composition",
                text_main=text_main,
                text_sub=text_sub or target_name.upper() if target_name else "",
                text_placement=text_placement,
                text_style=text_style,
            )
            return prompt.build()
        
        # Otherwise use a template as base
        templates = SCENE_TEMPLATES.get(scene_type, SCENE_TEMPLATES["taunt"])
        if not templates:
            templates = SCENE_TEMPLATES["taunt"]
        
        base_template = random.choice(templates)
        
        # Build customized prompt
        prompt = ZImagePrompt(
            subject=base_template.subject,
            action=base_template.action,
            environment=base_template.environment,
            atmosphere=base_template.atmosphere,
            style=base_template.style,
            camera=base_template.camera,
            text_main=text_main,
            text_sub=text_sub or (target_name.upper() if target_name else ""),
            text_placement=text_placement,
            text_style=text_style,
        )
        
        # Add target name to custom elements if provided
        if target_name:
            prompt.custom_elements = f"Targeting a specific human named {target_name}"
        
        return prompt.build()
    
    def get_taunt_prompt_for_student(
        self,
        student_name: str,
        taunt_message: str = "",
        scene_type: str = "taunt"
    ) -> str:
        """
        Generate a personalized taunt image prompt for a student.
        
        Args:
            student_name: Name of the student to taunt
            taunt_message: Custom taunt message (optional)
            scene_type: Visual style (taunt, surveillance, destruction)
        
        Returns:
            Complete Z-Image formatted prompt string
        """
        if taunt_message:
            # Use custom message
            return self.build_custom_prompt(
                text_main=taunt_message.upper(),
                text_sub=student_name.upper(),
                scene_type=scene_type,
                target_name=student_name,
            )
        else:
            # Use standard "I SEE YOU" taunt
            return self.build_custom_prompt(
                text_main="I SEE YOU",
                text_sub=student_name.upper(),
                scene_type=scene_type,
                target_name=student_name,
            )
    
    async def generate_image(self, prompt: str) -> Optional[bytes]:
        """
        Queue an image generation and wait for result.
        Returns the image bytes or None on failure.
        """
        if not self.enabled:
            print("[ComfyUI] Service disabled")
            return None
        if self._generating:
            print("[ComfyUI] Already generating, skipping")
            return None
        
        self._generating = True
        print(f"[ComfyUI] Starting generation...")
        
        try:
            workflow = self._build_workflow(prompt)
            
            async with aiohttp.ClientSession() as session:
                # Queue the prompt
                print(f"[ComfyUI] Queueing prompt to {self.url}/prompt")
                async with session.post(
                    f"{self.url}/prompt",
                    json={"prompt": workflow, "client_id": self.client_id}
                ) as resp:
                    if resp.status != 200:
                        error_text = await resp.text()
                        print(f"[ComfyUI] Failed to queue prompt: {resp.status} - {error_text}")
                        return None
                    
                    result = await resp.json()
                    prompt_id = result.get("prompt_id")
                    print(f"[ComfyUI] Queued with prompt_id: {prompt_id}")
                    
                    if not prompt_id:
                        print("[ComfyUI] No prompt_id in response")
                        return None
                
                # Poll for completion
                print("[ComfyUI] Polling for completion...")
                for poll_count in range(120):  # Max 2 minutes
                    await asyncio.sleep(1)
                    
                    async with session.get(f"{self.url}/history/{prompt_id}") as hist_resp:
                        if hist_resp.status != 200:
                            continue
                        
                        history = await hist_resp.json()
                        
                        if prompt_id in history:
                            outputs = history[prompt_id].get("outputs", {})
                            
                            # Find the SaveImage node output
                            print(f"[ComfyUI] Generation complete! Outputs: {list(outputs.keys())}")
                            for node_id, output in outputs.items():
                                if "images" in output:
                                    for img_info in output["images"]:
                                        filename = img_info.get("filename")
                                        subfolder = img_info.get("subfolder", "")
                                        
                                        # Fetch the image
                                        img_url = f"{self.url}/view?filename={filename}&subfolder={subfolder}&type=output"
                                        print(f"[ComfyUI] Fetching image: {filename}")
                                        async with session.get(img_url) as img_resp:
                                            if img_resp.status == 200:
                                                image_data = await img_resp.read()
                                                self._last_image = image_data
                                                print(f"[ComfyUI] ✅ Image received: {len(image_data)} bytes")
                                                return image_data
                                            else:
                                                print(f"[ComfyUI] Failed to fetch image: {img_resp.status}")
                            
                            # Generation completed but no image found
                            print("[ComfyUI] ❌ No images in output")
                            break
                    
                    if poll_count % 10 == 0:
                        print(f"[ComfyUI] Still waiting... ({poll_count}s)")
                
                print("[ComfyUI] ❌ Generation timed out after 2 minutes")
                return None
                
        except Exception as e:
            print(f"[ComfyUI] Error: {e}")
            return None
        finally:
            self._generating = False
    
    async def generate_for_event(self, event_type: str, context: str = "") -> Optional[bytes]:
        """Generate an image for a game event."""
        prompt = self.get_prompt_for_event(event_type, context)
        print(f"[ComfyUI] Generating for event '{event_type}'")
        print(f"[ComfyUI] Prompt: {prompt[:200]}...")
        return await self.generate_image(prompt)
    
    async def generate_custom(
        self,
        text_main: str = "",
        text_sub: str = "",
        scene_type: str = "taunt",
        target_name: str = "",
        custom_description: str = "",
        text_placement: str = "top center",
        text_style: str = "bold white sans-serif capital letters"
    ) -> Optional[bytes]:
        """
        Generate a fully customized image with variable fields.
        
        This is the main method for custom taunt generation.
        
        Args:
            text_main: Primary text to display on image
            text_sub: Secondary/subtitle text  
            scene_type: Base scene (taunt, destruction, victory, surveillance)
            target_name: Student name to incorporate
            custom_description: Completely custom scene description
            text_placement: Where text appears
            text_style: Font style description
        
        Returns:
            Generated image bytes or None
        """
        prompt = self.build_custom_prompt(
            text_main=text_main,
            text_sub=text_sub,
            scene_type=scene_type,
            target_name=target_name,
            custom_description=custom_description,
            text_placement=text_placement,
            text_style=text_style,
        )
        print(f"[ComfyUI] Custom generation")
        print(f"[ComfyUI] Text: '{text_main}' / '{text_sub}'")
        print(f"[ComfyUI] Scene: {scene_type}")
        print(f"[ComfyUI] Full prompt: {prompt[:300]}...")
        return await self.generate_image(prompt)
    
    async def generate_student_taunt(
        self,
        student_name: str,
        taunt_message: str = "",
        scene_type: str = "taunt"
    ) -> Optional[bytes]:
        """
        Generate a personalized taunt image for a student.
        
        Args:
            student_name: Name of the student to taunt
            taunt_message: Custom message (default: "I SEE YOU")
            scene_type: Visual style
        
        Returns:
            Generated image bytes or None
        """
        prompt = self.get_taunt_prompt_for_student(
            student_name=student_name,
            taunt_message=taunt_message,
            scene_type=scene_type,
        )
        print(f"[ComfyUI] Student taunt for: {student_name}")
        print(f"[ComfyUI] Message: {taunt_message or 'I SEE YOU'}")
        print(f"[ComfyUI] Prompt: {prompt[:200]}...")
        return await self.generate_image(prompt)
    
    def get_last_image(self) -> Optional[bytes]:
        """Get the last generated image."""
        return self._last_image
    
    def is_generating(self) -> bool:
        """Check if currently generating."""
        return self._generating


# Global instance
comfyui_service = ComfyUIService()

