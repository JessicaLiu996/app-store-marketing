# Swift compositor

Run the [compositor](../scripts/compose.swift) from the installed skill directory on macOS. It uses Swift, AppKit, Core Graphics, Image I/O, and Uniform Type Identifiers. It processes images and fonts locally without third-party libraries or image generation services.

```sh
swift scripts/compose.swift /path/to/layout.json
```

If the default module cache is unavailable, choose a writable location.

```sh
swift -module-cache-path "${TMPDIR:-/tmp}/app-store-marketing-swift-cache" scripts/compose.swift /path/to/layout.json
```

The script reads one JSON layout and renders one PNG. Running it again with the same destinations replaces the previous output. Use a new directory to preserve a revision. The PNG and optional report must have distinct paths, separate from all source images and the layout JSON. The script checks these paths before drawing, including symbolic links and existing hard links.

## JSON fields

| Field | Value |
| --- | --- |
| `canvas` | Positive integer `width` and `height`, plus `background` in six-digit RGB hex |
| `output` | PNG path. The script creates the parent directory if necessary. |
| `report` | Optional JSON report path. Ensure its parent directory exists. |
| `texts` | Array of marketing text layers, ordered from top to bottom |
| `glows` | Optional array of soft elliptical side lights |
| `phone` | Main screenshot, crop, and frame geometry |
| `foreground` | Optional array of wordmarks and enlarged UI crops. Defaults to an empty array. |
| `fade` | Bottom gradient over the phone and image layers |

Use absolute paths or paths relative to the layout file for all images and destinations. Colors accept six hexadecimal digits with an optional leading `#`.

Positions and sizes use final canvas pixels measured from the upper left. Each `crop` uses integer **source image** pixels. Set `x` and `y` to nonnegative offsets and `width` and `height` to positive dimensions. Keep the entire rectangle inside the source. Normalize image orientation before rendering. The compositor computes a single scale from the target width and applies it on both axes.

When extracting UI from a previous marketing image, exclude the old frame and background. Check for blur, artifacts, and inaccurate content in the source. The compositor preserves the original screenshot lettering, colors, icons, and data.

## Text layers

Each item in `texts` takes `text`, the exact PostScript font name in `font`, pixel `size`, the text box's `top` position, `color`, and optional `maxWidth`. The script centers each line horizontally.

- Use one line per item. For a deliberate two-line headline, provide two items with separate positions.
- Set `size > 0`, `top >= 0`, and `0 < maxWidth <= canvas.width`. The default width limit is `canvas.width - 120`.
- The script measures the loaded font and rejects unavailable fonts, embedded line breaks, lines wider than the limit, and text outside the canvas. It never shrinks or wraps copy to make it fit.
- The [default 1206 × 2622 px layout](visual-profile.md) uses `PingFangSC-Semibold` at 96 px for the headline and `PingFangSC-Regular` at 44 px for the subtitle. Check the actual font names in the report.

Use a separate text layer for the brand only when the exact font is known. When using an original wordmark image, place it in `foreground` and omit the corresponding text layer. Set vertical spacing by inspecting visible letter shapes. Save the approved `top` positions in the project layout.

## Side lights

Each item in `glows` takes center coordinates `x` and `y`, positive radii `radiusX` and `radiusY`, `color`, and `opacity` from 0 to 1. Color fades radially to transparent. Keep the title area nearly white, use subtle color at the sides, and let the bottom return to white. This transition can use any number of glows.

## Phone

Set `source`, `crop`, left edge `x`, `top`, outer `width`, border thickness `border`, outer corner `radius`, and `borderColor`. Use a plain black 14 px border on the 1206 px template. The border must be nonnegative, the radius greater than the border, and the width greater than twice the border.

The inner screen width is `width - 2 × border`. The script derives the screen height from the crop's aspect ratio, adds both borders, and clips only the screen corners. The frame bottom must reach or extend beyond the canvas bottom, or its lower rounded corners must begin at or below `fade.endY`. Inspect every source to ensure important content stays above the fade.

## Foreground images

Each item in `foreground` takes `source`, `crop`, `x`, `top`, and a positive `width`. Optional `radius` and `shadowOpacity` default to zero. Height follows the crop's aspect ratio.

Use an enlarged crop only when it clarifies the feature. Take it from the real UI and make the callout visually distinct so viewers can tell how the app actually looks. For a transparent wordmark, crop the full asset, set both optional fields to zero, and center it with `x = (canvas.width - width) / 2`.

## Fade

Set `startY`, `endY`, and `color` with `0 <= startY < endY <= canvas.height`. The overlay fades linearly from transparent at `startY` to opaque at `endY`, then stays opaque to the bottom. Use white for the default layout. The compositor draws marketing text after the fade.

## Verification

The compositor reopens the PNG and checks its dimensions, sRGB color space, and absence of an alpha channel. The optional report records source paths and crops, requested and loaded fonts, text measurements, phone geometry, image scales, and fade coordinates. Remove local paths before sharing reports.

Open every export at full size and at store preview size. Check for stray device edges, readable UI and headlines, accurate crops, a hidden bottom frame, and a fade that leaves the main feature clear.
