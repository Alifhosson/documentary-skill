# Writing the Bangla narration

Language: plain standard Bangla (চলিত ভাষা), like a good TV documentary narrator, not a textbook. Short sentences
(8–16 words). One idea per sentence. Spoken pace with the default voice ≈ 2.2 words/second → a 10-minute video ≈ 1,250–1,400 words.

## Structure (10 min)
1. **Hook, 0:00–0:30**: start in the middle of the most dramatic moment, or a question/contradiction.
   "১৯১২ সালের ১৪ এপ্রিল, রাত ১১টা ৪০ মিনিট…" / "একজন মানুষ, যার একটি সিদ্ধান্তে বদলে গিয়েছিল কোটি মানুষের ভাগ্য…"
   End the hook with the promise: what will the viewer understand at the end? ("কিন্তু আসলে কী ঘটেছিল সেই রাতে?")
2. **Title card** (`title` scene, no narration or one line).
3. **Background, 0:30–2:00**: who, where, when — only what is needed.
4. **Rising story, 2:00–7:00**: 3–4 chapters, each ends with a small open question (open loop) that the next one answers.
5. **The turn / revelation, 7:00–9:00**: the most surprising verified fact.
6. **Meaning + ending, 9:00–10:00**: what changed after, why it matters today, one strong last line. Then a short CTA:
   "এমন আরও ইতিহাসের গল্প জানতে চ্যানেলটি সাবস্ক্রাইব করুন।"

## Rules
- Numbers: write as the voice should say them. Years in digits are fine (১৯৭১ / 1971 both work); big numbers in words
  ("দেড় হাজার", "৩০ লাখ"). Avoid "%" — write "শতাংশ".
- Foreign names: write in Bangla letters the way they are said (এডওয়ার্ড স্মিথ, ভিয়েনা). Keep the English spelling in the
  on-screen `title`/`name`.
- No English words in narration when a common Bangla word exists. Technical words may stay (রাডার, সাবমেরিন).
- Never say a number, quote or date that is not VERIFIED in `research/facts.md`. For DISPUTED say so.
- Every scene's narration must describe something the viewer can SEE in that scene's pictures.
- Emotion comes from facts and pauses, not adjectives. Use "।" often; the voice pauses there.
- After voicing, listen to 2–3 scenes (or check durations): a scene over 14 s should be split.

## Voice options
- Free, default: Microsoft neural voices via edge-tts — `bn-BD-PradeepNeural` (male, deep), `bn-BD-NabanitaNeural` (female),
  `bn-IN-BashkarNeural`, `bn-IN-TanishaaNeural`. Documentary setting used: rate −4 %, pitch −2 Hz.
- Better (paid): vidIQ voiceover (`vidiq_voiceover_list_voices` with language "bn", then `vidiq_voiceover_generate` with
  `scriptLines` = one line per scene), or ElevenLabs. Save as `public/vo/<id>.mp3`, run `voice_bn.py --measure-only`.
- The user's own recording of the whole script: cut it per scene with faster-whisper timestamps, or ask them to record per scene.
