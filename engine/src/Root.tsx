import React from "react";
import { Composition } from "remotion";
import defaultDna from "./default_dna.json";
import { FactoryComposition } from "./FactoryComposition";
import type { FactoryProps, StyleDNA } from "./types";

const DEFAULT_PROPS: FactoryProps = {
  lang: "en",
  regionCode: "GLOBAL",
  fps: 30,
  totalDurationSec: 18,
  footer: "Pay & eligibility vary • Never pay to apply",
  dna: defaultDna as StyleDNA,
  scenes: [
    { id: "s1", type: "hook-type", mode: "light", duration_s: 6, kicker: "GIGNILO FACTORY", headline: "Phase 1 Engine Online" },
    { id: "s2", type: "outro-brand", mode: "dark", duration_s: 6, headline: "Real Remote Roles. Scam-Screened.", subtext: "Free daily alerts", handle: "@GigniloBot" },
  ],
  words: [],
};

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Factory"
      component={FactoryComposition}
      durationInFrames={18 * 30}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={DEFAULT_PROPS}
      calculateMetadata={({ props }) => {
        const fps = props.fps || 30;
        const dur = Math.max(6, Math.min(90, Number(props.totalDurationSec || 18)));
        return { durationInFrames: Math.round(dur * fps), fps, width: 1080, height: 1920 };
      }}
    />
  );
};
