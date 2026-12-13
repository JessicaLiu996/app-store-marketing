# Export and submission checks

Check [Apple's screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/) for the target device and upload slot. Recheck when the target or requirements change.

As checked on December 13, 2026, Apple lists **1206 × 2622 px** for portrait and **2622 × 1206 px** for landscape on iPhone with Dynamic Island (medium display). This skill uses the portrait size by default. Check other required iPhone groups and any supported platforms such as iPad separately.

Apple permits one to ten screenshots in JPEG, JPG, or PNG format per display size. Images must be opaque and free of alpha channels.

## Export checklist

- Start at the target canvas size. Use a single scale factor for the app screen and each of its crops.
- Prefer an opaque RGB PNG in sRGB. Composite glows and the fade over a solid white canvas. Remove the alpha channel even when every pixel is opaque.
- Keep square artwork corners. Leave storefront rounded corners and surrounding store controls out of the artwork.
- Number the files in display order. Keep source paths, crops, font names, and editable layouts with the project. Check for private paths before sharing a report.
- Reopen each export. On macOS, inspect the encoded image with the command below.
- Compare the final image to the running app. Flag unverified mockups, sample data, or incomplete states before handing off the set.

```sh
sips -g pixelWidth -g pixelHeight -g hasAlpha -g space -g profile output/preview.png
```
