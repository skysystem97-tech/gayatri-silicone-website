GAYATRI INDUSTRIES, SILICONE WEBSITE
====================================

site/     The finished website. Upload everything inside this folder.
source/   The text and the script that builds the pages. Keep it, do not upload it.


PUT IT ONLINE (cPanel)
0. In source/content.py set PUBLISHED and UPDATED to the launch date, check that
   WHATSAPP, PIN and HOURS are still right, then build and check (see CHANGE THE TEXT).
1. In cPanel, open Domains and create the subdomain  silicone.gayatriindustries.biz
2. Open File Manager and go to the folder cPanel made for that subdomain.
3. Upload everything INSIDE site/ (not the folder itself). Turn on "Show hidden
   files" so that .htaccess is uploaded too.
4. In Domains, switch on "Force HTTPS Redirect" for the subdomain once its SSL
   certificate is active.
5. Open the live site and send one test enquiry. FormSubmit then emails an
   activation link to gayatriind1982@gmail.com. Click it. Enquiries do not reach
   you until you do. WhatsApp links work at once and need no activation.


GET FOUND (Google, AI answers, maps)
No one can promise a position or a mention in ChatGPT. These steps matter most, in this order.
1. Google Business Profile: list the business as a manufacturer, add the silicone products,
   photos and opening hours (Monday to Saturday, 10 am to 7 pm), and link to the new site. Ask real customers for reviews.
2. Make the facts match everywhere. Name, address, PIN 401208, phone and year. On 30 December 2026
   IndiaMART said "established 2011" while ExportersIndia and your website said 2004.
3. Google Search Console: add the subdomain and submit
   https://silicone.gayatriindustries.biz/sitemap.xml
4. Bing Webmaster Tools: do the same. Microsoft Copilot answers from Bing's index.
5. Add a link from gayatriindustries.biz to the new site (menu or silicone products page).
6. IndiaMART, ExportersIndia, TradeIndia and LinkedIn: add the new address to your profiles.
7. Every few months add something only you know: a real job, a failed gasket and why, a size table.


SEARCH BASELINE, 30 December 2026 (repeat on 30 days after launch, same words)
Web search only, not a test inside ChatGPT or Google AI. Results change by place and day.
- "Gayatri Industries" Vasai East .................. your website, IndiaMART and ExportersIndia appear
- silicone tubing manufacturer Vasai Mumbai ........ you do not appear, mostly IndiaMART and TradeIndia
- silicone TC gasket manufacturer India price ...... you do not appear, mostly IndiaMART and TradeIndia
- how to measure tri clamp gasket 50.5 mm .......... you do not appear, foreign fitting makers
- silicone tubing size chart weight per metre ...... no result gave the weight. The new chart answers it


TO SUPPLY, WHEN YOU HAVE IT
- ISO 9001 certificate number and issuing body.
- Your own photos of tubing, cords, sheets and coloured bellows.
  13 of the 17 product photos were redrawn with AI from your photos: white-bellows-flanged-ends and
  tc-gaskets-moulded-sizes with Floot, the other 11 with AICreate. Four are your photos, retouched:
  silicone-tubing-coil, tc-gaskets-bulk, clear-glass-vessel-cap and white-silicone-bellows-packed.
- Any test report for a silicone compound (21 CFR 177.2600, USP Class VI).
- The name and experience of the person who answers technical questions, for the guides.


CHANGE THE TEXT
1. Edit source/content.py (products, questions, guides, phone, email, web address)
   or source/build.py (home, about, industries, privacy).
2. Run:  python source/build.py
3. Run:  python source/check.py     It must say OK.
4. Upload site/ again.
To refresh the preview link after a change: commit, then run  python source/preview.py
When the real site is live, switch the preview off in the GitHub repository settings, under Pages.
The look lives in site/assets/style.css. The 3D gasket is site/assets/gasket3d.js;
without it, or on a device with no 3D support, the page shows a flat drawing instead.
To replace a photo, save the new one as .webp under the same name in
site/assets/img/ and build again.
