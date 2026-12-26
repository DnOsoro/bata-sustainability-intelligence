/**
 * Prepare assistant Markdown for natural TTS playback.
 * This only changes the spoken copy, never the displayed assistant response.
 */
export function prepareSpeechText(input: string): string {
  if (!input || typeof input !== "string") return "";

  let text = input;

  // Remove fenced-code markers while retaining their readable contents.
  text = text.replace(/```[a-zA-Z0-9_-]*\s*/g, " ");
  text = text.replace(/```/g, " ");

  // Keep link and image descriptions, not their URLs.
  text = text.replace(/!\[([^\]]*)\]\([^)]+\)/g, "$1");
  text = text.replace(/\[([^\]]+)\]\([^)]+\)/g, "$1");
  text = text.replace(/https?:\/\/\S+/gi, " ");

  // Remove HTML tags.
  text = text.replace(/<[^>]*>/g, " ");

  // Remove Markdown table separator rows.
  text = text.replace(/^\s*\|?[\s:|-]+\|?\s*$/gm, " ");

  // Remove Markdown headings, blockquotes and list markers.
  text = text.replace(/^\s{0,3}#{1,6}\s*/gm, "");
  text = text.replace(/^\s*>\s?/gm, "");
  text = text.replace(/^\s*[-*+]\s+/gm, "");
  text = text.replace(/^\s*(\d+)[.)]\s+/gm, "Number $1. ");

  // Remove emphasis and inline-code markers.
  text = text.replace(/\*\*([\s\S]*?)\*\*/g, "$1");
  text = text.replace(/__([\s\S]*?)__/g, "$1");
  text = text.replace(/[*_`~]/g, " ");

  // Expand common abbreviations.
  text = text.replace(/\be\.g\.,?\s*/gi, "for example, ");
  text = text.replace(/\bi\.e\.,?\s*/gi, "that is, ");
  text = text.replace(/\betc\./gi, "and so on");

  // Make common technical identifiers readable.
  text = text.replace(/([a-z])([A-Z])/g, "$1 $2");
  text = text.replace(/[_|]+/g, " ");

  // Preserve the numeric meaning while making symbols speakable.
  text = text.replace(/(\d),(?=\d{3}(?:,|\.\d|\b))/g, "$1");
  text = text.replace(/(\d+)\.(\d+)/g, "$1 point $2");
  text = text.replace(/%/g, " percent");
  text = text.replace(/&/g, " and ");
  text = text.replace(/×/g, " times ");
  text = text.replace(/÷/g, " divided by ");
  text = text.replace(/≈/g, " approximately ");
  text = text.replace(/≥/g, " greater than or equal to ");
  text = text.replace(/≤/g, " less than or equal to ");
  text = text.replace(/±/g, " plus or minus ");
  text = text.replace(/=/g, " equals ");
  text = text.replace(/\+/g, " plus ");

  // Remove remaining symbols that are not useful in spoken prose.
  // Unicode letters are retained, including Kiswahili and accented text.
  text = text.replace(/[^\p{L}\p{M}\p{N}\s.,!?;:'’-]/gu, " ");

  // Normalize spacing and punctuation.
  text = text.replace(/\s+([,.;!?])/g, "$1");
  text = text.replace(/([,.;!?])(?=\S)/g, "$1 ");
  text = text.replace(/[ \t]+/g, " ");
  text = text.replace(/ *\n */g, "\n");
  text = text.replace(/\n{2,}/g, ". ");
  text = text.replace(/\s{2,}/g, " ");

  return text.trim();
}
