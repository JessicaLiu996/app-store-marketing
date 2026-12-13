# App Store Marketing Screenshots
**Agent Skill · App Store Screenshot Design**

Turn real app captures and approved copy into a set of App Store screenshots with consistent typography, framing, and spacing.

## What you get

Start with a single PNG proof and an editable JSON layout. Once you approve the design, the agent can apply it across the remaining screens and prepare an overview for side-by-side review. You can also request an existing layout at a different device size.

The default portrait layout is **1206 × 2622 px**. A short headline and supporting line sit above the real interface. The phone fades into the background at the bottom. Check [Apple's screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/) for your target slot before exporting.

## Install

Use Node.js and npm with a compatible agent. Run the following command and select your agent when prompted.

```sh
npx skills add JessicaLiu996/app-store-marketing
```

Verify that `app-store-marketing` appears in your agent's skill list. The bundled renderer requires macOS, a working Swift toolchain, and the fonts specified in your layout. It uses system frameworks and runs locally.

## Try the skill

Attach a real screenshot, your brand wordmark or font, and the approved copy. An example request for a journal app might read as follows.

> Use $app-store-marketing to make one 1206 × 2622 portrait proof from my calendar screen. Use “Revisit any day” as the headline and “Pick a date to see what you wrote.” as the subtitle. Keep the date selector above the fade. Return the PNG and the editable layout for review.

Confirm that the headline is readable at store size and that the feature is visible before requesting the rest of the set. The skill prepares files for review. It does not submit them to App Store Connect.

## Run the renderer directly

The repository includes an [example layout](examples/layout.json) with illustrative copy. From a checkout on macOS, place your own upright 1206 × 2622 screenshot at `examples/screen.png`. Change the sample brand and copy to match your app. For a different source size, update the crop in source pixels.

```sh
swift skills/app-store-marketing/scripts/compose.swift examples/layout.json
```

The command writes `examples/output/preview.png` and `examples/output/report.json`. Reusing the same paths replaces these outputs. The report records source paths, measured text, and device geometry. Remove private paths before sharing it.

A local run with a real calendar screenshot produced this line of output. The screenshot stays outside the repository.

```text
1206 × 2622, opaque sRGB PNG; uniform UI scale 0.791045; phone bottom 2753.1
```

See the [layout settings](skills/app-store-marketing/references/visual-profile.md), [JSON field reference](skills/app-store-marketing/references/compositor.md), and [export checks](skills/app-store-marketing/references/submission.md).

## License

[MIT](LICENSE). Supply screenshots, fonts, and brand assets that you have permission to use.
