import os
import random
from PIL import Image, ImageFilter, ImageDraw, ImageChops

def safe_alpha_composite(background, foreground, offset):
    """
    Safely alpha-composites foreground onto background, handling negative 
    and out-of-bounds offsets to prevent the dark "Voronoi" fringing.
    """
    x, y = offset
    crop_x, crop_y = 0, 0
    crop_w, crop_h = foreground.size

    if x < 0:
        crop_x = -x
        crop_w -= crop_x
        x = 0
    if y < 0:
        crop_y = -y
        crop_h -= crop_y
        y = 0

    if x + crop_w > background.width:
        crop_w = background.width - x
    if y + crop_h > background.height:
        crop_h = background.height - y

    if crop_w > 0 and crop_h > 0:
        cropped_fg = foreground.crop((crop_x, crop_y, crop_x + crop_w, crop_y + crop_h))
        background.alpha_composite(cropped_fg, dest=(x, y))

def create_seamless_collage(
    output_size,
    placements,
    output_path="output.jpg",
    autosave_every=30,
    autosave_dir="progress",
    base_image_path=None 
):
    """
    Creates a seamless collage from a list of image placements instantly.
    FIXED EDITION: Solid cores, zero edge bleed, no global ghosting.
    """
    print(f"Initializing {output_size[0]}x{output_size[1]} canvas...")

    if base_image_path and os.path.exists(base_image_path):
        print(f"Using base image: {base_image_path}")
        base_img = Image.open(base_image_path).convert("RGBA")
        
        if base_img.size != output_size:
            base_img = base_img.resize(output_size, Image.Resampling.LANCZOS)
        
        canvas = base_img.copy()
    else:
        canvas = Image.new('RGBA', output_size, (0, 0, 0, 0))
    
    os.makedirs(autosave_dir, exist_ok=True)
    sorted_placements = sorted(placements, key=lambda p: p[5], reverse=True)
    
    for i, (x, y, rot, scale, img_path, z, smear_power) in enumerate(sorted_placements):
        if not os.path.exists(img_path):
            continue
            
        try:
            img = Image.open(img_path).convert('RGBA')
            
            # 1. Scale
            new_size = (int(img.width * scale), int(img.height * scale))
            if new_size[0] <= 10 or new_size[1] <= 10: 
                continue
            img = img.resize(new_size, Image.Resampling.LANCZOS)
            
            # 2. Adaptive Smear
            mask_size = 512 
            square_mask = Image.new('L', (mask_size, mask_size), 0)
            draw = ImageDraw.Draw(square_mask)
            
            sp = min(0.9, max(0.01, smear_power))
            blur_radius = int((mask_size * 0.15) * sp)
            safe_padding = int(blur_radius * 2.5) + 5 
            
            draw.rounded_rectangle(
                [safe_padding, safe_padding, mask_size - safe_padding, mask_size - safe_padding], 
                radius=safe_padding, 
                fill=255
            )
            
            square_mask = square_mask.filter(ImageFilter.GaussianBlur(radius=blur_radius))
            square_mask = square_mask.point(lambda p: min(255, int(p * 1.5)))
            
            draw = ImageDraw.Draw(square_mask)
            draw.rectangle([0, 0, mask_size-1, mask_size-1], outline=0, width=2)
            
            final_mask = square_mask.resize(img.size, Image.Resampling.BICUBIC)
            
            if 'A' in img.getbands():
                final_mask = ImageChops.multiply(img.split()[3], final_mask)

            img.putalpha(final_mask)
            
            # 3. Rotate and Paste
            img = img.rotate(rot, expand=True, resample=Image.Resampling.BICUBIC)
            paste_x = int(x - img.width / 2)
            paste_y = int(y - img.height / 2)
            
            safe_alpha_composite(canvas, img, (paste_x, paste_y))
            
            if autosave_every and (i + 1) % autosave_every == 0:
                temp_output = os.path.join(autosave_dir, "step.jpg")
                preview = Image.new('RGB', output_size, (0, 0, 0))
                preview.paste(canvas, (0, 0), canvas)
                preview.save(temp_output, quality=85)
                print(f"Autosaved: {temp_output}")
                
            print(f"Placed image {i+1}/{len(sorted_placements)} (Z: {z:.1f}, Scale: {scale:.2f}, Smear: {smear_power:.2f})")
            
        except Exception as e:
            print(f"Error processing {img_path}: {e}")

    print("Collage assembled. Processing final output...")

    if base_image_path:
        final = Image.new('RGB', output_size, (0, 0, 0))
        final.paste(canvas, (0, 0), canvas)
    else:
        base_wash = Image.new('RGB', output_size, (0, 0, 0))
        if placements and os.path.exists(placements[0][4]):
            try:
                wash_img = Image.open(placements[0][4]).convert('RGB')
                wash_img = wash_img.resize(output_size, Image.Resampling.LANCZOS)
                wash_img = wash_img.filter(ImageFilter.GaussianBlur(radius=150))
                base_wash.paste(wash_img, (0, 0))
            except Exception as e:
                print(f"Could not create base wash: {e}")

        base_wash.paste(canvas, (0, 0), canvas)
        bg_scale = 0.05 
        small_size = (int(output_size[0] * bg_scale), int(output_size[1] * bg_scale))
        bg_blur = base_wash.resize(small_size, Image.Resampling.BILINEAR)
        bg_blur = bg_blur.filter(ImageFilter.GaussianBlur(radius=5)) 
        bg_blur = bg_blur.resize(output_size, Image.Resampling.BICUBIC) 
        bg_blur.paste(canvas, (0, 0), canvas)
        final = bg_blur

    final.save(output_path, quality=95)
    print(f"Saved to {output_path}")

