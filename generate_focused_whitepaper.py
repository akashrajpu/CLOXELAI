import os
import subprocess
import sys

HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>University Student Portal Scraper & ID Scanner — Technical System Breakdown</title>
  <style>
    @page {
      size: A4;
      margin: 16mm 14mm 16mm 14mm;
      @bottom-right {
        content: "Page " counter(page);
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 8pt;
        color: #64748B;
      }
      @bottom-left {
        content: "STUDENT DOSSIER SYSTEM — TECHNICAL WORKFLOW & DATA PIPELINE";
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 7.5pt;
        color: #94A3B8;
        font-weight: 600;
      }
    }

    *, *::before, *::after {
      box-sizing: border-box;
    }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 9.2pt;
      line-height: 1.5;
      color: #1E293B;
      background-color: #FFFFFF;
      margin: 0;
      padding: 0;
    }

    .page {
      page-break-after: always;
      position: relative;
      min-height: 250mm;
    }

    .page:last-child {
      page-break-after: avoid;
    }

    .avoid-break {
      page-break-inside: avoid;
    }

    /* COVER PAGE */
    .cover-container {
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      height: 250mm;
      padding: 15mm 5mm;
    }

    .cover-badge {
      display: inline-block;
      background: #EFF6FF;
      color: #1D4ED8;
      border: 1px solid #BFDBFE;
      padding: 5px 14px;
      border-radius: 20px;
      font-size: 8.5pt;
      font-weight: 700;
      letter-spacing: 0.8px;
      text-transform: uppercase;
      margin-bottom: 15px;
    }

    .cover-title {
      font-size: 26pt;
      font-weight: 800;
      color: #0F172A;
      line-height: 1.25;
      margin: 0 0 12px 0;
      letter-spacing: -0.5px;
    }

    .cover-subtitle {
      font-size: 13pt;
      font-weight: 400;
      color: #475569;
      line-height: 1.45;
      margin: 0 0 20px 0;
    }

    .cover-pillars {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 14px;
      margin: 20mm 0;
    }

    .pillar-card {
      background: #F8FAFC;
      border: 1px solid #E2E8F0;
      border-radius: 10px;
      padding: 16px;
      text-align: left;
    }

    .pillar-num {
      display: inline-block;
      width: 28px;
      height: 28px;
      border-radius: 6px;
      background: #2563EB;
      color: #FFFFFF;
      font-weight: 800;
      font-size: 11pt;
      text-align: center;
      line-height: 28px;
      margin-bottom: 10px;
    }

    .pillar-title {
      font-size: 11pt;
      font-weight: 700;
      color: #0F172A;
      margin-bottom: 6px;
    }

    .pillar-desc {
      font-size: 8pt;
      color: #64748B;
      line-height: 1.4;
    }

    .cover-meta {
      border-top: 1px solid #E2E8F0;
      padding-top: 15px;
      display: flex;
      justify-content: space-between;
      font-size: 8pt;
      color: #64748B;
    }

    /* HEADINGS */
    h1 {
      font-size: 16pt;
      font-weight: 800;
      color: #0F172A;
      border-bottom: 2px solid #E2E8F0;
      padding-bottom: 6px;
      margin-top: 0;
      margin-bottom: 12px;
      letter-spacing: -0.3px;
      display: flex;
      align-items: center;
    }

    h1 .step-tag {
      background: #2563EB;
      color: #FFFFFF;
      font-size: 9pt;
      padding: 3px 9px;
      border-radius: 4px;
      margin-right: 10px;
      font-weight: 700;
      text-transform: uppercase;
    }

    h2 {
      font-size: 11.5pt;
      font-weight: 700;
      color: #1E293B;
      margin-top: 14px;
      margin-bottom: 6px;
      border-left: 3px solid #2563EB;
      padding-left: 8px;
    }

    h3 {
      font-size: 10pt;
      font-weight: 600;
      color: #334155;
      margin-top: 10px;
      margin-bottom: 4px;
    }

    p {
      margin-top: 0;
      margin-bottom: 8px;
      text-align: justify;
    }

    ul, ol {
      margin-top: 0;
      margin-bottom: 10px;
      padding-left: 20px;
    }

    li {
      margin-bottom: 4px;
    }

    /* TABLES */
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 10px 0;
      font-size: 8.5pt;
    }

    th {
      background: #0F172A;
      color: #FFFFFF;
      text-align: left;
      padding: 6px 9px;
      font-weight: 600;
    }

    td {
      padding: 5px 9px;
      border-bottom: 1px solid #E2E8F0;
      color: #334155;
    }

    tr:nth-child(even) td {
      background: #F8FAFC;
    }

    /* CALLOUTS */
    .callout {
      background: #F8FAFC;
      border-left: 4px solid #2563EB;
      border-radius: 0 6px 6px 0;
      padding: 9px 12px;
      margin: 10px 0;
      font-size: 8.5pt;
    }

    .callout-blue { background: #EFF6FF; border-left-color: #2563EB; color: #1E40AF; }
    .callout-green { background: #ECFDF5; border-left-color: #10B981; color: #065F46; }
    .callout-amber { background: #FFFBEB; border-left-color: #F59E0B; color: #92400E; }

    .callout-title {
      font-weight: 700;
      margin-bottom: 3px;
    }

    /* CODE SNIPPET */
    .code-box {
      background: #0F172A;
      color: #E2E8F0;
      padding: 8px 12px;
      border-radius: 6px;
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 7.8pt;
      line-height: 1.4;
      margin: 8px 0;
      white-space: pre-wrap;
    }

    code {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 7.8pt;
      background: #F1F5F9;
      color: #0F172A;
      padding: 1px 4px;
      border-radius: 3px;
      border: 1px solid #CBD5E1;
    }

    /* DIAGRAM BOX */
    .diagram-card {
      background: #FFFFFF;
      border: 1px solid #CBD5E1;
      border-radius: 8px;
      padding: 10px;
      margin: 10px 0;
      text-align: center;
      box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }

    .diagram-title {
      font-size: 8pt;
      font-weight: 700;
      color: #64748B;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      margin-top: 6px;
    }
  </style>
</head>
<body>

  <!-- PAGE 1: TITLE PAGE -->
  <div class="page">
    <div class="cover-container">
      <div>
        <div class="cover-badge">Complete Operational Breakdown</div>
        <h1 class="cover-title" style="border:none; padding:0; display:block;">University Student Portal Scraper & ID Scanner</h1>
        <p class="cover-subtitle">Pura workflow detail me: Data kaise capture hota hai, Headless browser se University portal par login kaise hota hai, aur data ko database & Excel me kaise store kiya jata hai.</p>
        
        <div class="callout callout-blue">
          <div class="callout-title">Core Working Concept</div>
          Yeh document exactly 3 key sawalon ka complete technical jawab deta hai with detailed diagrams:
          <ol style="margin-top: 5px; margin-bottom: 0;">
            <li><strong>Data Kaise Le Raha Hai?</strong> (Card scan, image capture, dual-zone micro-crop, regex extraction).</li>
            <li><strong>Login Kaise Ho Raha Hai?</strong> (Headless browser automation, role selection, input filling, alert/popup dismissal, portal scraping).</li>
            <li><strong>Data Ko Kaise Store Kar Raha Hai?</strong> (MongoDB Atlas documents, audit logs, openpyxl styled Excel sheet generation, cache instant delivery).</li>
          </ol>
        </div>
      </div>

      <div class="cover-pillars">
        <div class="pillar-card">
          <div class="pillar-num">1</div>
          <div class="pillar-title">Card Data Extraction</div>
          <div class="pillar-desc">Camera se photo freeze, dual-zone crop (photo ke upar & barcode ke neeche), OCR aur <code>\b\d{2}[A-Za-z]{2}\d{5,7}\b</code> regex extraction.</div>
        </div>
        <div class="pillar-card">
          <div class="pillar-num">2</div>
          <div class="pillar-title">Automated Portal Login</div>
          <div class="pillar-desc">Headless Chromium, UMS/PUMIS open karna, "Student" role select karna, credentials fill karna, alerts dismiss karna aur DOM mining.</div>
        </div>
        <div class="pillar-card">
          <div class="pillar-num">3</div>
          <div class="pillar-title">Storage & Excel Dossier</div>
          <div class="pillar-desc">MongoDB Atlas me JSON save karna, openpyxl se navy-styled Excel generate karna aur &lt;100ms me cached download deliver karna.</div>
        </div>
      </div>

      <div class="cover-meta">
        <span>System: Parul University Student Dossier Gateway</span>
        <span>Version: 2.4 Production Clean</span>
        <span>Focus: Data Flow & Architectural Execution</span>
      </div>
    </div>
  </div>

  <!-- PAGE 2: PART 1 - DATA KAISE LE RAHA HAI -->
  <div class="page">
    <h1><span class="step-tag">PART 1</span> Data Kaise Le Raha Hai (Card Scan & OCR Engine)</h1>

    <p>
      System student ka data do main credentials ke through acquire karta hai: <strong>Enrollment Number</strong> (e.g. <code>26UG270451</code>) aur <strong>Date of Birth (DOB)</strong> (e.g. <code>29-05-2008</code>). Yeh data physical ID card se automated computer vision pipeline ke zariye nikala jata hai.
    </p>

    <h2>1.1 Camera Se Photo Freeze Protocol (No Shaking)</h2>
    <p>
      Live video me card hilne par text blur ho jata hai. Isliye system <strong>shutter freeze protocol</strong> use karta hai:
    </p>
    <ul>
      <li><strong>Hardware Snapshot:</strong> Shutter button tap hote hi <code>ImageCapture.takePhoto()</code> 1080p high-resolution static frame capture karta hai.</li>
      <li><strong>Camera Shutdown:</strong> Capture hote hi <code>track.stop()</code> camera ko instant band kar deta hai jisse device garam na ho aur photo freeze ho jaye.</li>
      <li><strong>Stationary Preview Box:</strong> Photo turant screen par preview box me freeze ho jati hai, jahan user ko <em>Retake</em>, <em>Upload</em>, <em>Rotate ↻</em>, aur <em>Re-scan</em> ke controls milte hain.</li>
    </ul>

    <!-- DIAGRAM 1: DATA EXTRACTION -->
    <div class="diagram-card avoid-break">
      <svg viewBox="0 0 740 215" width="100%" height="180" xmlns="http://www.w3.org/2000/svg">
        <!-- STEP 1: CAPTURE -->
        <rect x="15" y="20" width="160" height="175" rx="8" fill="#F8FAFC" stroke="#94A3B8"/>
        <text x="95" y="42" fill="#0F172A" font-size="9.5" font-weight="700" text-anchor="middle" font-family="sans-serif">1. Image Input</text>
        <rect x="25" y="55" width="140" height="42" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>
        <text x="95" y="73" fill="#1E293B" font-size="8" font-weight="600" text-anchor="middle" font-family="sans-serif">WebRTC Live Camera</text>
        <text x="95" y="87" fill="#64748B" font-size="7" text-anchor="middle" font-family="sans-serif">1080p Shutter Freeze</text>
        <rect x="25" y="105" width="140" height="42" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>
        <text x="95" y="123" fill="#1E293B" font-size="8" font-weight="600" text-anchor="middle" font-family="sans-serif">Upload / Gallery Photo</text>
        <text x="95" y="137" fill="#64748B" font-size="7" text-anchor="middle" font-family="sans-serif">Drag & Drop or File Picker</text>

        <!-- ARROW 1 -->
        <path d="M 175 107 L 205 107" stroke="#2563EB" stroke-width="2" fill="none"/>
        <polygon points="205,107 198,103 198,111" fill="#2563EB"/>

        <!-- STEP 2: PRE-PROCESSING -->
        <rect x="205" y="20" width="170" height="175" rx="8" fill="#F8FAFC" stroke="#94A3B8"/>
        <text x="290" y="42" fill="#0F172A" font-size="9.5" font-weight="700" text-anchor="middle" font-family="sans-serif">2. Vision Processing</text>
        <rect x="215" y="55" width="150" height="35" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>
        <text x="290" y="72" fill="#1E293B" font-size="7.5" font-weight="600" text-anchor="middle" font-family="sans-serif">Contrast LUT Normalization</text>
        <text x="290" y="83" fill="#64748B" font-size="6.5" text-anchor="middle" font-family="sans-serif">min-max luminance stretching</text>

        <rect x="215" y="95" width="150" height="42" rx="4" fill="#EFF6FF" stroke="#93C5FD"/>
        <text x="290" y="112" fill="#1D4ED8" font-size="7.5" font-weight="700" text-anchor="middle" font-family="sans-serif">Dual-Zone Micro-Cropping</text>
        <text x="290" y="123" fill="#2563EB" font-size="6.5" text-anchor="middle" font-family="sans-serif">Zone 1: Photo ke upar</text>
        <text x="290" y="132" fill="#2563EB" font-size="6.5" text-anchor="middle" font-family="sans-serif">Zone 2: Barcode ke neeche</text>

        <rect x="215" y="142" width="150" height="35" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>
        <text x="290" y="158" fill="#1E293B" font-size="7.5" font-weight="600" text-anchor="middle" font-family="sans-serif">0° / 90° / 270° Rotation</text>
        <text x="290" y="169" fill="#64748B" font-size="6.5" text-anchor="middle" font-family="sans-serif">Orientation Skew Correction</text>

        <!-- ARROW 2 -->
        <path d="M 375 107 L 405 107" stroke="#2563EB" stroke-width="2" fill="none"/>
        <polygon points="405,107 398,103 398,111" fill="#2563EB"/>

        <!-- STEP 3: OCR & REGEX -->
        <rect x="405" y="20" width="160" height="175" rx="8" fill="#F8FAFC" stroke="#94A3B8"/>
        <text x="485" y="42" fill="#0F172A" font-size="9.5" font-weight="700" text-anchor="middle" font-family="sans-serif">3. OCR & Parsing</text>
        <rect x="415" y="55" width="140" height="40" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>
        <text x="485" y="73" fill="#1E293B" font-size="8" font-weight="600" text-anchor="middle" font-family="sans-serif">Tesseract.js Engine</text>
        <text x="485" y="87" fill="#64748B" font-size="7" text-anchor="middle" font-family="sans-serif">Client-side WebWorker</text>

        <rect x="415" y="105" width="140" height="75" rx="4" fill="#ECFDF5" stroke="#A7F3D0"/>
        <text x="485" y="123" fill="#065F46" font-size="8" font-weight="700" text-anchor="middle" font-family="sans-serif">Golden Regex Engine</text>
        <text x="485" y="137" fill="#047857" font-size="7" font-family="monospace" text-anchor="middle">\b\d{2}[A-Za-z]{2}\d{5,7}\b</text>
        <text x="485" y="152" fill="#047857" font-size="6.5" text-anchor="middle" font-family="sans-serif">Enrollment: 26UG270451</text>
        <text x="485" y="165" fill="#047857" font-size="6.5" text-anchor="middle" font-family="sans-serif">DOB: 29-05-2008</text>

        <!-- ARROW 3 -->
        <path d="M 565 107 L 595 107" stroke="#2563EB" stroke-width="2" fill="none"/>
        <polygon points="595,107 588,103 588,111" fill="#2563EB"/>

        <!-- STEP 4: OUTPUT -->
        <rect x="595" y="20" width="130" height="175" rx="8" fill="#EFF6FF" stroke="#93C5FD"/>
        <text x="660" y="42" fill="#1E40AF" font-size="9.5" font-weight="700" text-anchor="middle" font-family="sans-serif">4. Form & API</text>
        <rect x="605" y="55" width="110" height="45" rx="4" fill="#FFFFFF" stroke="#BFDBFE"/>
        <text x="660" y="73" fill="#1E293B" font-size="7.5" font-weight="700" text-anchor="middle" font-family="sans-serif">Hidden Inputs</text>
        <text x="660" y="87" fill="#64748B" font-size="6.5" text-anchor="middle" font-family="sans-serif">type="hidden" (no edit)</text>

        <rect x="605" y="110" width="110" height="65" rx="4" fill="#2563EB"/>
        <text x="660" y="132" fill="#FFFFFF" font-size="8" font-weight="700" text-anchor="middle" font-family="sans-serif">POST /api/scrape</text>
        <text x="660" y="146" fill="#DBEAFE" font-size="6.5" text-anchor="middle" font-family="sans-serif">{"enrollment_no":</text>
        <text x="660" y="157" fill="#DBEAFE" font-size="6.5" text-anchor="middle" font-family="sans-serif">"26UG270451", ...}</text>
      </svg>
      <div class="diagram-title">Figure 1.1: Step-by-Step Card Scanning and Data Extraction Flow</div>
    </div>

    <h2>1.2 Dual-Zone Micro-Cropping (Card Ki Do Jagah Scan)</h2>
    <p>
      Parul University ke har ID card par enrollment do jagah hota hai:
    </p>
    <ol>
      <li><strong>Zone 1 (Photo ke upar):</strong> <code>[x: 1% to 55%, y: 12% to 28%]</code>. Yahan text <code>26UG270451</code> saaf font me printed rehta hai.</li>
      <li><strong>Zone 2 (Barcode ke neeche):</strong> <code>[x: 28% to 100%, y: 60% to 98%]</code>. Yahan Code 128 barcode ke theek neeche <em>Student Sign</em> ke paas enrollment number repeat hota hai.</li>
    </ol>
    <p>
      Agar poori image blurry ho ya light kam ho, tab system in dono boxes ko crop karta hai, $2\times$ magnify karta hai, contrast badhata hai, aur Tesseract OCR se text read kar leta hai.
    </p>

    <h2>1.3 Golden Regex Rule (2 Digits + 2 Letters + Number)</h2>
    <p>
      User ka rule: <em>"Hamesha 2 digit ke baad A se Z tak 2 character aayenge (jaise UG) aur fir number aayenge"</em>.
    </p>
    <div class="code-box">
// Regex Extraction
const regex = /\b([0-9]{2}[A-Za-z]{2}[0-9]{4,8})\b/;
// Optical Confusion Auto-Fix (0G, OG, JG -> UG)
text = text.replace(/([0-9]{2})\s*([0OoJjVvU][GgCc6])\s*([0-9]{4,8})/, '$1UG$3');
    </div>
  </div>

  <!-- PAGE 3: PART 2 - LOGIN KAISE HO RAHA HAI -->
  <div class="page">
    <h1><span class="step-tag">PART 2</span> Login Kaise Ho Raha Hai (Headless Portal Scraping)</h1>

    <p>
      Client se enrollment aur birth date milne ke baad backend (FastAPI) headless Chrome browser start karta hai aur Parul University ke online ERP system par ja kar autonomous login perform karta hai.
    </p>

    <h2>2.1 Headless Browser Launch & Low-Memory Constraints</h2>
    <p>
      Server par Google Chrome bina display ke (<code>--headless=new</code>) start hota hai. Server RAM safe rakhne ke liye Chrome me image download band rehti hai (<code>imagesEnabled=false</code>) aur memory limit 128MB set rehti hai.
    </p>

    <!-- DIAGRAM 2: LOGIN & SCRAPING WORKFLOW -->
    <div class="diagram-card avoid-break">
      <svg viewBox="0 0 740 220" width="100%" height="180" xmlns="http://www.w3.org/2000/svg">
        <!-- 1. OPEN PORTAL -->
        <rect x="15" y="20" width="130" height="180" rx="6" fill="#F8FAFC" stroke="#94A3B8"/>
        <text x="80" y="40" fill="#0F172A" font-size="8.5" font-weight="700" text-anchor="middle" font-family="sans-serif">1. Navigate Portal</text>
        <rect x="25" y="55" width="110" height="50" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>
        <text x="80" y="73" fill="#1E293B" font-size="7.5" font-weight="600" text-anchor="middle" font-family="sans-serif">driver.get()</text>
        <text x="80" y="85" fill="#64748B" font-size="6.5" text-anchor="middle" font-family="sans-serif">ums.paruluniversity.ac.in</text>
        <text x="80" y="95" fill="#64748B" font-size="6.5" text-anchor="middle" font-family="sans-serif">/StudentPanel/</text>
        <rect x="25" y="115" width="110" height="40" rx="4" fill="#EFF6FF" stroke="#93C5FD"/>
        <text x="80" y="132" fill="#1D4ED8" font-size="7" font-weight="700" text-anchor="middle" font-family="sans-serif">Select "Student" Role</text>
        <text x="80" y="144" fill="#2563EB" font-size="6.5" text-anchor="middle" font-family="sans-serif">click radio #rblRole_1</text>

        <!-- ARROW 1 -->
        <path d="M 145 110 L 175 110" stroke="#2563EB" stroke-width="2" fill="none"/>
        <polygon points="175,110 168,106 168,114" fill="#2563EB"/>

        <!-- 2. INJECT CREDENTIALS -->
        <rect x="175" y="20" width="140" height="180" rx="6" fill="#F8FAFC" stroke="#94A3B8"/>
        <text x="245" y="40" fill="#0F172A" font-size="8.5" font-weight="700" text-anchor="middle" font-family="sans-serif">2. Inject Credentials</text>
        <rect x="185" y="55" width="120" height="45" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>
        <text x="245" y="73" fill="#1E293B" font-size="7.5" font-weight="600" text-anchor="middle" font-family="sans-serif">#txtEnrollment</text>
        <text x="245" y="86" fill="#2563EB" font-size="7" font-family="monospace" text-anchor="middle">send_keys(26UG270451)</text>

        <rect x="185" y="105" width="120" height="45" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>
        <text x="245" y="123" fill="#1E293B" font-size="7.5" font-weight="600" text-anchor="middle" font-family="sans-serif">#txtPassword / DOB</text>
        <text x="245" y="136" fill="#2563EB" font-size="7" font-family="monospace" text-anchor="middle">send_keys(29052008)</text>

        <rect x="185" y="155" width="120" height="35" rx="4" fill="#2563EB"/>
        <text x="245" y="174" fill="#FFFFFF" font-size="7.5" font-weight="700" text-anchor="middle" font-family="sans-serif">Click #btnLogin</text>

        <!-- ARROW 2 -->
        <path d="M 315 110 L 345 110" stroke="#2563EB" stroke-width="2" fill="none"/>
        <polygon points="345,110 338,106 338,114" fill="#2563EB"/>

        <!-- 3. DISMISS POPUPS -->
        <rect x="345" y="20" width="130" height="180" rx="6" fill="#FFFBEB" stroke="#FCD34D"/>
        <text x="410" y="40" fill="#92400E" font-size="8.5" font-weight="700" text-anchor="middle" font-family="sans-serif">3. Popups Dismiss</text>
        <rect x="355" y="55" width="110" height="50" rx="4" fill="#FFFFFF" stroke="#FDE68A"/>
        <text x="410" y="73" fill="#B45309" font-size="7.5" font-weight="600" text-anchor="middle" font-family="sans-serif">Browser Alerts</text>
        <text x="410" y="87" fill="#64748B" font-size="6.5" text-anchor="middle" font-family="sans-serif">switch_to.alert.dismiss()</text>

        <rect x="355" y="115" width="110" height="50" rx="4" fill="#FFFFFF" stroke="#FDE68A"/>
        <text x="410" y="133" fill="#B45309" font-size="7.5" font-weight="600" text-anchor="middle" font-family="sans-serif">Feedback / Surveys</text>
        <text x="410" y="147" fill="#64748B" font-size="6.5" text-anchor="middle" font-family="sans-serif">Auto-click "NO" buttons</text>

        <!-- ARROW 3 -->
        <path d="M 475 110 L 505 110" stroke="#2563EB" stroke-width="2" fill="none"/>
        <polygon points="505,110 498,106 498,114" fill="#2563EB"/>

        <!-- 4. TAB NAVIGATION & MINING -->
        <rect x="505" y="20" width="220" height="180" rx="6" fill="#ECFDF5" stroke="#86EFAC"/>
        <text x="615" y="40" fill="#065F46" font-size="8.5" font-weight="700" text-anchor="middle" font-family="sans-serif">4. Data Mining (Tabs)</text>
        
        <rect x="515" y="55" width="200" height="30" rx="3" fill="#FFFFFF" stroke="#A7F3D0"/>
        <text x="615" y="74" fill="#15803D" font-size="7" font-weight="600" text-anchor="middle" font-family="sans-serif">Personal Info (Name, Gender, Blood Gr.)</text>

        <rect x="515" y="90" width="200" height="30" rx="3" fill="#FFFFFF" stroke="#A7F3D0"/>
        <text x="615" y="109" fill="#15803D" font-size="7" font-weight="600" text-anchor="middle" font-family="sans-serif">Admission (Course, Institute, Semester)</text>

        <rect x="515" y="125" width="200" height="30" rx="3" fill="#FFFFFF" stroke="#A7F3D0"/>
        <text x="615" y="144" fill="#15803D" font-size="7" font-weight="600" text-anchor="middle" font-family="sans-serif">Contact & Parents (Mobile, Email, Address)</text>

        <rect x="515" y="160" width="200" height="30" rx="3" fill="#FFFFFF" stroke="#A7F3D0"/>
        <text x="615" y="179" fill="#15803D" font-size="7" font-weight="600" text-anchor="middle" font-family="sans-serif">Counselor Details & Academic History</text>
      </svg>
      <div class="diagram-title">Figure 2.1: Automated Headless Chromium Login & Tab Traversal Flow</div>
    </div>

    <h2>2.2 Step-by-Step Login Sequence</h2>
    <ol>
      <li><strong>Open Portal URL:</strong> Browser <code>https://ums.paruluniversity.ac.in/StudentPanel/</code> load karta hai.</li>
      <li><strong>Role Selection:</strong> Portal par <code>Staff</code> aur <code>Student</code> do options hote hain. Code automatically <code>#rblRole_1</code> (Student) par click karta hai.</li>
      <li><strong>Enrollment Typing:</strong> Selenium input box <code>#txtEnrollment</code> ko locate karke usme scanned enrollment number type karta hai.</li>
      <li><strong>Password / DOB Entry:</strong> Password field <code>#txtPassword</code> ya <code>#txtDob</code> me clean date of birth (e.g. <code>29052008</code>) inject karta hai.</li>
      <li><strong>Login Trigger:</strong> <code>#btnLogin</code> ya <code>#btnSubmit</code> click hota hai. Agar button nahi milta toh <code>Keys.ENTER</code> press karta hai.</li>
      <li><strong>Popups Dismissal:</strong> Login hote hi university portal par unread notices, feedback surveys, ya fee popups aate hain. Scraper 4 baar loop chala kar browser alerts ko <code>dismiss()</code> karta hai aur survey modals par <code>"NO"</code> dabata hai.</li>
      <li><strong>DOM Extraction:</strong> Portal khulne par <code>Personal</code>, <code>Admission</code>, <code>Contact</code>, <code>Parents</code> tabs par click karke labels aur unki values (input, span, td) ko dictionary me collect karta hai.</li>
    </ol>
  </div>

  <!-- PAGE 4: PART 3 - DATA KO KAISE STORE KAR RAHA HAI -->
  <div class="page">
    <h1><span class="step-tag">PART 3</span> Data Ko Kaise Store Kar Raha Hai (Database & Excel)</h1>

    <p>
      Portal se sara student data extract hone ke baad system use do alag-alag jagah structured tareeqe se store aur compile karta hai: <strong>MongoDB Atlas Cloud Database</strong> aur <strong>Executive Excel Dossier (.xlsx)</strong>.
    </p>

    <h2>3.1 MongoDB Atlas Cloud Database Storage</h2>
    <p>
      Database me do collections me data store hota hai:
    </p>
    <ul>
      <li><code>students</code>: Canonical record jisme student ka pura profile JSON format me permanently save hota hai (Enrollment, DOB, Student Name, Course, Institute, Mobile, aur har section ke key-value pairs).</li>
      <li><code>scrape_history</code>: Audit log jisme request kis IP se aayi, kab extract hui (UTC timestamp), kitne fields nikle, aur cache hit hua ya cold scrape, sab log hota hai.</li>
    </ul>

    <!-- DIAGRAM 3: STORAGE & EXCEL DELIVERY -->
    <div class="diagram-card avoid-break">
      <svg viewBox="0 0 740 215" width="100%" height="180" xmlns="http://www.w3.org/2000/svg">
        <!-- RAW DATA IN -->
        <rect x="15" y="45" width="140" height="130" rx="6" fill="#F8FAFC" stroke="#94A3B8"/>
        <text x="85" y="70" fill="#0F172A" font-size="8.5" font-weight="700" text-anchor="middle" font-family="sans-serif">Scraped Data</text>
        <text x="85" y="90" fill="#64748B" font-size="7.5" text-anchor="middle" font-family="sans-serif">all_sections_data = [</text>
        <text x="85" y="105" fill="#2563EB" font-size="7" font-family="monospace" text-anchor="middle">{"Section": "Personal",</text>
        <text x="85" y="118" fill="#2563EB" font-size="7" font-family="monospace" text-anchor="middle">"Field": "Name",</text>
        <text x="85" y="131" fill="#2563EB" font-size="7" font-family="monospace" text-anchor="middle">"Value": "KEN ABRAHAM"}</text>
        <text x="85" y="150" fill="#64748B" font-size="7.5" text-anchor="middle" font-family="sans-serif">]</text>

        <!-- BRANCH 1: ARROW TO MONGO -->
        <path d="M 155 85 L 215 55" stroke="#10B981" stroke-width="2" fill="none"/>
        <polygon points="215,55 207,56 211,62" fill="#10B981"/>

        <!-- BRANCH 2: ARROW TO EXCEL -->
        <path d="M 155 135 L 215 160" stroke="#2563EB" stroke-width="2" fill="none"/>
        <polygon points="215,160 210,153 207,160" fill="#2563EB"/>

        <!-- MONGODB STORAGE BOX -->
        <rect x="220" y="20" width="240" height="85" rx="6" fill="#ECFDF5" stroke="#A7F3D0"/>
        <text x="340" y="40" fill="#065F46" font-size="9" font-weight="700" text-anchor="middle" font-family="sans-serif">MongoDB Atlas (Cloud Database)</text>
        <text x="235" y="60" fill="#047857" font-size="7.5" font-family="sans-serif">&bull; <strong>students</strong>: Profile, Sections, Excel filename, Timestamp</text>
        <text x="235" y="75" fill="#047857" font-size="7.5" font-family="sans-serif">&bull; <strong>scrape_history</strong>: IP address, User-Agent, Total fields, Latency</text>
        <text x="235" y="90" fill="#065F46" font-size="7.5" font-weight="600" font-family="sans-serif">Fast Index: {"enrollment_no": 1} (Sub-100ms Search)</text>

        <!-- OPENPYXL EXCEL BOX -->
        <rect x="220" y="120" width="240" height="85" rx="6" fill="#EFF6FF" stroke="#BFDBFE"/>
        <text x="340" y="140" fill="#1E40AF" font-size="9" font-weight="700" text-anchor="middle" font-family="sans-serif">OpenPyXL Workbook Compiler</text>
        <text x="235" y="160" fill="#1D4ED8" font-size="7.5" font-family="sans-serif">&bull; Navy Header Banner (#0F172A) & Cobalt Sections (#1E3A8A)</text>
        <text x="235" y="175" fill="#1D4ED8" font-size="7.5" font-family="sans-serif">&bull; Alternating Zebra Stripes (#F8FAFC) & Segoe UI Typography</text>
        <text x="235" y="190" fill="#1D4ED8" font-size="7.5" font-family="sans-serif">&bull; File: <code>Student_Dossier_26UG270451_*.xlsx</code></text>

        <!-- MERGE ARROWS TO DELIVERY -->
        <path d="M 460 62 L 515 95" stroke="#10B981" stroke-width="2" fill="none"/>
        <path d="M 460 162 L 515 125" stroke="#2563EB" stroke-width="2" fill="none"/>
        <polygon points="515,110 508,106 508,114" fill="#0F172A"/>

        <!-- DELIVERY BOX -->
        <rect x="520" y="45" width="205" height="130" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>
        <text x="622" y="70" fill="#0F172A" font-size="9.5" font-weight="700" text-anchor="middle" font-family="sans-serif">Instant Delivery & Cache</text>
        
        <rect x="530" y="85" width="185" height="35" rx="4" fill="#ECFDF5" stroke="#A7F3D0"/>
        <text x="622" y="100" fill="#065F46" font-size="7.5" font-weight="700" text-anchor="middle" font-family="sans-serif">Next Request (Cache Hit): &lt; 100ms</text>
        <text x="622" y="112" fill="#047857" font-size="6.5" text-anchor="middle" font-family="sans-serif">Portal kholne ki zaroorat nahi padti</text>

        <rect x="530" y="125" width="185" height="35" rx="4" fill="#2563EB"/>
        <text x="622" y="142" fill="#FFFFFF" font-size="7.5" font-weight="700" text-anchor="middle" font-family="sans-serif">Direct File Download (.xlsx)</text>
        <text x="622" y="153" fill="#DBEAFE" font-size="6.5" text-anchor="middle" font-family="sans-serif">/api/download/{filename}</text>
      </svg>
      <div class="diagram-title">Figure 3.1: Data Storage Architecture, MongoDB Indexing & Excel Delivery</div>
    </div>

    <h2>3.2 Executive Excel File Structure (OpenPyXL)</h2>
    <p>
      OpenPyXL student ke records ko standard corporate spreadsheet me convert karta hai:
    </p>
    <table>
      <thead>
        <tr>
          <th>Column / Cell</th>
          <th>Design & OpenPyXL Property</th>
          <th>Kya Dikhta Hai</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Title Banner (B2:D2)</strong></td>
          <td>Navy Fill (<code>#0F172A</code>), White Bold Segoe UI 15pt, Height 40pt</td>
          <td><code>STUDENT PROFILE & ACADEMIC DOSSIER — 26UG270451</code></td>
        </tr>
        <tr>
          <td><strong>Section Headers</strong></td>
          <td>Cobalt Blue Fill (<code>#1E3A8A</code>), White Bold 11pt</td>
          <td><code>◆ PERSONAL INFORMATION</code>, <code>◆ ADMISSION INFORMATION</code></td>
        </tr>
        <tr>
          <td><strong>Table Columns</strong></td>
          <td>S.No. (Col B), Field / Information (Col C), Details / Value (Col D)</td>
          <td>Col B: 10 width, Col C: 38 width, Col D: 58 width (No clipped text)</td>
        </tr>
        <tr>
          <td><strong>Data Rows</strong></td>
          <td>Alternating White (<code>#FFFFFF</code>) aur Slate (<code>#F8FAFC</code>) Zebra stripes</td>
          <td>Name, Department, Institute, Birth Date, Mobile, Counselor Info</td>
        </tr>
      </tbody>
    </table>

    <h2>3.3 Instant Cache Resolution (&lt; 100ms)</h2>
    <p>
      Jab koi student dobara wahi card scan karta hai:
    </p>
    <ol>
      <li>FastAPI backend MongoDB Atlas me <code>find_cached_student_dossier()</code> run karta hai.</li>
      <li>Record milte hi bina browser khole aur bina portal par login kiye <strong>100 millisecond</strong> ke andar existing dossier file direct download ke liye send kar deta hai.</li>
    </ol>
  </div>

</body>
</html>
"""

def generate_focused_pdf():
    html_path = "/Users/mrakash/Desktop/CATELL/whitepaper.html"
    pdf_path = "/Users/mrakash/Desktop/CATELL/System_Architecture_Whitepaper.pdf"

    print(f"Writing focused HTML whitepaper to {html_path}...")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(HTML_CONTENT)

    chrome_bin = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not os.path.exists(chrome_bin):
        print(f"Error: Chrome binary not found at {chrome_bin}")
        sys.exit(1)

    print(f"Compiling PDF via Headless Chrome to {pdf_path}...")
    cmd = [
        chrome_bin,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--user-data-dir=/tmp/chrome_pdf_profile",
        f"--print-to-pdf={pdf_path}",
        "--no-pdf-header-footer",
        html_path
    ]

    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode == 0 and os.path.exists(pdf_path):
        size = os.path.getsize(pdf_path)
        print(f"Success! Focused PDF created successfully: {pdf_path} ({size} bytes)")
    else:
        print(f"Error compiling PDF: {res.stderr}")
        sys.exit(1)

if __name__ == "__main__":
    generate_focused_pdf()
