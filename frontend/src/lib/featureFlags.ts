// Experimental-feature gating. Vite only exposes env vars prefixed VITE_ to
// client code, so VOICE_ASSISTANT_ENABLED must be read as VITE_VOICE_ASSISTANT_ENABLED.
// Unset or anything other than the literal string "true" resolves to disabled —
// the safe default is always off.
export function isVoiceAssistantEnabled(): boolean {
  return import.meta.env.VITE_VOICE_ASSISTANT_ENABLED === "true";
}