def random_collage_generator(image_settings, output_size, output_path="random_output.jpg", num_images=50):
    if not image_settings:
        print("Error: No image settings provided.")
        return

    width, height = output_size
    placements = []
    
    print(f"Generating {num_images} random placements...")
    for _ in range(num_images):
        img_config = random.choice(image_settings)
        img_path = img_config["path"]
        
        x = random.randint(int(-width * 0.1), int(width * 1.1))
        y = random.randint(int(-height * 0.1), int(height * 1.1))
        rot = random.uniform(0.0, 360.0)
        
        min_scale, max_scale = img_config.get("scale_range", (0.5, 3.5))
        scale = random.uniform(min_scale, max_scale) 
        smear_power = img_config.get("smear_power", 0.3)
        z_depth = random.uniform(0.0, 100.0)
        
        placements.append((x, y, rot, scale, img_path, z_depth, smear_power))

    create_seamless_collage(
        output_size,
        placements,
        output_path,
        base_image_path="base.jpg" if os.path.exists("base.jpg") else None
    )

if __name__ == "__main__":
    # === CONFIGURATION ===
    OUTPUT_SIZE = (10000, 10000) 
    NUM_IMAGES = 500  # Adjust as needed
    OUTPUT_FILENAME = "dream_result.jpg"
    
    # Smear Power cheat sheet: 0.1 = subtle edge blend, 0.3 = standard fade, 0.6+ = heavy edge fade
    my_images = [
        {"path": "assets/text_1.png", "scale_range": (0.2, 1), "smear_power": 0.7}, 
        {"path": "assets/text_2.png", "scale_range": (0.2, 1), "smear_power": 0.7}, 
        # Add more images here...
    ]
    
    valid_images = [img for img in my_images if os.path.exists(img["path"])]
    
    if valid_images:
        random_collage_generator(
            image_settings=valid_images, 
            output_size=OUTPUT_SIZE, 
            output_path=OUTPUT_FILENAME, 
            num_images=NUM_IMAGES
        )
    else:
        print("Error: No valid images found. Please check your 'assets' folder and file paths.")