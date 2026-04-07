"""Create application icon"""

from PIL import Image, ImageDraw
import os


def create_icon():
    """Create notification application icon"""
    # Create multiple sizes (Windows needs various sizes)
    sizes = [16, 32, 48, 64, 128, 256]
    images = []

    for size in sizes:
        # Create transparent background
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Calculate scale
        scale = size / 256

        # Draw circular background - blue gradient effect
        margin = int(20 * scale)
        center = size // 2
        radius = (size - margin * 2) // 2

        # Outer circle - dark blue
        draw.ellipse(
            [margin, margin, size - margin, size - margin],
            fill=(41, 128, 185, 255)
        )

        # Inner circle highlight effect
        highlight_margin = int(30 * scale)
        draw.ellipse(
            [highlight_margin, highlight_margin, size - highlight_margin, size - highlight_margin],
            fill=(52, 152, 219, 255)
        )

        # Draw bell icon
        bell_center_x = center
        bell_center_y = center
        bell_width = int(60 * scale)
        bell_height = int(70 * scale)

        # Bell body
        bell_top = bell_center_y - int(40 * scale)
        bell_bottom = bell_center_y + int(30 * scale)

        # Bell shape - using polygon
        bell_points = [
            (bell_center_x - bell_width//2, bell_bottom),
            (bell_center_x - bell_width//4, bell_top),
            (bell_center_x - int(15*scale), bell_top - int(15*scale)),
            (bell_center_x, bell_top - int(25*scale)),
            (bell_center_x + int(15*scale), bell_top - int(15*scale)),
            (bell_center_x + bell_width//4, bell_top),
            (bell_center_x + bell_width//2, bell_bottom),
        ]

        draw.polygon(bell_points, fill=(255, 255, 255, 255))

        # Bell bottom arc
        bell_radius = int(20 * scale)
        draw.ellipse(
            [bell_center_x - bell_radius, bell_bottom - bell_radius//2,
             bell_center_x + bell_radius, bell_bottom + bell_radius//2],
            fill=(255, 255, 255, 255)
        )

        # Bell top small dot
        top_dot_radius = int(8 * scale)
        draw.ellipse(
            [bell_center_x - top_dot_radius, bell_top - int(25*scale) - top_dot_radius,
             bell_center_x + top_dot_radius, bell_top - int(25*scale) + top_dot_radius],
            fill=(255, 255, 255, 255)
        )

        # Small decorative dot on bell
        dot_y = bell_top + int(20 * scale)
        dot_radius = int(5 * scale)
        draw.ellipse(
            [bell_center_x - dot_radius, dot_y - dot_radius,
             bell_center_x + dot_radius, dot_y + dot_radius],
            fill=(41, 128, 185, 255)
        )

        images.append(img)

    # Save as ico file
    icon_path = 'notify.ico'
    images[0].save(
        icon_path,
        format='ICO',
        sizes=[(img.width, img.height) for img in images],
        append_images=images[1:]
    )

    print(f"Icon saved to: {icon_path}")
    return icon_path


if __name__ == '__main__':
    create_icon()