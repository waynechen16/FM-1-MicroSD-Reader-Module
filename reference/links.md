# References

## Origin of the mod
- r/MVaveFM1 – Loading firmware from SD card: https://www.reddit.com/r/MVaveFM1/comments/1xhiryu/loading_firmware_from_sd_card/
  - `images/prototype_wiring_reddit.png` – prototype wiring diagram from the thread (74HC-based; 510 Ω added on SCK)
  - `images/reddit_thread_screenshot.jpg` – screenshot of the thread

## Design comparisons
- `images/ai_74LVC125_schematic_compare.png` – AI-generated 74LVC125 version, compared during design (not used)
- `images/catalex_microsd_module_*.png` – common Catalex microSD module, used as a layout reference

## microSD socket
- SOFNG TF-015 (used): LCSC / JLCPCB C113206 – https://jlcpcb.com/partdetail/C113206
- TFP09-2-12B (original choice, out of stock): LCSC C2911421 – https://www.lcsc.com/product-detail/C2911421.html
  - Datasheet: http://images.100y.com.tw/pdf_file/10-TFP09-2-12B.pdf
  - `vendor/TFP09-2-12B/` – SamacSys symbol/footprint and STEP model as downloaded
- Your Cee "TF外焊自弹" push-push: `vendor/YourCee/YourCee_TF_push-push_drawing.pdf` – checked, not drop-in (locating posts offset ~0.45 mm)

## Fabrication
- JLCPCB PCB capabilities (silkscreen: min text height 0.8 mm, stroke 0.15 mm): https://jlcpcb.com/capabilities/pcb-capabilities

## FM-1 firmware / bootloader tools
- M-Flasher (web): https://jvitkauskas.github.io/m-apps/flasher/
- M-Flasher (repo & CLI): https://github.com/jvitkauskas/m-flasher
- M-Flasher usage: https://github.com/jvitkauskas/m-flasher/blob/main/docs/usage.md
- m-bootloader (REC = download mode, PLAY = recovery menu, v2.2+ SD card menu): https://github.com/jvitkauskas/m-bootloader
- m-apps (picker launcher, usbdisk, slots, mp3, wifi, unbrick): https://github.com/jvitkauskas/m-apps
- m-card (FPC interposer microSD design for FM-1): https://github.com/jvitkauskas/m-card
- FM-1 rescue (M-Flasher, Unbricker, FM-1 Transporter): https://thefirmwarehub.com/tools/rescue/

## Tooling
- InteractiveHtmlBom (used by `tools/kicad2ibom.py`): https://github.com/openscopeproject/InteractiveHtmlBom

## Parts
- 74LVC1G125: TI SN74LVC1G125 – https://www.ti.com/product/SN74LVC1G125
