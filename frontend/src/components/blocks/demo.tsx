import { CTASection } from "@/components/blocks/cta-with-rectangle"

export function CTADemo() {
  return (
    <CTASection
      badge={{
        text: "New Feature"
      }}
      title="Create Audiobooks Instantly"
      description="Leverage the power of Neural AI voices and Google Gemini to detect chapters and synthesize professional audiobooks from any PDF."
      action={{
        text: "Start Generating",
        href: "#",
        variant: "default"
      }}
    />
  )
}
