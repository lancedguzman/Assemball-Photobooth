from PIL import Image, ImageDraw, ImageFont, ImageSequence
import os
from django.conf import settings
import uuid

def process_collage(image_files, message=""):
    """
    Accepts a list of InMemoryUploadedFiles, creates a 1x3 collage,
    saves it, and returns the relative path for the FileField.
    """
    # 1. Open images directly from memory (no temp files needed if memory allows)
    images = [Image.open(f) for f in image_files[:3]] # Ensure max 3
    
    # Resize generic logic (fit to width)
    base_width = 640
    resized_imgs = []
    for img in images:
        w_percent = (base_width / float(img.size[0]))
        h_size = int((float(img.size[1]) * float(w_percent)))
        resized_imgs.append(img.resize((base_width, h_size), Image.Resampling.LANCZOS))

    width, height = resized_imgs[0].size
    footer_height = 100 if message else 0
    total_height = (height * 3) + footer_height
    
    canvas = Image.new('RGB', (width, total_height), 'white')
    
    y = 0
    for img in resized_imgs:
        canvas.paste(img, (0, y))
        y += height

    if message:
        draw = ImageDraw.Draw(canvas)
        # Load font logic here (omitted for brevity, same as previous)
        # draw.text(...) 

    filename = f"collage_{uuid.uuid4().hex[:8]}.jpg"
    full_path = os.path.join(settings.MEDIA_ROOT, 'captures', filename)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    
    canvas.save(full_path, quality=90)
    return f"captures/{filename}"


def process_gif(image_files, message=""):
    """
    Accepts list of files, creates GIF, returns relative path.
    """
    images = [Image.open(f).resize((320, 240)) for f in image_files] # Smaller for GIF
    
    filename = f"gif_{uuid.uuid4().hex[:8]}.gif"
    full_path = os.path.join(settings.MEDIA_ROOT, 'captures', filename)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)

    images[0].save(
        full_path,
        save_all=True,
        append_images=images[1:],
        duration=200,
        loop=0
    )
    return f"captures/{filename}"


def add_message_to_image(image_relative_path, message):
    """
    Opens the existing image, adds a vintage footer with the message,
    and overwrites the file.
    """
    if not message:
        return image_relative_path

    full_path = os.path.join(settings.MEDIA_ROOT, image_relative_path)
    
    # 1. POINT TO YOUR CUSTOM FONT HERE
    font_path = os.path.join(settings.MEDIA_ROOT, 'fonts', 'Sacramento-Regular.ttf')
    
    try:
        # Use a context manager to ensure file is closed before saving
        with Image.open(full_path) as img:
            width, height = img.size
            
            # Define footer size
            footer_height = 180
            new_height = height + footer_height
            
            # Create new canvas (Vintage Cream Color)
            new_img = Image.new('RGB', (width, new_height), (247, 244, 239))
            new_img.paste(img, (0, 0))
            
            draw = ImageDraw.Draw(new_img)
            
            # 2. LOAD THE CUSTOM FONT
            try:
                font = ImageFont.truetype(font_path, 70) # Size 70 looks good for Sacramento
            except OSError:
                print("Sacramento font not found! Using default.")
                font = ImageFont.load_default()

            # Calculate text size to center it
            if hasattr(draw, 'textbbox'):
                left, top, right, bottom = draw.textbbox((0, 0), message, font=font)
                text_w = right - left
                text_h = bottom - top
            else:
                text_w, text_h = draw.textsize(message, font=font)

            text_x = (width - text_w) / 2
            # Adjust vertical center slightly
            text_y = height + (footer_height - text_h) / 2 - 10
            
            # Draw text (Vintage Brown)
            draw.text((text_x, text_y), message, font=font, fill=(93, 64, 55))
            
            # Save (Overwrite)
            new_img.save(full_path, quality=95)
            
            return image_relative_path

    except Exception as e:
        print(f"Error adding text to image: {e}")
        return image_relative_path
    

def add_message_to_gif(image_relative_path, message):
    """
    Splits a GIF, adds the vintage footer/text to EVERY frame,
    and saves it back as an animated GIF.
    """
    if not message:
        return image_relative_path

    full_path = os.path.join(settings.MEDIA_ROOT, image_relative_path)
    font_path = os.path.join(settings.MEDIA_ROOT, 'fonts', 'Sacramento-Regular.ttf')

    try:
        # Load the font once
        try:
            font = ImageFont.truetype(font_path, 50) # Slightly smaller for GIF (320px wide)
        except OSError:
            font = ImageFont.load_default()

        frames = []
        with Image.open(full_path) as img:
            # Iterate over every frame in the animation
            for frame in ImageSequence.Iterator(img):
                frame = frame.convert('RGB')
                
                width, height = frame.size
                footer_height = 80 # Smaller footer for smaller GIF
                new_height = height + footer_height
                
                # Create Canvas
                new_frame = Image.new('RGB', (width, new_height), (247, 244, 239))
                new_frame.paste(frame, (0, 0))
                
                draw = ImageDraw.Draw(new_frame)
                
                # Center Text
                if hasattr(draw, 'textbbox'):
                    left, top, right, bottom = draw.textbbox((0, 0), message, font=font)
                    text_w = right - left
                    text_h = bottom - top
                else:
                    text_w, text_h = draw.textsize(message, font=font)
                
                text_x = (width - text_w) / 2
                text_y = height + (footer_height - text_h) / 2 - 5
                
                draw.text((text_x, text_y), message, font=font, fill=(93, 64, 55))
                
                frames.append(new_frame)

        # Save frames as new GIF
        frames[0].save(
            full_path,
            save_all=True,
            append_images=frames[1:],
            duration=200, # Keep original speed
            loop=0
        )
        return image_relative_path

    except Exception as e:
        print(f"Error burning text to GIF: {e}")
        return image_relative_path
