import React from "react";
import { Composition } from "remotion";
import defaultDna from "./default_dna.json";
import { FactoryComposition } from "./FactoryComposition";
import type { FactoryProps, StyleDNA } from "./types";

const DEFAULT_PROPS: FactoryProps = {
  lang: "si",
  regionCode: "LK",
  fps: 30,
  totalDurationSec: 10,
  footer: "Pay & eligibility vary • Never pay to apply",
  dna: defaultDna as StyleDNA,
  scenes: [
    { id: "s1", layout: "L3", mode: "dark", duration_s: 5, badge: "PHASE A", headline: "Zero AI Slop Engine" },
    { id: "s2", layout: "L4", mode: "dark", duration_s: 5, card: { kind: "end_card", bot_handle: "@GigniloBot", channels_line: "Telegram + WhatsApp", cta_benefit: "Free Scam Check" } },
  ],
  words: [],
};

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Factory"
    component={FactoryComposition}
    durationInFrames={10 * 30}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={DEFAULT_PROPS}
    calculateMetadata={({ props }) => {
      const fps = props.fps || 30;
      const dur = Math.max(6, Math.min(95, Number(props.totalDurationSec || 10)));
      return { durationInFrames: Math.round(dur * fps), fps, width: 1080, height: 1920 };
    }}
  />
);
