import torch
import requests
import os
from PIL import Image
from transformers import AutoProcessor, BlipForConditionalGeneration

# Load the pretrained processor and model
processor = AutoProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

# Detect the GPU on your system and set the device accordingly
device = "cuda" if torch.cuda.is_available() else "cpu"

# Move the model to the selected device
model.to(device)

# ───── select an image from the Photos folder ─────
photos_dir = os.path.join(os.path.dirname(__file__), "..", "Photos")
photos_dir = os.path.abspath(photos_dir)

# find common image extensions
images = [
    f for f in os.listdir(photos_dir)
    if f.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".gif"))
]

if not images:
    raise FileNotFoundError(f"No images found in {photos_dir!r}")

print("Available images:")
for idx, fname in enumerate(images, start=1):
    print(f" {idx}. {fname}")

choice = input("Enter image number (or name): ").strip()
# allow either numeric selection or direct name
if choice.isdigit():
    idx = int(choice) - 1
    if idx < 0 or idx >= len(images):
        raise ValueError("Invalid selection")
    selected = images[idx]
else:
    if choice not in images:
        raise ValueError("Filename not found")
    selected = choice

img_path = os.path.join(photos_dir, selected)
print("Using:", img_path)

# convert it into an RGB format 
image = Image.open(img_path).convert('RGB')

# You do not need a question for image captioning
text = "the image of"
inputs = processor(images=image, text=text, return_tensors="pt").to(device)

# Generate the top two captions for the image
outputs = model.generate(**inputs, max_length=50, num_return_sequences=2, num_beams=3)

# Decode the generated tokens to text
caption = [processor.decode(output, skip_special_tokens=True) 
           for output in outputs] 

# Print the caption
print(caption)