# App Store Review & Submission Checklist

Concise pre-flight checklist to prevent common metadata, subscription, and privacy rejections (Module 3: First-Pass Review).
All policy items below are **`[Apple Official]`** unless marked otherwise.
Last verified against Apple App Review Guidelines & App Store Connect Help: **December 13, 2026**.

*Primary official references*:
- [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)
- [App privacy details on the App Store](https://developer.apple.com/app-store/app-privacy-details/)
- [Screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/)

---

## 1. Metadata & Visual Red Lines (Guideline 2.3)

- [ ] **2.3.1 / 2.3.2 — Accurate Metadata & IAP Disclosure**: Every feature shown in screenshots, previews, and description exists in the submitted build. Any featured capability that requires an In-App Purchase or subscription is explicitly disclosed in the description and not misrepresented as free.
- [ ] **2.3.7 — Clean Naming & Keywords**: App Name is unique and ≤30 characters. Name, Subtitle, Keywords, and Screenshots contain **no** keyword stuffing, competitor trademarks, pricing strings, or unverified claims.
- [ ] **2.3.8 — 4+ Metadata Safety & Kids Category**: App Icon, Screenshots, App Previews, and IAP promotional images are appropriate for a **4+ audience** (even if the app itself carries a higher age rating). Terms like `"For Kids"` / `"For Children"` are not used unless enrolled in the Kids Category. Icon assets are consistent with the in-app experience.
- [ ] **2.3.10 — Platform Focus**: No names, icons, or imagery of other mobile platforms (e.g., Android) or alternative app stores in metadata or screenshots unless strictly required for approved cross-platform interactive functionality.
- [ ] **2.3.12 — What's New**: Material feature additions or structural changes are clearly described in `"What's New"`.
- [ ] **2.3.13 — In-App Events (if used)**: Event metadata matches an official event type, describes the specific scheduled event accurately, and uses working deep links.

---

## 2. Subscriptions & In-App Purchases (Guideline 3.1.2)

- [ ] **3.1.2(a) — Ongoing Value & Duration**: Auto-renewable subscriptions deliver ongoing value and run for a minimum of 7 days.
- [ ] **Clear Purchase Terms**: Both the in-app paywall and App Store description clearly state what is included, subscription length, billing frequency/price (via StoreKit localized pricing in-app), auto-renewal/cancellation terms, plus accessible links to **Privacy Policy** and **Terms of Use (EULA)**.
- [ ] **App Store Connect IAP Metadata**: Every submitted IAP/subscription has a localized display name, clear description, pricing/introductory offer configured, and a valid review screenshot attached.
- [ ] **Paid Applications Agreement**: Agreements, Tax, and Banking are signed and active in App Store Connect (otherwise StoreKit products fail to load).

---

## 3. Privacy, URLs & Required Console Fields (Guideline 5.1)

- [ ] **App Privacy Details ("Nutrition Labels")**: Accurately declare *Data Used to Track You*, *Data Linked to You*, and *Data Not Linked to You*. Audit all third-party SDKs (analytics, crash reporting, ads) and verify bundled privacy manifests.
- [ ] **ATT Compliance (if tracking)**: If any data is declared under *Data Used to Track You*, the app implements Apple's `ATTrackingManager` App Tracking Transparency prompt and respects denial.
- [ ] **Required Live URLs**:
  - **Support URL** (required): Live page with a working way for users to get help.
  - **Privacy Policy URL** (required): Publicly accessible without sign-in; practices match App Privacy answers.
  - **Marketing URL** (optional): Live landing page if provided.
- [ ] **Age Rating, Copyright & Export Compliance**: Age rating questionnaire completed honestly; copyright string formatted (`YYYY Owner Name`); standard encryption / HTTPS export compliance declared.

---

## 4. Visual Asset Technical Pre-Flight

- [ ] Screenshot dimensions, opaque sRGB PNG format, zero alpha channel, and `sips` verification completed per [submission.md](submission.md).
- [ ] If using App Preview videos: 15–30s, ≤500 MB, ≤30 fps, H.264 or ProRes 422 HQ, real captured app footage.

---

## 5. App Review Information Template (Copy-Paste Ready)

Include this section at the end of every full App Store Connect delivery package so reviewers can test smoothly on the first pass:

```markdown
### App Review Information

- **Sign-in Required**: [Yes / No]
  - **Demo Username**: [email or handle, if required]
  - **Demo Password**: [password, if required]
- **Contact Information**: [Name, Phone, Email]
- **Notes for App Review**:
  1. **Core Flow**: Open the app → [exact 2–3 steps to experience the primary feature].
  2. **Subscriptions / IAP (if applicable)**: Navigate to [Settings / Paywall trigger] to view [Plan A / Plan B] and Restore Purchases. [Mention Sandbox test flow if relevant.]
  3. **Permissions Used (if any)**: [e.g., Notifications are requested only after onboarding to send user-configured daily reminders.]
  4. **Special Cases (if any)**: [Explain any optional hardware, empty states, or pre-populated demo data.]
- **Demo Video Link (optional, recommended for complex flows)**: [Unlisted URL]
```
