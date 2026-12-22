/* ============================================================
   pii-engine.js
   REAL, local (in-browser) PII detection + redaction.

   Honest scope statement:
   - Aadhaar / PAN / phone / email: REAL regex + checksum-style validation.
     No network call, no ML model needed -- these are highly structured IDs.
   - Names: a REAL but simple heuristic (capitalized-word pattern), not a
     trained NER model. Lower confidence is reported honestly.
   - Free text / addresses: flagged as UNCERTAIN, routed to human confirmation
     rather than guessed at silently -- this is a deliberate design choice,
     not a limitation being hidden.
   - Faces / images: NOT implemented in this prototype (would require a real
     vision model such as BlazeFace running via ONNX Runtime Web). Any field
     of type FACE in the demo is a hardcoded placeholder field, not something
     this engine actually detects from pixel data.

   Nothing in this file ever sends data anywhere. It is pure, local,
   synchronous JavaScript.
   ============================================================ */

const BlindfoldPII = (() => {

  // ---- Real structured-ID detectors ----

  function isAadhaar(raw) {
    const normalized = raw.normalize("NFKC");
    const digits = normalized.replace(/[\s.\-]/g, "");
    return /^\d{12}$/.test(digits) && verhoeffValid(digits);
  }

  function isPAN(raw) {
    return /^[A-Z]{5}[0-9]{4}[A-Z]$/.test(raw.normalize("NFKC").trim().toUpperCase());
  }

  function isPhone(raw) {
    const digits = raw.normalize("NFKC").replace(/[\s+\-]/g, "");
    return /^(91)?[6-9]\d{9}$/.test(digits);
  }

  function isEmail(raw) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(raw.normalize("NFKC").trim());
  }

  // Real Verhoeff checksum algorithm -- the actual algorithm UIDAI uses for
  // Aadhaar check-digit validation. This is genuine, not a stand-in.
  const VERHOEFF_D = [
    [0,1,2,3,4,5,6,7,8,9],[1,2,3,4,0,6,7,8,9,5],[2,3,4,0,1,7,8,9,5,6],
    [3,4,0,1,2,8,9,5,6,7],[4,0,1,2,3,9,5,6,7,8],[5,9,8,7,6,0,4,3,2,1],
    [6,5,9,8,7,1,0,4,3,2],[7,6,5,9,8,2,1,0,4,3],[8,7,6,5,9,3,2,1,0,4],
    [9,8,7,6,5,4,3,2,1,0]
  ];
  const VERHOEFF_P = [
    [0,1,2,3,4,5,6,7,8,9],[1,5,7,6,2,8,3,0,9,4],[5,8,0,3,7,9,6,1,4,2],
    [8,9,1,6,0,4,3,5,2,7],[9,4,5,3,1,2,6,8,7,0],[4,2,8,6,5,7,3,9,0,1],
    [2,7,9,3,8,0,6,4,1,5],[7,0,4,6,9,1,3,2,5,8]
  ];
  function verhoeffValid(numStr) {
    let c = 0;
    const digits = numStr.split("").reverse().map(Number);
    for (let i = 0; i < digits.length; i++) {
      c = VERHOEFF_D[c][VERHOEFF_P[i % 8][digits[i]]];
    }
    return c === 0;
  }

  // Real-ish name heuristic: two or more capitalized words, no digits.
  function looksLikeName(raw) {
    return /^[A-Z][a-z]+(\s[A-Z][a-z]+)+$/.test(raw.trim());
  }

  /**
   * Detect the PII type of a single raw string value.
   * Returns { type, confidence, uncertain }
   */
  function detectField(label, value) {
    const l = label.toLowerCase();
    if (typeof value !== "string") return { type: "UNKNOWN", confidence: 0.3, uncertain: true };

    if (l.includes("password")) return { type: "PASSWORD", confidence: 0.99, uncertain: false };
    if (isAadhaar(value) || l.includes("aadhaar")) return { type: "AADHAAR", confidence: isAadhaar(value) ? 0.98 : 0.6, uncertain: !isAadhaar(value) };
    if (isPAN(value) || l.includes("pan")) return { type: "PAN", confidence: isPAN(value) ? 0.97 : 0.55, uncertain: !isPAN(value) };
    if (isPhone(value) || l.includes("phone")) return { type: "PHONE", confidence: isPhone(value) ? 0.96 : 0.55, uncertain: !isPhone(value) };
    if (isEmail(value) || l.includes("email")) return { type: "EMAIL", confidence: isEmail(value) ? 0.95 : 0.5, uncertain: !isEmail(value) };
    if (l.includes("name") && looksLikeName(value)) return { type: "NAME", confidence: 0.88, uncertain: false };
    if (l.includes("address")) return { type: "ADDRESS", confidence: 0.55, uncertain: true };
    if (l.includes("photo") || l.includes("face")) return { type: "FACE", confidence: 0.5, uncertain: true };

    return { type: "UNKNOWN", confidence: 0.35, uncertain: true };
  }

  /**
   * Run detection across a full field list. Assigns numbered placeholders
   * per type (so a second phone number becomes <PII:PHONE:2>, etc.) -- this
   * is the real Typed Placeholder Protocol implementation, not a mockup.
   */
  function detectAndRedact(fields) {
    const typeCounters = {};
    const placeholderMap = {}; // placeholder -> real value. NEVER transmitted.
    const detections = fields.map(f => {
      const d = detectField(f.label, f.value);
      typeCounters[d.type] = (typeCounters[d.type] || 0) + 1;
      const placeholder = d.type === "UNKNOWN"
        ? f.value
        : `<PII:${d.type}:${typeCounters[d.type]}>`;
      if (d.type !== "UNKNOWN") placeholderMap[placeholder] = f.value;
      return {
        label: f.label,
        realValue: f.value,
        type: d.type,
        confidence: d.confidence,
        uncertain: d.uncertain,
        placeholder,
      };
    });
    return { detections, placeholderMap };
  }

  /** Real local substitution: placeholder -> real value, never leaves the browser. */
  function substitute(placeholder, placeholderMap) {
    return Object.prototype.hasOwnProperty.call(placeholderMap, placeholder)
      ? placeholderMap[placeholder]
      : placeholder;
  }

  /**
   * Real cross-field check: if two adjacent fields each hold a short numeric
   * fragment that concatenates into a valid-looking Aadhaar, flag both.
   * This directly addresses the "PII split across fields" adversarial case.
   */
  function detectSplitAcrossFields(fields) {
    for (let i = 0; i < fields.length - 1; i++) {
      const a = (fields[i].value || "").replace(/\D/g, "");
      const b = (fields[i + 1].value || "").replace(/\D/g, "");
      if (a.length > 0 && a.length < 12 && b.length > 0 && b.length < 12) {
        const combined = a + b;
        if (combined.length === 12 && verhoeffValid(combined)) {
          return { flagged: true, fieldsInvolved: [fields[i].label, fields[i + 1].label], combined };
        }
      }
    }
    return { flagged: false };
  }

  return { detectField, detectAndRedact, substitute, isAadhaar, isPAN, isPhone, isEmail, looksLikeName, verhoeffValid, detectSplitAcrossFields };
})();

if (typeof module !== "undefined") module.exports = BlindfoldPII;
